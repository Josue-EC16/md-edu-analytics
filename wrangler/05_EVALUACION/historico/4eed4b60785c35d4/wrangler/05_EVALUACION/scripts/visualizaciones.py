"""Figuras sin selección de modelos ni accesos nuevos a prueba."""
import json
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import precision_recall_curve
from sklearn.tree import plot_tree
from .base import *
from .metricas import evaluate


def save(fig,d,name):
    folder=FASE/'figuras'/d.name;folder.mkdir(parents=True,exist_ok=True)
    fig.savefig(folder/f'{name}.png',dpi=140,bbox_inches='tight',metadata={'Software':'EduAnalytics Fase 5'})
    plt.close(fig)
    return folder/f'{name}.png'


def confusion(metrics,d,name,title):
    fig,axes=plt.subplots(1,2,figsize=(11,4.3),constrained_layout=True)
    for ax,key,normalized in zip(axes,['confusion','confusion_normalized'],[False,True]):
        m=np.array(metrics[key]);vmax=1 if normalized else max(1,m.max())
        ax.imshow(m,cmap='Blues',vmin=0,vmax=vmax)
        for i in range(3):
            for j in range(3):
                ax.text(j,i,f'{m[i,j]:.1%}' if normalized else str(int(m[i,j])),ha='center',va='center',
                        color='white' if m[i,j]>vmax*.5 else 'black')
        ax.set(xticks=range(3),yticks=range(3),xticklabels=CLASES,yticklabels=CLASES,
            xlabel='Clase predicha',ylabel='Etiqueta real',title='Por clase real (%)' if normalized else 'Conteos (registros)')
    fig.suptitle(title)
    return save(fig,d,name)


