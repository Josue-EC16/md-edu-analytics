"""Auditoría actual e histórica separadas; reparación explícita sin regenerar manifiestos antiguos."""
import ast
import io
import json
import subprocess
import sys
import zipfile
import nbformat
import numpy as np
import pandas as pd
from .base import *


def reference_audit():
    m = read_json(PREP/'manifest.json')
    issues = []
    for rel, expected in m['references'].items():
        p = ROOT/rel
        if not p.exists(): issues.append({'file': rel, 'issue': 'missing'})
        elif sha(p) != expected: issues.append({'file': rel, 'issue': 'later_revision'})
    f4 = read_json(HIST/'manifest.json')
    for rel, expected in f4['current_published_files'].items():
        p = ROOT/rel
        if not p.exists(): issues.append({'file': rel, 'issue': 'missing'})
        elif sha(p) != expected: issues.append({'file': rel, 'issue': 'later_revision'})
    return issues


def integrity():
    m = read_json(PREP/'manifest.json')
    assert versions()['Python'] == '3.10.6' and versions()['scikit-learn'] == '1.7.2'
    assert sha(ROOT/m['input']['path']) == m['input']['sha256']
    for rel, info in m['artifacts'].items(): assert sha(PREP/rel) == info['sha256']
    historical = read_json(HIST/'manifest.json')
    for rel, info in historical['artifacts'].items(): assert sha(ROOT/rel) == info['sha256'], rel
    df = pd.read_csv(ROOT/m['input']['path'], sep=';', float_precision='round_trip')
    assert df.shape == (50000,16) and df.Student_ID.is_unique
    assert not df.isna().any().any() and not df.duplicated().any()
    assert df.Burnout_Risk_Level.value_counts().to_dict() == m['input']['class_counts']
    frames=[]; rows=[]
    # Integridad únicamente: nunca devuelve test a la optimización.
    for name in ['train','validation','test']:
        X,y,t=prep.cargar_particion(name,PREP)
        original=df.iloc[t._row_id.to_numpy()]
        pd.testing.assert_frame_equal(X.reset_index(drop=True),original[prep.PREDICTORES].reset_index(drop=True))
        assert np.array_equal(y,original[prep.OBJETIVO])
        frames.append(pd.read_csv(PREP/f'{name}.csv',sep=';',float_precision='round_trip'))
        rows.append({'partition':name,'rows':len(X),**y.value_counts().to_dict()})
    merged=pd.concat(frames).sort_values('_row_id')
    assert merged.Student_ID.is_unique and merged._row_id.tolist()==list(range(50000))
    pd.testing.assert_frame_equal(merged[df.columns].reset_index(drop=True),df)
    return {'source_sha256':sha(ROOT/m['input']['path']),'dataset':[50000,16],
            'classes':m['input']['class_counts'],'kpi_high_percent':24.974,
            'partition_rows':rows,'membership_order_reconstruction':'EXACT',
            'phase3_artifact_hashes':8,'phase4_archived_artifact_hashes':len(historical['artifacts']),
            'phase3_manifest_sha256':sha(PREP/'manifest.json'), 'phase4_manifest_sha256':sha(HIST/'manifest.json')}


