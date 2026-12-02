"""Figuras de selección interior y evaluación posterior claramente identificadas."""
import json
import textwrap
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import precision_recall_curve
from sklearn.tree import plot_tree
from .core import *
from ..visualizaciones import save


def confusion(metrics,d,name,title):
    fig,axes=plt.subplots(1,2,figsize=(11,4.3),constrained_layout=True)
    for ax,key,normalized in zip(axes,['confusion','confusion_normalized'],[False,True]):
        m=np.array(metrics[key]);maximum=1 if normalized else max(1,m.max())
        ax.imshow(m,cmap='Blues',vmin=0,vmax=maximum);ax.grid(False)
        for i in range(3):
            for j in range(3):
                ax.text(j,i,f'{m[i,j]:.1%}' if normalized else str(int(m[i,j])),ha='center',va='center',
                    color='white' if m[i,j]>maximum*.5 else 'black')
        ax.set(xticks=range(3),yticks=range(3),xticklabels=CLASES,yticklabels=CLASES,
            xlabel='Clase predicha',ylabel='Etiqueta real',title='Por clase real (%)' if normalized else 'Conteos (registros)')
    fig.suptitle(title)
    return save(fig,d,name)


def figures(d):
    outputs=[];sns.set_theme(style='whitegrid',context='notebook')
    confirmed=read_json(d/'resultados_confirmacion.json');frozen=read_json(d/'configuraciones_congeladas.json')
    for protocol in ['exterior_OOF','confirmacion_interna']:
        outer=read_json(d/'principal/metricas_exteriores.json')
        for family in ['referencia']+MODELOS:
            m=outer[family]['metrics'] if protocol=='exterior_OOF' else confirmed['principal'][family]['metrics']
            outputs.append(confusion(m,d,f'iter2_{protocol}_{family}',f'Iteración 2 · {protocol} · {family}'))
    comp=pd.read_csv(d/'comparaciones/comparacion_iteraciones.csv',sep=';')
    for protocol in ['exterior_OOF','confirmacion_interna']:
        f=comp[(comp.scenario=='principal')&(comp.protocol==protocol)&(comp.iteration>0)].copy()
        f['model']=f.family+' · iteración '+f.iteration.astype(str)
        fig,axs=plt.subplots(1,4,figsize=(16,5),constrained_layout=True)
        for ax,key,label in zip(axs,['macro_f1','precision_high','recall_high','f2_high'],['Macro F1','Precision High','Recall High','F2 High']):
            ax.barh(f.model,f[key],color=['#426c8a' if v==1 else '#c16c49' for v in f.iteration]);ax.set(xlim=(0,1),title=label,xlabel='Puntuación')
            if key=='precision_high':ax.axvline(.6,color='black',ls=':')
            for i,v in enumerate(f[key]):ax.text(min(v+.015,.92),i,f'{v:.3f}',va='center',fontsize=8)
        fig.suptitle(f'Comparación entre iteraciones · {protocol} · mismas muestras, 14 predictores')
        outputs.append(save(fig,d,f'iter2_comparacion_{protocol}'))
    thresholds=pd.read_csv(d/'principal/seleccion_final/evaluacion_umbrales.csv',sep=';',float_precision='round_trip')
    pareto=pd.read_csv(d/'pareto/frontera_pareto.csv',sep=';',float_precision='round_trip')
    for family in MODELOS:
        setting=frozen['settings']['principal']['families'][family]
        chosen=thresholds[(thresholds.family==family)&(thresholds.config_key==setting['config_key'])&(thresholds.threshold!='argmax')].copy()
        chosen['threshold']=pd.to_numeric(chosen.threshold);chosen=chosen.sort_values('threshold')
        fig,axs=plt.subplots(2,4,figsize=(15,7),constrained_layout=True)
        for ax,key,label in zip(axs.flat,['recall_high','precision_high','macro_f1','f2_high','fn_high','fp_high','accuracy'],
                ['Recall High','Precision High','Macro F1','F2 High','FN High','FP High','Accuracy']):
            ax.plot(chosen.threshold,chosen[key],'-',color='#276f83');ax.set(title=label,xlabel='Umbral High',
                ylabel='Registros' if key in ['fn_high','fp_high'] else 'Puntuación')
            if key not in ['fn_high','fp_high']:ax.set_ylim(0,1)
            for _,row in chosen[chosen.feasible].iterrows():ax.axvspan(row.threshold-.0045,row.threshold+.0045,color='green',alpha=.12,lw=0)
            if setting['threshold'] is not None:ax.axvline(setting['threshold'],ls='--',color='#b24332')
            if key=='precision_high':ax.axhline(.6,color='black',ls=':')
            if key=='macro_f1':ax.axhline(frozen['settings']['principal']['reference_inner']['macro_f1']-.005,color='black',ls=':')
        axs.flat[-1].axis('off');axs.flat[-1].text(0,.9,'Verde: cumple las tres restricciones\nRojo: umbral congelado\n61 cortes; ningún ajuste por corte\nResultados interiores de selección',va='top',fontsize=10)
        fig.suptitle(f'{family} · configuración final · sensibilidad interior al umbral')
        outputs.append(save(fig,d,f'iter2_umbrales_{family}'))
        f=pareto[(pareto.scenario=='principal')&(pareto.family==family)]
        fig,axs=plt.subplots(2,2,figsize=(12,9),constrained_layout=True)
        for ax,(x,y) in zip(axs.flat,[('recall_high','precision_high'),('recall_high','macro_f1'),('precision_high','macro_f1'),('recall_high','f2_high')]):
            invalid=f[~f.feasible];valid=f[f.feasible];front=f[f.pareto]
            ax.scatter(invalid[x],invalid[y],s=7,alpha=.15,color='gray',label='No factible')
            ax.scatter(valid[x],valid[y],s=9,alpha=.25,color='#3b8b76',label='Factible')
            ax.scatter(front[x],front[y],s=14,color='#df9a30',label='Pareto interior')
            ref=frozen['settings']['principal']['reference_inner']
            ax.scatter([ref[x]],[ref[y]],s=90,color='black',marker='X',label='Referencia argmax')
            ax.scatter([setting['scores'][x]],[setting['scores'][y]],s=130,color='#a93429',marker='*',label='Selección iteración 2')
            prior=read_json(LEGACY/'configuraciones_congeladas.json')['settings']['principal']['families'][family]
            key=config_key(family,prior['params']);rule='argmax' if prior['threshold'] is None else str(prior['threshold'])
            rulemask=f.threshold.eq('argmax') if prior['threshold'] is None else np.isclose(pd.to_numeric(f.threshold,errors='coerce'),prior['threshold'],atol=1e-12,rtol=0)
            match=f[(f.config_key==key)&rulemask]
            if len(match):ax.scatter(match[x],match[y],s=80,facecolors='none',edgecolors='navy',marker='s',label='Config. iteración 1, mismas muestras')
            for var,axis in [(x,'x'),(y,'y')]:
                limit=.6 if var=='precision_high' else ref['macro_f1']-.005 if var=='macro_f1' else ref['recall_high'] if var=='recall_high' else None
                if limit is not None:(ax.axvline if axis=='x' else ax.axhline)(limit,ls=':',color='black',lw=1)
            ax.set(xlabel=x.replace('_',' '),ylabel=y.replace('_',' '),xlim=(0,1),ylim=(0,1))
        handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=8)
        fig.suptitle(f'{family} · Pareto y restricciones · OOF interior de selección final')
        outputs.append(save(fig,d,f'iter2_pareto_{family}'))
    sensitivity=pd.read_csv(d/'sensibilidad/sensibilidad_criterios.csv',sep=';',float_precision='round_trip')
    for family in MODELOS:
        fig,axs=plt.subplots(1,2,figsize=(13,4.6),constrained_layout=True)
        for ax,s in zip(axs,ESCENARIOS):
            f=sensitivity[(sensitivity.family==family)&(sensitivity.scenario==s)]
            matrix=f.pivot(index='min_precision',columns='delta_macro_f1',values='feasible_configurations')
            sns.heatmap(matrix,annot=True,fmt='d',cmap='YlGnBu',ax=ax,cbar_kws={'label':'Configuraciones factibles'},
                xticklabels=[f'{v:g}' for v in matrix.columns],yticklabels=[f'{v:g}' for v in matrix.index])
            ax.set(title=s,xlabel='Pérdida máxima absoluta de Macro F1',ylabel='Precision High mínima')
            ix=int(np.flatnonzero(np.isclose(matrix.columns,.005,atol=1e-12,rtol=0))[0]);iy=int(np.flatnonzero(np.isclose(matrix.index,.6,atol=1e-12,rtol=0))[0])
            from matplotlib.patches import Rectangle
            ax.add_patch(Rectangle((ix,iy),1,1,fill=False,edgecolor='red',lw=3))
        fig.suptitle(f'{family} · sensibilidad descriptiva interior · rojo = criterio oficial')
        outputs.append(save(fig,d,f'iter2_sensibilidad_criterios_{family}'))
    weights=pd.read_csv(d/'comparaciones/evaluacion_class_weight.csv',sep=';')
    for family in MODELOS:
        f=weights[(weights.scenario=='principal')&(weights.family==family)].copy()
        if family=='arbol':
            anchor=normalize('arbol',{'criterion':'gini',**original_params('arbol'),'max_features':None});anchor.pop('class_weight')
            f=f[f.controlled_structure==canonical(anchor)]
        else:f=f[f.params.map(lambda p:json.loads(p)['C']==1)]
        f['weight_index']=f.params.map(lambda p:weight_index(json.loads(p)));f=f.sort_values('weight_index')
        labels=['None','balanced','1.25','1.50','1.75','2','2.25','2.50','3','4']
        fig,axs=plt.subplots(1,2,figsize=(13,4.6),constrained_layout=True)
        for key in ['recall_high','precision_high','f2_high','macro_f1','recall_low','recall_medium']:
            axs[0].plot(range(len(f)),f[key],'o-',label=key.replace('_',' '),ms=3)
        axs[0].axhline(.6,color='black',ls=':');axs[0].set(ylim=(0,1),ylabel='Puntuación',title='Métricas (argmax)')
        axs[0].legend(fontsize=7,ncol=2)
        axs[1].plot(range(len(f)),f.fn_high,'o-',label='FN High');axs[1].plot(range(len(f)),f.fp_high,'o-',label='FP High')
        axs[1].set(ylabel='Registros',title='Errores High (argmax)');axs[1].legend()
        for ax in axs:ax.set(xticks=range(len(f)),xticklabels=labels,xlabel='Peso High (Low=Medium=1); balanced es otra estrategia')
        fig.suptitle(f'{family} · solo cambia class_weight · estructura/regularización fija · interior final')
        outputs.append(save(fig,d,f'iter2_pesos_controlados_{family}'))
    fig,axs=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
    for family in ['referencia']+MODELOS:
        f=pd.read_csv(d/'principal'/f'{family}_predicciones_exteriores.csv',sep=';')
        precision,recall,_=precision_recall_curve(f.actual.eq('High'),f.prob_High)
        axs[0].plot(recall,precision,label=family)
    axs[0].axhline(.6,color='black',ls=':');axs[0].set(xlabel='Recall High',ylabel='Precision High',xlim=(0,1),ylim=(0,1),title='Curva PR · OOF exterior');axs[0].legend()
    cals=pd.read_csv(d/'comparaciones/calibracion.csv',sep=';')
    for family in ['referencia']+MODELOS:
        f=cals[(cals.protocol=='confirmacion_interna')&(cals.scenario=='principal')&(cals.family==family)&(cals['class']=='High')]
        axs[1].plot(f.mean_probability,f.observed_frequency,'o-',label=family)
    axs[1].plot([0,1],[0,1],'k:');axs[1].set(xlabel='Probabilidad media estimada de High',ylabel='Fracción observada High',xlim=(0,1),ylim=(0,1),title='Fiabilidad High · confirmación interna');axs[1].legend()
    outputs.append(save(fig,d,'iter2_pr_y_fiabilidad'))
    errors=pd.read_csv(d/'comparaciones/errores_todos.csv',sep=';')
    X,y,t=dataset();features=['Weekly_GenAI_Hours','Perceived_AI_Dependency','Anxiety_Level_During_Exams','Traditional_Study_Hours','Pre_Semester_GPA']
    units=['horas/semana','escala observada 1–10','escala observada 1–10','horas/semana','GPA 0–4']
    for family in MODELOS:
        f=errors[(errors.protocol=='exterior_OOF')&(errors.family==family)&(errors.group!='Otros')].copy()
        for c in features:f[c]=X.loc[f._row_id,c].to_numpy()
        fig,axs=plt.subplots(2,3,figsize=(14,8),constrained_layout=True)
        for ax,c,unit in zip(axs.flat,features,units):
            sns.boxplot(data=f,x='group',y=c,ax=ax,showfliers=False,color='#8db5bd')
            ax.set(title=c,xlabel='Tipo de resultado High',ylabel=unit);ax.tick_params(axis='x',rotation=27,labelsize=7)
        for group,g in f.groupby('group'):axs.flat[-1].hist(g.prob_High,bins=20,histtype='step',density=True,label=group,lw=1.5)
        axs.flat[-1].set(title='Probabilidad estimada de High',xlabel='P(High)',ylabel='Densidad');axs.flat[-1].legend(fontsize=7)
        fig.suptitle(f'{family} · TP, FN y FP High · OOF exterior (outliers conservados; ocultos en boxplot)')
        outputs.append(save(fig,d,f'iter2_errores_{family}'))
    agree=pd.read_csv(d/'comparaciones/coincidencias_resumen.csv',sep=';')
    fig,axs=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
    for ax,protocol in zip(axs,['exterior_OOF','confirmacion_interna']):
        f=agree[(agree.protocol==protocol)&agree.category.str.startswith('High_')]
        ax.barh(f.category,f.n,color='#56888a');ax.set(title=protocol,xlabel='Registros reales High')
        for i,v in enumerate(f.n):ax.text(v+max(f.n)*.01,i,str(v),va='center')
        ax.set_xlim(0,max(f.n)*1.2)
    fig.suptitle('High compartidos, exclusivos y omitidos · sin combinar modelos')
    outputs.append(save(fig,d,'iter2_coincidencias'))
    imp=pd.read_csv(d/'interpretabilidad/importancia_variables.csv',sep=';')
    fig,axs=plt.subplots(1,2,figsize=(13,6),constrained_layout=True)
    for ax,family in zip(axs,MODELOS):
        f=imp[(imp.family==family)&(imp.method=='permutation_macro_f1')].sort_values('mean')
        ax.barh(f.feature,f['mean'],xerr=f['std'],color='#4f8790',label='Iteración 2 ±DE')
        ax.scatter(f.iteration1_mean,f.feature,marker='x',color='#b44d38',label='Iteración 1')
        ax.axvline(0,color='black',lw=.7);ax.set(title=family,xlabel='Caída de Macro F1 al permutar · confirmación interna');ax.legend(fontsize=8)
    outputs.append(save(fig,d,'iter2_importancias'))
    coef=pd.read_csv(d/'interpretabilidad/coeficientes_logistica.csv',sep=';')
    fig,axs=plt.subplots(1,3,figsize=(18,8),constrained_layout=True)
    maximum=float(coef.coefficient.abs().max())*1.12
    for ax,c in zip(axs,CLASES):
        f=coef[coef['class']==c];chosen=pd.concat([f.nsmallest(6,'coefficient'),f.nlargest(6,'coefficient')]).drop_duplicates('feature').sort_values('coefficient')
        labels=[textwrap.fill(v.split('__',1)[-1].replace('_',' '),width=27) for v in chosen.feature]
        ax.barh(range(len(chosen)),chosen.coefficient,color=['#bb654d' if v<0 else '#3a8491' for v in chosen.coefficient])
        ax.set_yticks(range(len(chosen)),labels=labels);ax.tick_params(axis='y',labelsize=8)
        ax.set(title=c,xlabel='Coeficiente regularizado',xlim=(-maximum,maximum));ax.axvline(0,color='black',lw=.7)
    fig.suptitle('Logística · extremos positivos y negativos por clase · numéricas estandarizadas, one-hot completo')
    outputs.append(save(fig,d,'iter2_coeficientes'))
    model=joblib.load(d/'principal/confirmacion/evaluados/arbol.joblib');clf=model.pipeline.named_steps['clasificador']
    names=model.pipeline.named_steps['preprocesamiento'].get_feature_names_out()
    fig,ax=plt.subplots(figsize=(18,9),constrained_layout=True)
    plot_tree(clf,feature_names=list(names),class_names=list(clf.classes_),max_depth=2,filled=True,rounded=True,
        proportion=False,precision=3,fontsize=8,ax=ax)
    ax.set_title(f'Árbol seleccionado · primeros 3 niveles (resto truncado) · profundidad total {clf.get_depth()}\n'
        f'Clases reales del estimador: {list(clf.classes_)} · umbral High adicional: {model.threshold}')
    outputs.append(save(fig,d,'iter2_arbol'))
    corr=pd.read_csv(d/'interpretabilidad/correlaciones_predictoras.csv',sep=';').set_index('variable')
    fig,ax=plt.subplots(figsize=(10,8),constrained_layout=True)
    sns.heatmap(corr,cmap='vlag',center=0,vmin=-1,vmax=1,annot=True,fmt='.2f',ax=ax,cbar_kws={'label':'Spearman'})
    ax.set_title('Asociaciones entre predictores numéricos · solo entrenamiento · sin identificadores')
    outputs.append(save(fig,d,'iter2_correlaciones'))
    write_json(d/'figuras_generadas.json',{'files':[p.relative_to(ROOT).as_posix() for p in outputs],
        'count':len(outputs),'scope':'interior selection or post-frozen evaluation, explicitly titled'})
    return outputs
