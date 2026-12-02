"""Pruebas en Chromium local con peticiones externas bloqueadas."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from deployment.build_static_demo import build
from app.repository import digest
from tools.evidencia_despliegue import MODULES, SNAPSHOT_PAGES, WIDTHS, git_context, identity


def wait(url, process):
    for _ in range(60):
        if process.poll() is not None:
            raise RuntimeError("El servidor terminó durante el arranque.")
        try:
            with urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(.25)
    raise RuntimeError(f"Servidor no disponible en {url}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default=os.getenv("EDU_BROWSER", r"C:\Program Files\Google\Chrome\Application\chrome.exe"))
    parser.add_argument("--port", type=int, default=8914)
    parser.add_argument("--static-port", type=int, default=8915)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--static-output", type=Path)
    args = parser.parse_args()
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    static_dir = (args.static_output or Path(tempfile.mkdtemp(prefix="edu-browser-",dir=cache))).resolve()
    evidence = args.output.resolve()
    if evidence.exists() and any(evidence.iterdir()):
        raise ValueError("Usa un destino vacío para conservar las evidencias anteriores.")
    evidence.mkdir(parents=True, exist_ok=True)
    before = identity()
    revision = git_context()
    url = f"http://127.0.0.1:{args.port}"
    static = f"http://127.0.0.1:{args.static_port}/eduanalytics/"
    processes = []
    started = time.perf_counter()
    errors, blocked, flows, responsive, static_modules = [], [], [], {}, []
    try:
        static_site = build(static_dir / "eduanalytics")
        boot = time.perf_counter()
        for command in [
            ["-m","uvicorn","app.main:app","--host","127.0.0.1","--port",str(args.port),"--no-access-log"],
            ["-m","http.server",str(args.static_port),"--bind","127.0.0.1","--directory",str(static_dir)]
        ]:
            processes.append(subprocess.Popen([sys.executable,*command],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
        wait(url+"/api/v1/health/ready",processes[0])
        startup_seconds = time.perf_counter()-boot
        wait(static,processes[1])
        with sync_playwright() as pw:
            kwargs = {"executable_path":args.browser} if Path(args.browser).is_file() else {}
            browser = pw.chromium.launch(headless=True,**kwargs)
            browser_version = browser.version
            ctx = browser.new_context(viewport={"width":1366,"height":900},accept_downloads=True)
            def route(request):
                target = request.request.url
                if target.startswith((url+"/",f"http://127.0.0.1:{args.static_port}/","blob:","data:")):
                    request.continue_()
                else:
                    blocked.append(target)
                    request.abort()
            ctx.route("**/*",route)
            page = ctx.new_page()
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("console",lambda msg: errors.append(msg.text) if msg.type=="error" else None)
            def go(name, origin=url+"/"):
                page.goto(origin+"#"+name)
                page.locator("#nav [data-page="+name+"][aria-current=page]").wait_for(state="attached")
                try:
                    page.locator("main[aria-busy=false] h1").wait_for(timeout=10000)
                except Exception as error:
                    raise AssertionError(f"{name}: {page.locator('main').inner_text()} · {errors}") from error

            go("explorar")
            page.get_by_role("button",name="Explorar",exact=True).click()
            page.locator("#exploreChart .plot-container").wait_for()
            page.locator("[name=chart]").select_option("heatmap")
            page.get_by_role("button",name="Explorar",exact=True).click()
            page.get_by_role("heading",name="Correlaciones de Spearman").wait_for()
            with page.expect_download() as dl:
                page.get_by_role("button",name="Descargar correlaciones CSV").click()
            assert "Spearman" in dl.value.path().read_text(encoding="utf-8")
            flows += ["exploración","Spearman y exportación de correlaciones"]
            go("segmentos")
            page.locator("[data-category=Burnout_Risk_Level]").select_option("High")
            page.get_by_role("button",name="Aplicar filtros").click()
            page.locator("#filtered").get_by_text("100,000 %",exact=True).wait_for()
            page.get_by_text("La proporción del subconjunto está condicionada",exact=False).wait_for()
            go("recomendaciones")
            page.get_by_role("heading",name="Proporción condicionada por la etiqueta").wait_for()
            assert not page.get_by_role("heading",name="Examinar los hábitos del grupo").count()
            page.locator("#ruleContext select").select_option("1")
            page.get_by_role("button",name="Consultar").click()
            page.get_by_role("heading",name="Examinar los hábitos del grupo").wait_for()
            flows += ["filtro High y recomendación condicionada","recomendación de perfil K-means"]
            go("segmentos")
            page.locator("[data-min=Weekly_GenAI_Hours]").fill("200")
            page.locator("[data-max=Weekly_GenAI_Hours]").fill("210")
            page.get_by_role("button",name="Aplicar filtros").click()
            page.get_by_text("Ningún registro coincide",exact=False).wait_for()
            page.get_by_role("button",name="Restablecer").click()
            page.locator("#filtered").get_by_text("50.000",exact=True).wait_for()
            flows += ["filtro vacío y restablecer"]
            go("simulador")
            def simulate():
                page.locator("input[name=ack]").check()
                page.get_by_role("button",name="Ejecutar simulación").click()
                page.get_by_text("Resultado actualizado.").wait_for()
            simulate()
            page.get_by_role("heading",name="Ruta exacta del árbol").wait_for()
            page.screenshot(path=str(evidence/"simulador.png"),full_page=True)
            page.get_by_role("button",name="Formulario").click()
            simulate()
            page.get_by_role("button",name="CSV",exact=True).click()
            page.locator("input[type=file]").set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":b'"invalid'})
            page.locator("input[name=ack]").check()
            page.get_by_role("button",name="Ejecutar simulación").click()
            page.get_by_text("Formato CSV inválido en línea 1",exact=False).wait_for()
            sample = ctx.request.get(url+"/api/v1/simulation/template?example=true").body()
            page.locator("input[type=file]").set_input_files({"name":"academico.csv","mimeType":"text/csv","buffer":sample})
            simulate()
            with page.expect_download():
                page.get_by_role("button",name="Descargar resultados CSV").click()
            flows += ["simulación de ejemplo, formulario y lote","mensaje de CSV inválido y descarga"]
            go("exportar")
            page.locator("[name=format]").select_option("csv")
            with page.expect_download() as dl:
                page.get_by_role("button",name="Generar reporte").click()
            assert "generated_utc" in dl.value.path().read_text(encoding="utf-8")
            page.locator("[name=format]").select_option("html")
            with page.expect_download():
                page.get_by_role("button",name="Generar reporte").click()
            flows += ["reporte CSV con metadatos y reporte HTML"]
            go("evaluacion")
            page.locator("#protocol").select_option("confirmacion_interna")
            page.get_by_text("Fase 5 · Iteración 2",exact=True).first.wait_for()
            page.get_by_role("columnheader",name="F2 High",exact=True).wait_for()
            page.get_by_text("Origen y tipo de evidencia").click()
            page.get_by_text("Recalculado retrospectivamente",exact=True).first.wait_for()
            go("metodologia")
            assert page.locator(".crisp .panel").count()==6 and page.locator(".crisp-loop").count()==2
            for src in page.locator(".crisp-sources a").all():
                assert ctx.request.get(url+"/"+src.get_attribute("href").removeprefix("./")).ok
            assert ctx.request.get(url+"/ui/vendor/swagger-ui-bundle.js").ok
            assert ctx.request.get(url+"/docs").ok
            assert ctx.request.get(url+"/vendor/plotly.min.js").ok
            flows += ["historial con F2 y procedencia","CRISP-DM, dos retornos y fuentes locales","Swagger y Plotly locales"]
            for width in WIDTHS:
                page.set_viewport_size({"width":width,"height":900})
                responsive[str(width)] = []
                for name in MODULES:
                    go(name)
                    if name in ("inicio","arbol","logistica","perfiles","evaluacion","metodologia"):
                        page.locator(".chart.js-plotly-plot").first.wait_for()
                    page.wait_for_function("document.documentElement.scrollWidth <= window.innerWidth",timeout=5000)
                    if width==390 and name=="evaluacion":
                        grid=page.locator("#history .scroll").first
                        assert grid.evaluate("(e) => e.scrollWidth>e.clientWidth && getComputedStyle(e.querySelector('td')).whiteSpace==='nowrap'")
                    responsive[str(width)].append(name)
                    if width in [1366,390] and name in ("inicio","metodologia","evaluacion"):
                        if name=="metodologia":
                            page.locator(".crisp-loop").first.scroll_into_view_if_needed()
                        if name=="evaluacion":
                            page.locator("#history").scroll_into_view_if_needed()
                        page.screenshot(path=str(evidence/f"{name}-{width}.png"),full_page=False)
                if width == 390:
                    page.goto(url+"/?keyboard-check#inicio")
                    page.locator("main[aria-busy=false] h1").wait_for()
                    button = page.get_by_role("button",name="Menú")
                    page.locator(".skip").focus()
                    page.keyboard.press("Tab")
                    assert button.evaluate("e => e === document.activeElement && e.matches(':focus-visible') && getComputedStyle(e).outlineStyle !== 'none'")
                    page.keyboard.press("Enter")
                    page.locator("#sidebar.open").wait_for()
                    page.keyboard.press("Escape")
                    assert not page.locator("#sidebar.open").count()
                    go("explorar")
                    page.locator("[name=chart]").select_option("heatmap")
                    page.get_by_role("button",name="Explorar",exact=True).click()
                    page.get_by_role("heading",name="Correlaciones de Spearman").wait_for()
                    page.wait_for_function("document.documentElement.scrollWidth <= window.innerWidth")
                    flows += ["foco y menú por teclado y exploración funcional a 390 px"]
            for name in SNAPSHOT_PAGES:
                go(name, static)
                if name=="simulador":
                    page.get_by_text("Conecta una API",exact=False).wait_for()
                if name=="metodologia":
                    assert page.locator(".crisp-loop").count()==2
                    assert ctx.request.get(static+"fuentes/05-evaluacion.md").ok
                if name=="evaluacion":
                    page.get_by_role("columnheader",name="F2 High",exact=True).wait_for()
                static_modules.append(name)
            unexpected_errors = [msg for msg in errors if "status of 422" not in msg]
            assert not unexpected_errors, unexpected_errors
            assert len(errors) <= 1, errors   # CSV inválido induce el único 422 esperado.
            assert not blocked,blocked
            browser.close()
        assert before==identity(), "Archivos o configuración cambiaron durante la ejecución."
        report = {"status":"pass","timestamp":datetime.now(timezone.utc).isoformat(),"git":revision,"build":before,
                  "modules":MODULES,"viewports":WIDTHS,"external_requests":blocked,"console_errors":unexpected_errors,
                  "expected_client_validation_responses":len(errors),"responsive":responsive,"flows":flows,
                  "static_modules":static_modules,"browser_version":browser_version,"startup_readiness_seconds":startup_seconds,
                  "duration_seconds":time.perf_counter()-started,"static_snapshot_sha256":digest(static_site/"snapshot.json"),
                  "captures":{p.name:digest(p) for p in sorted(evidence.glob("*.png"))}}
        (evidence/"navegador.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({k:v for k,v in report.items() if k!="build"},ensure_ascii=False))
    except Exception as error:
        (evidence/"navegador.json").write_text(json.dumps({"status":"fail","error":str(error),"git":revision,
            "build":before,"console_errors":errors,"external_requests":blocked,"flows":flows,"responsive":responsive},
            ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
        raise
    finally:
        for process in processes:
            process.terminate()
            process.wait(timeout=15)


if __name__=="__main__":
    main()
