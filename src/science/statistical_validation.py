"""Prespecified model validation, without inspecting any optimization outcomes."""
import math
import numpy as np
from historical_models import fit_count,rate,predictive_nll,gaussian_logdensity,count_nll
from statistical_data import counts,event_points


def blocked_folds(data,folds,purge_km):
    centers=np.asarray(data['centers']);cells=np.floor(centers/.5).astype(int)
    unique=sorted(set(map(tuple,cells)));lookup={cell:min(folds-1,i*folds//len(unique)) for i,cell in enumerate(unique)}
    labels=np.array([lookup[tuple(cell)] for cell in cells])
    radii=np.array([max(np.linalg.norm(np.asarray(data['axes'][u])-center,axis=1)) for u,center in zip(data['ids'],centers)])
    for f in range(folds):
        test=np.flatnonzero(labels==f);train=np.flatnonzero(labels!=f)
        if len(test):
            from scipy.spatial import cKDTree
            distances=cKDTree(centers[test]).query(centers[train])[0]
            train=train[distances>purge_km+radii[train]+radii[test].max()]
        yield train,test


def validation(data,model,mode,years,cfg):
    if model=='nkde':return dict(admissible=False,reason='Validated level-aware network topology and branching/mass certificate absent')
    if model=='observed':return dict(admissible=True,scope='Descriptive reference retained, not a validated predictor',folds=[])
    ids=data['ids'];L=np.asarray(data['lengths']);Y=len(years);y=counts(data,mode,years)
    spatial=[];temporal=[];bandwidths=cfg['bandwidths_km'] if model=='kde' else [None]
    # KDE bandwidth selected on spatial held-out groups, never on final route outcomes.
    for bandwidth in bandwidths:
        losses=[]
        for train,test in blocked_folds(data,cfg['spatial_folds'],max(cfg['purge_km'],3*max(cfg['bandwidths_km'])) if model=='kde' else cfg['purge_km']):
            if not len(train) or not len(test):
                spatial.append(dict(bandwidth_km=bandwidth,failure='Empty training/test population after predefined spatial purge'));continue
            if model=='kde':
                a,_=event_points(data,mode,years,[ids[i] for i in train]);b,_=event_points(data,mode,years,[ids[i] for i in test])
                if len(a)<2 or not len(b):continue
                loss=-gaussian_logdensity(b,a,bandwidth)
                spatial.append(dict(bandwidth_km=bandwidth,training_units=len(train),test_units=len(test),test_points=len(b),mean_negative_log_location_density=float(loss.mean()),target='conditional planar event location, units km^-2; not count-model log score'))
                losses.extend(loss.tolist())
            else:
                fit=fit_count(model,y[train],L[train],Y)
                if not fit['admissible']:
                    spatial.append(dict(training_units=len(train),test_units=len(test),failure=fit.get('reason','nonidentification')));continue
                loss=predictive_nll(fit,y[test],L[test],Y,seen=False)
                benchmark_mu=y[train].sum()/(L[train].sum()*Y)*L[test]*Y
                benchmark=count_nll(y[test],benchmark_mu)
                spatial.append(dict(training_units=len(train),test_units=len(test),mean_nll=float(loss.mean()) if np.isfinite(loss).all() else None,
                                    homogeneous_benchmark_nll=float(benchmark.mean()),logscore_gain=float((benchmark-loss).mean()) if np.isfinite(loss).all() else None,
                                    observed=int(y[test].sum()),predicted=float((rate(fit,L[test],seen=False)*L[test]*Y).sum())))
        if model=='kde' and losses:
            spatial.append(dict(bandwidth_km=bandwidth,selection_score=float(np.mean(losses)),selection_only=True))
    selected=min((r for r in spatial if r.get('selection_only')),key=lambda r:r['selection_score'],default=None)
    # Honest forward temporal tests; selection/refitting occurs solely on earlier years.
    for year in sorted(years)[1:]:
        training=[v for v in years if v<year];a=counts(data,mode,training);b=counts(data,mode,[year])
        if model=='kde':
            # Inner spatial CV must be repeated on the temporal training period.
            inner_cfg=dict(cfg);inner_cfg['temporal_inner']=True
            if cfg.get('temporal_inner'):continue
            inner=validation(data,model,mode,training,inner_cfg)
            h=inner.get('bandwidth_km');train_points,_=event_points(data,mode,training);test_points,_=event_points(data,mode,[year])
            if h is None or len(train_points)<2 or len(test_points)==0:temporal.append(dict(year=year,failure='Insufficient training-only bandwidth validation'));continue
            temporal.append(dict(year=year,training_years=training,bandwidth_km=h,mean_negative_log_location_density=float(-gaussian_logdensity(test_points,train_points,h).mean())))
        else:
            fit=fit_count(model,a,L,len(training))
            if not fit['admissible']:temporal.append(dict(year=year,failure=fit.get('reason','nonidentification')));continue
            loss=predictive_nll(fit,b,L,1,a,len(training),seen=True)
            benchmark=count_nll(b,a.sum()/(L.sum()*len(training))*L)
            temporal.append(dict(year=year,training_years=training,mean_nll=float(loss.mean()) if np.isfinite(loss).all() else None,
                                 homogeneous_benchmark_nll=float(benchmark.mean()),logscore_gain=float((benchmark-loss).mean()) if np.isfinite(loss).all() else None,
                                 observed=int(b.sum()),predicted=float((rate(fit,L,a,len(training))*L).sum())))
    good_spatial=any('mean_nll' in r and r['mean_nll'] is not None for r in spatial) if model!='kde' else selected is not None
    good_temporal=any(('mean_nll' in r and r['mean_nll'] is not None) or 'mean_negative_log_location_density' in r for r in temporal)
    gains=[r['logscore_gain'] for r in spatial+temporal if r.get('logscore_gain') is not None]
    inferior=bool(gains and all(v < -cfg.get('logscore_numerical_tolerance',1e-9) for v in gains))
    failures=any('failure' in r or r.get('mean_nll',0) is None for r in spatial+temporal) if model!='kde' else False
    admitted=good_spatial and (good_temporal or len(years)==1) and not inferior and not failures
    return dict(admissible=admitted,reason=None if admitted else ('Consistently inferior to homogeneous Poisson benchmark' if inferior else 'Incomplete/failed finite spatial or forward-temporal validation'),
                bandwidth_km=selected['bandwidth_km'] if selected else None,spatial=spatial,temporal=temporal,
                temporal_is_not_bandwidth_selection=True,selection='Statistical/numerical admissibility, not Pareto appearance; no predictive safety claim')