def figures(d):
    outputs=[];sns.set_theme(style='white',context='notebook')
    hist=read_json(d/'historico/metricas.json')
    for key in ['principal_dummy','principal_arbol','principal_logistica','principal_random_forest','prueba_logistica']:
        outputs.append(confusion(hist[key]['metrics'],d,'historico_'+key,'Histórico Fase 4 — '+key))
    confirms=read_json(d/'confirmacion/resultados.json')
    for protocol in ['exterior_OOF','confirmacion_interna']:
        for family in ['referencia']+MODELOS:
            met=(read_json(d/'principal/metricas_exteriores.json')[family]['metrics'] if protocol=='exterior_OOF' else confirms['principal'][family]['metrics'])
            outputs.append(confusion(met,d,f'{protocol}_{family}',f'{protocol} — {family} — 14 predictores'))
    table=pd.read_csv(d/'comparaciones/comparacion_modelos.csv',sep=';')
    selected=table[(table.scenario=='principal')&(table.protocol.isin(['exterior_OOF','confirmacion_interna']))]
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    for ax,metric,title in zip(axes,['macro_f1','recall_high','precision_high'],['Macro F1','Recall High','Precision High']):
        selected.pivot(index='family',columns='protocol',values=metric).plot.bar(ax=ax,rot=15,ylim=(0,1))
        ax.set(title=title,xlabel='Modelo',ylabel='Puntuación');ax.legend(fontsize=7,title='Protocolo')
        if metric=='precision_high':ax.axhline(.6,color='black',ls='--',lw=1)
    outputs.append(save(fig,d,'comparacion_protocolos'))
    # Umbrales de la configuración seleccionada: datos interiores, nunca confirmación.
    frozen=read_json(d/'configuraciones_congeladas.json')
    for family in MODELOS:
        t=pd.read_csv(d/'principal/seleccion_final/evaluacion_umbrales.csv',sep=';')
        cfg=frozen['settings']['principal']['families'][family]
        t=t[(t.family==family)&(t.config_index==cfg['config_index'])&(t.threshold!='argmax')].copy()
        t['threshold']=pd.to_numeric(t.threshold);t=t.sort_values('threshold')
        fig,axes=plt.subplots(2,3,figsize=(13,6),constrained_layout=True)
        for ax,col,label in zip(axes.flat,['precision_high','recall_high','macro_f1','fn_high','fp_high','accuracy'],
                    ['Precision High','Recall High','Macro F1','Falsos negativos High','Falsos positivos High','Accuracy']):
            ax.plot(t.threshold,t[col],'o-',color='#287C8E');ax.set(title=label,xlabel='Umbral High',
                ylabel='Registros' if col in ['fn_high','fp_high'] else 'Puntuación')
            if col not in ['fn_high','fp_high']:ax.set_ylim(0,1)
            if cfg['threshold'] is not None:ax.axvline(cfg['threshold'],color='#B2513B',ls='--')
            if col=='precision_high':ax.axhline(.6,color='black',ls=':')
        fig.suptitle(f'{family}: sensibilidad al umbral — predicciones interiores OOF de selección final')
        outputs.append(save(fig,d,f'umbrales_interiores_{family}'))
    fig,ax=plt.subplots(figsize=(7,5),constrained_layout=True)
    for family in ['referencia']+MODELOS:
        f=pd.read_csv(d/'principal'/f'{family}_predicciones_exteriores.csv',sep=';')
        p,r,_=precision_recall_curve(f.actual.eq('High'),f.prob_High)
        ax.plot(r,p,label=family)
    ax.axhline(.6,color='black',ls='--',label='Precision mínima acordada')
    ax.set(xlim=(0,1),ylim=(0,1),xlabel='Recall High',ylabel='Precision High',title='High frente a las demás — probabilidades exteriores OOF')
    ax.legend();outputs.append(save(fig,d,'precision_recall_exterior'))
    source=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    for family in MODELOS:
        f=pd.read_csv(d/'principal'/f'{family}_predicciones_exteriores.csv',sep=';')
        actual=f.actual.eq('High');pred=f.predicted.eq('High')
        groups={'High detectado':actual&pred,'High→Medium':actual&f.predicted.eq('Medium'),
                'High→Low':actual&f.predicted.eq('Low'),'No High→High':~actual&pred}
        fig,axes=plt.subplots(1,2,figsize=(12,4.2),constrained_layout=True)
        for label,mask in groups.items():
            if mask.any():axes[0].hist(f.loc[mask,'prob_High'],bins=np.linspace(0,1,26),histtype='step',linewidth=1.5,label=f'{label} (n={mask.sum()})')
        axes[0].set(xlabel='Probabilidad estimada de etiqueta High',ylabel='Registros',title='Distribución de probabilidades por error')
        axes[0].legend(fontsize=7)
        counts=[int(mask.sum()) for mask in groups.values()]
        axes[1].bar(range(4),counts,color=['#2E7D5B','#B2513B','#D59954','#71899A'])
        axes[1].set(xticks=range(4),xticklabels=['High\ndetectado','High→\nMedium','High→\nLow','No High\n→High'],ylabel='Registros',title='Aciertos y errores prioritarios')
        for i,n in enumerate(counts):axes[1].text(i,n+max(counts)*.015,str(n),ha='center')
        fig.suptitle(f'{family} — evaluación exterior OOF')
        outputs.append(save(fig,d,f'errores_probabilidades_{family}'))
        fig,axes=plt.subplots(2,3,figsize=(13,7),constrained_layout=True)
        variables=['Weekly_GenAI_Hours','Perceived_AI_Dependency','Anxiety_Level_During_Exams','Traditional_Study_Hours','Pre_Semester_GPA','Post_Semester_GPA']
        units=['h/semana','puntos observados 1–10','puntos observados 1–10','h/semana','puntos GPA','puntos GPA']
        xx=source.iloc[f._row_id].reset_index(drop=True)
        for ax,col,unit in zip(axes.flat,variables,units):
            data=[xx.loc[actual&pred,col],xx.loc[actual&~pred,col]]
            art=ax.boxplot(data,tick_labels=['High detectado','High omitido'],patch_artist=True,orientation='vertical',flierprops={'markersize':1.5,'marker':'.','alpha':.3})
            for box,color in zip(art['boxes'],['#74AA9A','#C47761']):box.set_facecolor(color)
            ax.set(title=col.replace('_',' '),ylabel=unit)
        fig.suptitle(f'{family} — comparación de High reales: detectados y omitidos (OOF)')
        outputs.append(save(fig,d,f'boxplots_high_{family}'))
        counts=pd.crosstab(xx.loc[actual,'Primary_Use_Case'],np.where(pred[actual],'Detectado','Omitido'),normalize='columns').mul(100)
        fig,ax=plt.subplots(figsize=(9,4),constrained_layout=True);counts.plot.barh(ax=ax)
        ax.set(title=f'{family}: uso principal entre High detectados y omitidos',xlabel='Porcentaje dentro del grupo (%)',ylabel='Primary Use Case')
        ax.legend(title='High real')
        outputs.append(save(fig,d,f'uso_principal_high_{family}'))
    cal=pd.read_csv(d/'comparaciones/calibracion.csv',sep=';')
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    for ax,c in zip(axes,CLASES):
        ax.plot([0,1],[0,1],'--',color='gray',label='Referencia ideal')
        for family in MODELOS:
            a=cal[(cal.dataset==f'confirmacion_interna_principal_{family}')&(cal['class']==c)]
            ax.plot(a.mean_probability,a.observed_frequency,'o-',label=family)
        ax.set(title=c,xlabel='Probabilidad media estimada',ylabel='Frecuencia observada',xlim=(0,1),ylim=(0,1));ax.legend(fontsize=8)
    fig.suptitle('Fiabilidad por clase — confirmación interna; no calibración clínica')
    outputs.append(save(fig,d,'calibracion_confirmacion'))
    agreement=pd.read_csv(d/'comparaciones/coincidencias_resumen.csv',sep=';')
    fig,axes=plt.subplots(1,2,figsize=(13,4),constrained_layout=True)
    for ax,kind in zip(axes,['agreement','high_agreement']):
        a=agreement[(agreement.protocol=='confirmacion_interna')&(agreement.type==kind)]
        if kind=='high_agreement':a=a[a.category!='No_High']
        ax.barh(a.category.str.replace('_',' '),a.n,color='#346B86')
        ax.set(xlabel='Registros',title='Aciertos compartidos/exclusivos' if kind=='agreement' else 'High: detectados y omitidos')
    outputs.append(save(fig,d,'coincidencias_modelos'))
    imp=pd.read_csv(d/'interpretabilidad/importancia_variables.csv',sep=';')
    for family in MODELOS:
        a=imp[(imp.family==family)&(imp.method=='permutation_macro_f1')].sort_values('mean')
        fig,ax=plt.subplots(figsize=(9,5.5),constrained_layout=True)
        ax.barh(a.feature,a['mean'],xerr=a['std'],color='#287C8E');ax.axvline(0,color='black',lw=.8)
        ax.set(xlabel='Caída media de Macro F1 (± DE de 5 repeticiones)',title=f'{family}: permutación de variables originales — validación')
        outputs.append(save(fig,d,f'permutacion_{family}'))
    a=imp[(imp.family=='arbol')&(imp.method=='impurity')].nlargest(12,'mean').sort_values('mean')
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True);ax.barh(a.feature,a['mean']);ax.set(xlabel='Importancia relativa por impureza',title='Árbol: 12 variables transformadas más importantes')
    outputs.append(save(fig,d,'impureza_arbol'))
    model=joblib.load(d/'confirmacion/principal_arbol.joblib');info=read_json(d/'interpretabilidad/arbol_estructura_y_rutas.json')
    fig,ax=plt.subplots(figsize=(24,11));plot_tree(model.pipeline.named_steps['clasificador'],max_depth=2,
        feature_names=info['feature_names'],class_names=info['estimator_classes'],filled=True,rounded=True,fontsize=8,ax=ax)
    ax.set_title('Árbol evaluado: raíz y dos niveles; resto truncado. La regla High se aplica después.')
    outputs.append(save(fig,d,'arbol_estructura'))
    coeff=pd.read_csv(d/'interpretabilidad/coeficientes_logistica.csv',sep=';')
    fig,axes=plt.subplots(1,3,figsize=(21,6),sharex=True,constrained_layout=True)
    for ax,c in zip(axes,CLASES):
        a=coeff[coeff['class']==c].copy();a['magnitude']=a.coefficient.abs();a=a.nlargest(8,'magnitude').sort_values('coefficient')
        ax.barh(a.feature,a.coefficient,color=['#B2513B' if v<0 else '#287C8E' for v in a.coefficient]);ax.axvline(0,color='black',lw=.8)
        ax.set(title=c,xlabel='Coeficiente (logit)');ax.tick_params(axis='y',labelsize=7)
    fig.suptitle('Logística: coeficientes de mayor magnitud por clase; escala común')
    outputs.append(save(fig,d,'coeficientes_logistica'))
    return outputs


