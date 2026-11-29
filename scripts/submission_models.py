"""Consolidate sealed model parameters/validation; never refit."""
import argparse,math
from pathlib import Path
from bootstrap import activate,PROJECT
activate()
from scripts.submission_comparisons import read,sha,save,csvout

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);a=ap.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True)
 if (out/"COMPLETE.json").exists():return
 root=PROJECT/"outputs/arc/definitive/20261128T125420Z";prov=read(root/"fields_provenance.json");cfg=read(root/"config.json");exc={r["field"]:r["reason"] for r in read(root/"excluded_models.json")};base=Path(next(iter(prov.values()))["file"]).parents[1];params=[];scores=[];sources=[]
 for period in cfg["periods"]:
  for m in cfg["modes"]:
   for model in cfg["models"]:
    label=f"{period}-{model}-{m}";fitfile=Path(prov[label]["file"]) if label in prov else base/label/"model.json";vfile=fitfile.parent/"validation.json";fit=read(fitfile) if fitfile.exists() else {};v=read(vfile) if vfile.exists() else {};beta=fit.get("beta",[]);cov=fit.get("covariance",[]);std=fit.get("standardization",[]);eig=fit.get("information_eigenvalues",[])
    row=dict(field=label,mode=m,period=period,model=model,campaign_admitted=label in prov,numerical_fit_admitted=fit.get("admissible"),validation_admitted=v.get("admissible"),reason=fit.get("reason") or v.get("reason") or exc.get(label),beta0=beta[0] if beta else None,beta1=beta[1] if len(beta)>1 else None,SE_beta0=math.sqrt(cov[0][0]) if cov and cov[0][0]>=0 else None,SE_beta1=math.sqrt(cov[1][1]) if len(cov)>1 and cov[1][1]>=0 else None,log_length_center=std[0] if std else None,log_length_scale=std[1] if std else None,NB_shape=fit.get("shape"),Gamma_prior_shape=fit.get("alpha"),Gamma_prior_rate_km_year=fit.get("beta_km_year"),bandwidth_km=fit.get("bandwidth_km"),training_points=fit.get("training_points"),coefficient_population_units=len(fit.get("unit_ids",[])),negative_loglikelihood=fit.get("negative_loglikelihood"),boundary=fit.get("boundary"),converged=fit.get("converged",fit.get("convergence")),minimum_information_eigenvalue=min(eig) if eig else None,coefficient_units=fit.get("coefficient_units",fit.get("units")),route_units=fit.get("route_units"),finite_window_boundary_corrected=fit.get("finite_window_boundary_corrected"),source=str(fitfile),validation=str(vfile));params.append(row)
    for stage in ["spatial","temporal"]:
     for i,r in enumerate(v.get(stage,[])):
      scores.append(dict(field=label,mode=m,period=period,model=model,stage=stage,record=i,score_family="conditional planar event-location density" if model=="kde" else "assigned-event count predictive score",**r))
    for q in [fitfile,vfile]:
     if q.exists():sources.append(dict(field=label,file=str(q),sha256=sha(q)))
 csvout(out/"MODEL_PARAMETERS.csv",params);csvout(out/"VALIDATION_RECORDS.csv",scores);save(out/"SOURCES.json",sources)
 summaries=[]
 for r in params:
  rr=[s for s in scores if s["field"]==r["field"] and not s.get("selection_only")];g=[s["logscore_gain"] for s in rr if s.get("logscore_gain") is not None]
  summaries.append(dict(field=r["field"],admitted=r["campaign_admitted"],spatial_records=sum(s["stage"]=="spatial" for s in rr),temporal_records=sum(s["stage"]=="temporal" for s in rr),failed_records=sum(bool(s.get("failure")) for s in rr),count_gain_min=min(g) if g else None,count_gain_max=max(g) if g else None,count_gain_negative=sum(x<0 for x in g),count_gain_positive=sum(x>0 for x in g),scope="KDE scores not comparable with count scores; observed is descriptive"))
 csvout(out/"VALIDATION_SUMMARY.csv",summaries);save(out/"CRITERIA.json",dict(source=str(PROJECT/"src/science/statistical_validation.py"),source_sha256=sha(PROJECT/"src/science/statistical_validation.py"),count_validation="Finite eligible spatial/forward records; reject if every recorded benchmark logscore gain is below -1e-9; incomplete/failed count records rejected",KDE_validation="Bandwidth minimizes held-out conditional location-density loss; temporal bandwidth is selected inside earlier-year training; no Poisson count-score benchmark",observed="Descriptive, not a validated predictor",NKDE="Excluded without topology/branching/kernel-mass certificate",fit_validation="Existing finite/numerical identification gates; parameter SE, where available, from saved full-fit observed-information covariance",units="Length-time offsets are not traffic exposure",new_fits=0))
 save(out/"COMPLETE.json",dict(planned=len(params),admitted=sum(r["campaign_admitted"] for r in params),excluded=sum(not r["campaign_admitted"] for r in params),script_sha256=sha(Path(__file__)),files={p.name:sha(p) for p in out.iterdir() if p.is_file()}));print("Models",len(params),"admitted",sum(r["campaign_admitted"] for r in params))
if __name__=="__main__":main()
