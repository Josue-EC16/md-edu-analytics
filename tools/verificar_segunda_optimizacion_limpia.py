"""Verifica el contenido actual destinado a Git en una copia sin entorno ni cachés previos."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wrangler/05_EVALUACION'))


def main():
    from scripts.iteracion_2.core import current,sha,write_json,read_json,FASE
    from scripts.iteracion_2.verificacion import manifest
    d=current();manifest(d);start=time.perf_counter()
    names=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
    names.update(subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0'))
    names=sorted(names-{''})
    assert not any({'.git','.cache','.venv','venv','__pycache__'}&set(Path(p).parts) for p in names)
    # Dos pases de hash-object sin -w: compara bytes con la representación que producirían los filtros de Git.
    payload=('\n'.join(names)+'\n').encode('utf-8')
    raw=subprocess.check_output(['git','hash-object','--no-filters','--stdin-paths'],cwd=ROOT,input=payload).splitlines()
    normalized=subprocess.check_output(['git','hash-object','--stdin-paths'],cwd=ROOT,input=payload).splitlines()
    assert len(raw)==len(normalized)==len(names)
    differences=[p for p,a,b in zip(names,raw,normalized) if a!=b]
    assert not differences, f'Git cambiaría bytes y huellas: {differences}'
    cache=ROOT/'.cache';cache.mkdir(exist_ok=True)
    dest=Path(tempfile.mkdtemp(prefix='fase5_i2_limpia_',dir=cache))
    for rel in names:
        src=ROOT/rel;target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,target);assert sha(src)==sha(target)
    assert not (dest/'.venv').exists() and not (dest/'.git').exists() and not (dest/'.cache').exists()
    print(f'Clean current content copied: {len(names)} files; Git filters preserve all bytes.',flush=True)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env.pop('PYTHONPATH',None)
    command=[sys.executable,'-B','-X','utf8','tools/ejecutar_segunda_optimizacion.py']
    result=subprocess.run(command+['verificar'],cwd=dest,capture_output=True,text=True,encoding='utf-8',check=True,env=env)
    verification=json.loads(result.stdout)
    print('Clean content full verifier PASS',flush=True)
    notebook=subprocess.run(command+['notebook','--desde','carpeta'],cwd=dest,capture_output=True,text=True,encoding='utf-8',check=True,env=env)
    record=json.loads((dest/d.relative_to(ROOT)/'ejecucion_notebook_carpeta.json').read_text(encoding='utf-8'))
    assert record['errors']==0 and not record['stderr']
    assert sha(dest/'wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb')==sha(FASE/'06_segunda_optimizacion.ipynb')
    write_json(d/'copia_limpia.json',{'source':'current final Git-eligible content, not a clone of an older commit',
        'relative_path':dest.relative_to(ROOT).as_posix(),'copied_files':len(names),'all_copied_hashes_match':True,
        'git_filter_byte_equivalence':'PASS','environment_copied':False,'previous_hidden_caches_copied':False,
        'environment':'existing verified Python 3.10.6 / sklearn 1.7.2; new installation not claimed',
        'full_verification':verification,'new_notebook_clean_kernel':'PASS','notebook_output_bytes_identical':True,
        'notebook_code_errors':0,'notebook_cell_stderr':[],
        'kernel_startup_stderr':notebook.stderr,'new_classifier_searches':0,'wall_seconds':time.perf_counter()-start})
    manifest(d)
    print('CLEAN CONTENT, NOTEBOOK AND MODEL RELOAD PASS',flush=True)


if __name__=='__main__':main()
