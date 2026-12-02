"""Ejecuta la segunda iteración sin cambiar el selector ni módulos de la primera."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wrangler/05_EVALUACION'))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('etapa',choices=['preparar','optimizar','congelar','confirmar','exportar','analizar','informar','verificar','notebook','todo'])
    p.add_argument('--desde',choices=['raiz','carpeta'],default='raiz')
    args=p.parse_args()
    from scripts.iteracion_2 import core,busqueda
    if args.etapa=='preparar':print(core.prepare().relative_to(ROOT));return
    d=core.current()
    if args.etapa=='optimizar':busqueda.nested(d)
    elif args.etapa=='congelar':busqueda.freeze(d)
    elif args.etapa=='confirmar':busqueda.confirm(d)
    elif args.etapa=='exportar':print(json.dumps(busqueda.export(d),ensure_ascii=False,indent=2))
    elif args.etapa in ['analizar','informar']:
        from scripts.iteracion_2 import analisis
        if args.etapa=='analizar':analisis.analyze(d)
        else:analisis.report(d)
    elif args.etapa in ['verificar','notebook']:
        from scripts.iteracion_2 import verificacion
        if args.etapa=='verificar':print(json.dumps(verificacion.verify(d),ensure_ascii=False,indent=2))
        else:verificacion.notebook(d,args.desde)
    else:
        busqueda.nested(d);busqueda.freeze(d);busqueda.confirm(d);busqueda.export(d)
        from scripts.iteracion_2 import analisis,verificacion
        analisis.analyze(d);analisis.report(d);verificacion.verify(d)
        verificacion.notebook(d,'raiz');verificacion.notebook(d,'carpeta');verificacion.manifest(d)


if __name__=='__main__':
    from datetime import datetime,timezone
    import time
    started=datetime.now(timezone.utc).isoformat();clock=time.perf_counter();success=False
    try:
        main();success=True
    finally:
        pointer=ROOT/'wrangler/05_EVALUACION/artefactos/experimento_iteracion_2.json'
        if pointer.exists():
            from scripts.base import read_json,write_json
            folder=pointer.parent/read_json(pointer)['experiment_id']/'operacional'
            name=(sys.argv[1] if len(sys.argv)>1 else 'sin_etapa')
            record={'stage':name,'started_utc':started,'finished_utc':datetime.now(timezone.utc).isoformat(),
                'wall_seconds':time.perf_counter()-clock,'success':success,'args':sys.argv[1:]}
            # Un registro nuevo por invocación: no reemplazar duraciones anteriores.
            filename=started.replace(':','').replace('.','').replace('+','_')+'_'+name+'.json'
            write_json(folder/filename,record)
