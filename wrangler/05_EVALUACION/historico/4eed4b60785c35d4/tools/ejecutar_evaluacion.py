"""Fase 5: etapas auditables, sin reoptimizar sobre prueba histórica."""
from pathlib import Path
import argparse
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wrangler/05_EVALUACION'))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('etapa',choices=['auditar','preparar','optimizar','congelar','confirmar','exportar',
                                  'analizar','kmeans','informar','verificar','notebooks','todo'])
    p.add_argument('--desde',choices=['raiz','carpeta'],default='raiz')
    p.add_argument('--historicos',action='store_true')
    args=p.parse_args()
    from scripts import auditoria as audit,optimizacion as opt
    if args.etapa=='auditar':
        r=audit.repair()
        if args.historicos:r['legacy_verifiers']=audit.historical_verifiers()
        print(json.dumps(r,ensure_ascii=False,indent=2));return
    if args.etapa=='preparar':print(opt.prepare().relative_to(ROOT));return
    d=opt.current()
    if args.etapa=='optimizar':opt.nested(d)
    elif args.etapa=='congelar':opt.freeze(d)
    elif args.etapa=='confirmar':opt.confirm(d)
    elif args.etapa=='exportar':print(json.dumps(opt.export(d),ensure_ascii=False,indent=2))
    elif args.etapa in ['analizar','kmeans','informar']:
        from scripts import evaluacion as ev
        if args.etapa=='analizar':ev.analyze(d)
        elif args.etapa=='kmeans':ev.kmeans(d)
        else:ev.report(d)
    elif args.etapa in ['verificar','notebooks']:
        from scripts import verificacion as verify
        if args.etapa=='verificar':print(json.dumps(verify.verify(d),ensure_ascii=False,indent=2))
        else:verify.notebooks(d,args.desde)
    else:
        opt.nested(d);opt.freeze(d);opt.confirm(d);opt.export(d)
        from scripts import evaluacion as ev,verificacion as verify
        ev.analyze(d);ev.kmeans(d);ev.report(d);verify.verify(d)
        verify.notebooks(d,'raiz');verify.notebooks(d,'carpeta')
        ev.report(d);verify.manifest(d)


if __name__=='__main__':main()
