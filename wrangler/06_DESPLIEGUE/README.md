# Fase 6 · Despliegue de EduAnalytics

Aplicación académica retrospectiva para explorar asociaciones, perfiles y resultados experimentales. Requiere Python 3.10.6.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
powershell -File scripts/start.ps1
```

En Linux o macOS, instalar con `.venv/bin/python -m pip install -r requirements.txt` e iniciar con `sh scripts/start.sh`. Abrir http://localhost:8000 y consultar la API en http://localhost:8000/docs.

- [Plan de despliegue](PLAN_DESPLIEGUE.md) y [mantenimiento](PLAN_MANTENIMIENTO.md).
- [Manual de usuario](MANUAL_USUARIO.md) y [manual técnico](MANUAL_TECNICO.md).
- [Notebook ejecutado](01_despliegue.ipynb) y [pruebas](INFORME_PRUEBAS.md).
- [Informe de Fase 6](INFORME_FASE_6.md), [informe del proyecto](INFORME_FINAL_PROYECTO.md) y [conclusiones](CONCLUSIONES.md).