def repair():
    cache=ROOT/'.cache/fase5_auditoria';cache.mkdir(parents=True,exist_ok=True)
    baseline=cache/'baseline.json'
    if not baseline.exists():
        paths=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
        write_json(baseline,{'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
                    'tracked_before':{p:sha(ROOT/p) for p in paths if p},'issues_before':reference_audit()})
    changes=[]
    for rel in ['docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md','docs/PROCEDENCIA_DATASET.md','docs/ENTORNO_PROYECTO.md']:
        if not (ROOT/rel).exists():
            data=subprocess.check_output(['git','show',f'e7d0cf0a:{rel}'],cwd=ROOT)
            expected=read_json(PREP/'manifest.json')['references'][rel]
            import hashlib
            assert hashlib.sha256(data).hexdigest()==expected
            (ROOT/rel).write_bytes(data)
            changes.append({'file':rel,'action':'Restored exact historical bytes from e7d0cf0a','sha256':sha(ROOT/rel)})
    for name in ['01_regresion_logistica.ipynb','INFORME_FASE4_MODELADO.md']:
        target=ROOT/'wrangler/04_MODELADO'/name
        saved=HIST/'publicacion/wrangler/04_MODELADO'/name
        if not target.exists() or sha(target)!=sha(saved):
            if target.exists(): (cache/name).write_bytes(target.read_bytes())
            target.write_bytes(saved.read_bytes())
            changes.append({'file':target.relative_to(ROOT).as_posix(),'action':'Restored verified published snapshot','sha256':sha(target)})
    master=ROOT/'docs/notebook_eduanalytics_md.ipynb'
    n=nbformat.read(master,as_version=4); altered=False
    for c in n.cells:
        if c.cell_type=='code' and 'print("\n=== Evaluación Final' in c.source:
            (cache/'maestro_antes.ipynb').write_bytes(master.read_bytes())
            c.source=c.source.replace('print("\n=== Evaluación Final','print("\\n=== Evaluación Final')
            ast.parse(c.source);altered=True
    if altered:
        master.write_text(nbformat.writes(n)+'\n',encoding='utf-8',newline='\n')
        changes.append({'file':master.relative_to(ROOT).as_posix(),'action':'Fixed unterminated string; outputs to be regenerated'})
    rd=ROOT/'README.md';s=rd.read_text(encoding='utf-8')
    replacements={'edu_analitycs_arbol_d_cl.ipynb':'edu_analitycs_arbol_decision_clasificacion.ipynb',
                  'edu_analitycs_Regresion_L.ipynb':'edu_analitycs_Regresion_Logistica.ipynb',
                  'evaluacion1_grupal_proyecto_crisp_autonomo.ipynb':'h3_03_evaluacion1_grupal_proyecto_crisp.ipynb'}
    new=s
    for a,b in replacements.items():new=new.replace(a,b)
    if new!=s:
        rd.write_text(new,encoding='utf-8',newline='\n');changes.append({'file':'README.md','action':'Corrected three deliverable links; historical hash intentionally retained'})
    report={'commit_before':read_json(baseline)['commit'],'issues_before':read_json(baseline)['issues_before'],
            'repairs':changes,'remaining_historical_reference_drift':reference_audit(),
            'historical_manifests_modified':False,'integrity':integrity(),
            'criteria_provenance':{'phase1':'No numerical objectives in verified Phase 1',
                'declared_now_by_user':{'macro_f1':.78,'recall_high':.85,'silhouette_strictly_greater_than':.60}}}
    path=FASE/'configuraciones/auditoria_inicial.json'
    if path.exists():
        prev=read_json(path); report['repairs']=prev['repairs']+changes
    write_json(path,report)
    return report


def historical_verifiers():
    """Ejecutar los verificadores auténticos en una revisión aislada, no falsificar compatibilidad actual."""
    cache=ROOT/'.cache/fase5_auditoria';cache.mkdir(parents=True,exist_ok=True)
    target=cache/'historico_e7d0cf0a'
    if not target.exists():
        content=subprocess.check_output(['git','archive','--format=zip','e7d0cf0a'],cwd=ROOT)
        target.mkdir()
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            for name in archive.namelist():
                resolved=(target/name).resolve()
                assert resolved.is_relative_to(target.resolve())
            archive.extractall(target)
    results={}
    for label,cwd in [('historical_isolated',target),('current',ROOT)]:
        for tool in ['tools/verificar_proyecto.py','tools/verificar_modelado.py']:
            cp=subprocess.run([sys.executable,'-B','-X','utf8',tool],cwd=cwd,capture_output=True,text=True,encoding='utf-8')
            results[label+'/'+tool]={'exit_code':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr}
    write_json(FASE/'configuraciones/verificadores_heredados.json',results)
    return results
