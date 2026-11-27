"""Model unit intensities; never a traffic-exposure or individual-risk estimator."""
import math
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln,logsumexp,xlogy
from scipy.spatial.distance import cdist

MODELS=('observed','poisson','negative_binomial','gamma_poisson','kde','nkde')


def design(lengths,standardization=None):
    z=np.log(np.asarray(lengths,float))
    mean,sd=standardization or (float(z.mean()),float(z.std()))
    if sd<1e-12:return np.ones((len(z),1)),[mean,0.]
    return np.column_stack((np.ones(len(z)),(z-mean)/sd)),[mean,sd]


def count_nll(y,mu,shape=None):
    y=np.asarray(y);mu=np.asarray(mu)
    if shape is None:return mu-xlogy(y,mu)+gammaln(y+1)
    k=shape
    return -(gammaln(y+k)-gammaln(k)-gammaln(y+1)+k*(np.log(k)-np.log(k+mu))+xlogy(y,mu)-y*np.log(k+mu))


def fit_count(model,y,lengths,years):
    y=np.asarray(y,float);L=np.asarray(lengths,float);E=L*years
    if len(y)!=len(L) or not np.all(L>0) or not years>0 or np.any(y<0):raise ValueError('Invalid length-time/count population')
    if model=='observed':return dict(model=model,admissible=True,rates=(y/E).tolist(),units='assigned-events/km/year',estimation='none; observed reference')
    if y.sum()==0:return dict(model=model,admissible=False,reason='No positive training events; learned parameters unidentified')
    if model=='gamma_poisson':
        # Reuse the already developed marginal likelihood fit, not another EB implementation.
        from statistical import gamma_fit
        result=gamma_fit(y,E)
        return dict(model=model,admissible=result['estimable'],units='estimated-assigned-events/km/year',**result)
    if model not in ('poisson','negative_binomial'):raise ValueError(model)
    X,standardization=design(L);p=X.shape[1];nb=model=='negative_binomial'
    initial=np.r_[math.log(y.sum()/E.sum()),np.zeros(p-1),([0.] if nb else [])]
    def objective(z):
        mu=E*np.exp(X@z[:p]);return float(count_nll(y,mu,math.exp(z[-1]) if nb else None).sum())
    bounds=[(-20.,20.)]*p+([(-10.,15.)] if nb else [])
    candidates=[minimize(objective,initial+np.r_[np.zeros(p),([a] if nb else [])],method='L-BFGS-B',bounds=bounds) for a in ((-2.,0.,2.) if nb else (0.,))]
    best=min(candidates,key=lambda r:r.fun);z=best.x
    boundary=any(abs(v-lo)<1e-4 or abs(v-hi)<1e-4 for v,(lo,hi) in zip(z,bounds))
    # Numerical observed-information check; no inverse optimizer approximation is labeled as information.
    step=1e-4;H=np.empty((len(z),len(z)))
    for i in range(len(z)):
        for j in range(len(z)):
            ei=np.eye(len(z))[i]*step;ej=np.eye(len(z))[j]*step
            H[i,j]=(objective(z+ei+ej)-objective(z+ei-ej)-objective(z-ei+ej)+objective(z-ei-ej))/(4*step*step)
    eig=np.linalg.eigvalsh(H);identified=bool(eig.min()>0 and np.linalg.cond(H)<1e10)
    okay=bool(best.success and np.isfinite(best.fun) and not boundary and identified)
    return dict(model=model,admissible=okay,reason=None if okay else 'Nonconvergence, parameter boundary or singular observed information',
                beta=z[:p].tolist(),shape=math.exp(z[-1]) if nb else None,standardization=standardization,
                negative_loglikelihood=float(best.fun),converged=bool(best.success),boundary=boundary,
                information_eigenvalues=eig.tolist(),covariance=np.linalg.inv(H).tolist() if identified else None,
                units='estimated-assigned-events/km/year',predictor='intercept plus standardized log reference length; length-time offset is not traffic exposure')


def rate(fit,lengths,counts=None,years=None,seen=True):
    if not fit['admissible']:raise ValueError('Statistically inadmissible model')
    L=np.asarray(lengths,float);model=fit['model']
    if model=='observed':
        if counts is None:raise ValueError('Observed estimator requires actual training counts')
        return np.asarray(counts,float)/(L*years)
    if model=='gamma_poisson':
        if seen:
            if counts is None:raise ValueError('EB posterior needs training-only counts')
            return (np.asarray(counts)+fit['alpha'])/(L*years+fit['beta_km_year'])
        return np.full(len(L),fit['alpha']/fit['beta_km_year'])
    X,_=design(L,fit['standardization']);return np.exp(X@np.asarray(fit['beta']))


def predictive_nll(fit,y_test,lengths,test_years,train_counts=None,train_years=None,seen=False):
    means=rate(fit,lengths,train_counts,train_years,seen)*np.asarray(lengths)*test_years
    shape=fit.get('shape')
    if fit['model']=='gamma_poisson':shape=fit['alpha']+(np.asarray(train_counts) if seen else 0.)
    return count_nll(y_test,means,shape)


def gaussian_logdensity(points,events,bandwidth_km,chunk=256):
    points=np.asarray(points,float);events=np.asarray(events,float)
    if len(events)==0 or bandwidth_km<=0:raise ValueError('KDE requires positive bandwidth and training points')
    return np.concatenate([logsumexp(-cdist(points[i:i+chunk],events,'sqeuclidean')/(2*bandwidth_km**2),axis=1)-math.log(len(events)*2*math.pi*bandwidth_km**2) for i in range(0,len(points),chunk)]) if len(points) else np.array([])


def axis_kde_rate(axis,events,bandwidth_km,years,step_km=None):
    """Mean planar intensity along a known reference axis; no fabricated street width.

    Returned coefficient events/km²/year times traversal km -> events/km/year.
    Full-plane Gaussian integrates to one; no claim of NKDE or finite-window edge correction.
    """
    coords=np.asarray(axis,float);step_km=step_km or bandwidth_km/4
    nodes,weights=np.polynomial.legendre.leggauss(4);total=0.;length=0.
    for a,b in zip(coords,coords[1:]):
        distance=float(np.linalg.norm(b-a))
        if distance==0:continue
        subdivisions=max(1,math.ceil(distance/step_km))
        samples=np.concatenate([a+(b-a)*((j+(nodes+1)/2)/subdivisions)[:,None] for j in range(subdivisions)])
        density=np.exp(gaussian_logdensity(samples,events,bandwidth_km))*len(events)/years
        total+=float(density@np.tile(weights,subdivisions))*distance/(2*subdivisions);length+=distance
    if length<=0:raise ValueError('No valid line-axis length')
    return total/length


def nkde_admission(topology_certificate=None):
    # Do not infer connections between overlapping bands or silently build a simple graph.
    if not topology_certificate:return dict(admissible=False,reason='No validated U2 network incidence/level/branching and kernel-mass certificate; polygons and endpoint proximity are insufficient')
    return dict(admissible=False,reason='Certificate supplied but no validated NKDE implementation is registered; planar KDE is not substituted')
