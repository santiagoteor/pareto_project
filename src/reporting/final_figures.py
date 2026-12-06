"""Publication plots from frozen final evidence; no new scientific evaluations."""
from pathlib import Path
import csv,json
from src.reporting.final_analysis import read,DEFAULT,analyze,save,digest,verify_evidence

def figures(evidence=DEFAULT/'evidence.json',out=DEFAULT/'analysis/FIGURAS_ARTICULO'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter
    out=Path(out);out.mkdir(parents=True,exist_ok=True);verify_evidence(evidence);data=read(evidence)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.bbox':'tight'})
    palette={'A':'#222222','B':'#009E73','C':'#0072B2','weighted_sum':'#0072B2','epsilon_constraint':'#D55E00','exact':'#777777'}
    records=[]
    def finish(fig,name,caption):
        for suffix in ('svg','pdf','png'):fig.savefig(out/(name+'.'+suffix),dpi=300)
        plt.close(fig);records.append(dict(name=name,caption=caption))
    for cell in data['cells']:
        if cell['seed']!=101:continue
        fig,ax=plt.subplots(figsize=(6.4,4.3))
        for s,marker in [('A','s'),('B','^'),('C','o')]:
            v=sorted(set(tuple(r['objectives']) for r in cell['fronts'][s]))
            if v:ax.scatter(*zip(*v),label=s,c=palette[s],marker=marker,s=25,alpha=.85)
        ax.margins(.12);ax.set(xlabel='Modeled operating cost C (EUR)',ylabel='Historical involvement index H (annual-equivalent units)',title=cell['case']+' · seed 101');ax.legend(frameon=False);ax.grid(alpha=.15)
        finish(fig,cell['case']+'-ABC','Predeclared seed 101 for every scenario; A, B and C retained separately. Discrete certified acquired-domain alternatives; no interpolation.')
        fig,ax=plt.subplots(figsize=(6.4,4.3))
        for s,marker in [('weighted_sum','o'),('epsilon_constraint','^')]:
            v=sorted(set(tuple(r['objectives']) for r in cell['fronts'][s]))
            if v:ax.scatter(*zip(*v),label=s.replace('_',' '),c=palette[s],marker=marker,s=23,alpha=.8)
        d=next(d for d in data['domains'] if d['case']==cell['case'])
        if cell['case'].startswith('N8-'):
            v=sorted(set(tuple(r['objectives']) for r in d['reference']['solutions']))
            if v:ax.scatter(*zip(*v),label='Exact acquired-domain reference',facecolors='none',edgecolors=palette['exact'],marker='s',s=42,zorder=1)
        ax.margins(.12);ax.set(xlabel='Modeled operating cost C (EUR)',ylabel='Historical involvement index H (annual-equivalent units)',title=cell['case']+' · seed 101');ax.legend(frameon=False,fontsize=8);ax.grid(alpha=.15)
        finish(fig,cell['case']+'-methods','Method provenance follows archived front files. Coincident objective vectors may have multiple physical witnesses; markers are not jittered. Exact reference only for N8.')
    products,summary=analyze(evidence,out.parent)
    budget=products['RESULTADOS_PRESUPUESTOS']
    for size in (8,20,50):
        fig,axes=plt.subplots(3,3,figsize=(11,9),sharex=True)
        for i,area in enumerate(('B10','B04','B08')):
            for j,mode in enumerate(('driving','cycling','walking')):
                ax=axes[i,j];case=f'N{size}-{area}-{mode}'
                for strategy,marker in [('B','^'),('C','o')]:
                    for seed in (101,202,303,404,505):
                        rr=[r for r in budget if r['case']==case and r['strategy']==strategy and r['seed']==seed and r['relative_H_reduction'] is not None]
                        ax.scatter([r['premium_budget']*100 for r in rr],[r['relative_H_reduction']*100 for r in rr],color=palette[strategy],marker=marker,s=13,alpha=.6,label=strategy if seed==101 else None)
                ax.set_title(area+' · '+mode,fontsize=10);ax.set_xticks([0,1,5,10]);ax.axhline(0,color='#cccccc',lw=.6);ax.margins(.12);ax.grid(alpha=.12)
                if i==2:ax.set_xlabel('Additional cost budget (%)')
                if j==0:ax.set_ylabel('Change in H relative to A (%)')
        axes[0,0].legend(frameon=False);finish(fig,f'N{size}-budget-robustness','All five algorithmic seeds. Positive values mean lower H than paired A; negative values are retained. Empty selections omitted, never imputed. Discrete budget queries, not a continuous response curve.')
    validation=products['VALIDACION_N8'];fig,ax=plt.subplots(figsize=(9,4))
    cases=sorted(set(r['case'] for r in validation))
    for method,marker,offset in [('weighted_sum','o',-.15),('epsilon_constraint','^',0),('C','s',.15)]:
        rr=[r for r in validation if r['method']==method]
        ax.scatter([cases.index(r['case'])+offset for r in rr],[100*r['exact_coverage'] for r in rr],marker=marker,s=23,label=method.replace('_',' '),alpha=.65)
    ax.set_xticks(range(len(cases)),[s.replace('N8-','') for s in cases],rotation=35,ha='right');ax.set_ylabel('Exact objective vectors recovered (%)');ax.set_ylim(-3,103);ax.legend(frameon=False);ax.grid(axis='y',alpha=.15)
    finish(fig,'N8-exact-recovery','Five seeds per method and case. Exactness restricted to the acquired multigraph; objective vectors are distinguished from physical witnesses. Horizontal offsets separate method labels, not objective coordinates.')
    save(out/'CAPTIONS.json',records)
    from src.reporting.final_extra_figures import extra
    return records+extra(evidence,out)
if __name__=='__main__':figures()