def cluster_figures(d):
    out=d/'kmeans';r=read_json(out/'evaluacion.json');table=pd.read_csv(out/'evaluacion_clusters.csv',sep=';')
    p=pd.read_csv(out/'perfiles_clusters.csv',sep=';');risk=pd.read_csv(out/'distribucion_riesgo.csv',sep=';')
    outputs=[]
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    for ax,col,title in zip(axes,['silhouette_sample','davies_bouldin','calinski_harabasz'],['Silhouette (mayor mejor)','Davies–Bouldin (menor mejor)','Calinski–Harabasz (mayor mejor)']):
        ax.plot(table.k,table[col],'o-');ax.axvline(3,color='#B2513B',ls='--');ax.set(title=title,xlabel='k',ylabel='Índice')
        if col=='silhouette_sample':ax.axhline(.60,color='black',ls=':',label='Meta nueva >0,60');ax.legend(fontsize=8)
    outputs.append(save(fig,d,'kmeans_indices'))
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    for ax,col,title in zip(axes,['n','percent_high_within','percent_all_high'],['Tamaño de perfil','High dentro del perfil','Concentración de todos los High']):
        ax.bar(p.Cluster,p[col],color=['#346B86','#B2513B','#729E86'])
        ax.set(title=title,xlabel='Cluster (ID arbitrario)',ylabel='Registros' if col=='n' else 'Porcentaje (%)')
        ax.set_xticks([0,1,2])
        for i,v in zip(p.Cluster,p[col]):ax.text(i,v+max(p[col])*.015,str(int(v)) if col=='n' else f'{v:.2f} %',ha='center',fontsize=9)
        ax.set_ylim(0,max(p[col])*1.15)
        if col=='percent_high_within':ax.axhline(24.974,color='black',ls='--')
    outputs.append(save(fig,d,'kmeans_perfiles'))
    fig,ax=plt.subplots(figsize=(7,4.5),constrained_layout=True)
    counts=risk[CLASES];counts.index=risk.Cluster
    counts.div(counts.sum(axis=1),axis=0).mul(100).plot.bar(stacked=True,ax=ax,color=['#6C9E8B','#96AFC4','#B2513B'],rot=0)
    ax.set(title='Distribución de etiquetas posterior al agrupamiento',xlabel='Cluster',ylabel='Porcentaje dentro del cluster (%)',ylim=(0,100))
    outputs.append(save(fig,d,'kmeans_riesgo'))
    centers=pd.read_csv(out/'centroides.csv',sep=';');bundle=joblib.load(out/'segmentacion_descriptiva.joblib')
    standardized=bundle['scaler'].transform(centers[r['variables']])
    fig,ax=plt.subplots(figsize=(10,3.5),constrained_layout=True)
    sns.heatmap(standardized,annot=True,fmt='.2f',cmap='RdBu_r',center=0,
                xticklabels=[c.replace('_',' ') for c in r['variables']],yticklabels=centers.Cluster,ax=ax)
    ax.set(title='Centroides: desviaciones estandarizadas respecto del CSV',xlabel='Variable',ylabel='Cluster');ax.tick_params(axis='x',rotation=25,labelsize=8)
    outputs.append(save(fig,d,'kmeans_centroides'))
    s=pd.read_csv(out/'silhouette_muestra.csv',sep=';');fig,ax=plt.subplots(figsize=(8,5),constrained_layout=True);offset=0
    for c,g in s.groupby('Cluster'):
        values=np.sort(g.silhouette.to_numpy());ax.fill_betweenx(np.arange(offset,offset+len(g)),0,values,alpha=.7,label=f'Cluster {c}')
        offset+=len(g)+100
    ax.axvline(r['metrics']['silhouette_sample'],color='black',ls='--',label='Media muestra')
    ax.set(title='Silhouette por perfil — muestra fija de 10.000',xlabel='Coeficiente silhouette',ylabel='Registros ordenados por perfil');ax.legend(fontsize=8)
    outputs.append(save(fig,d,'kmeans_silhouette'))
    return outputs
