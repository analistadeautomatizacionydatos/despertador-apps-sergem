import sys
import time
from playwright.sync_api import sync_playwright

URLS_APPS = [
    "https://auditoriasergem-b5fmsrcsmldjt297pkbcet.streamlit.app/",
    "https://automatizacioncuentascobro-mc522jamiklvxlltpjhb8g.streamlit.app/",
    "https://automatizacionimpresionplanillassergem-fy9nskoxzjjsuednbvwnx8.streamlit.app/",
    "https://automatizacionsergemcanaveral-g75npuka98phcmkprnmwhp.streamlit.app/",
    "https://bluemareappgerencial-e3kprnbqzsqbebmwpkp9lc.streamlit.app/",
    "https://blumare-despachos-q45bu7xnguhecu4w8kdenk.streamlit.app/",
    "https://cargamasivapagossenalmas-2ytdv638txgtfhvhvueyve.streamlit.app/",
    "https://conexion-pagos-isp-aujjnccwxzvi4xqpmefrj2.streamlit.app/",
    "https://facturacionautomaticasenalmas-sjk4l642b26omvzqmkn4jh.streamlit.app/",
    "https://indicadoressergem-v8unrsuexspnaq2w42ax3p.streamlit.app/",
    "https://repartos-mzaur5xsptkmmbaudp7kqw.streamlit.app/"
]

def app_cargada_en_frames(page):
    """Revisa si el contenedor de Streamlit ya es visible en la página o en algún iframe."""
    for frame in page.frames:
        try:
            if frame.locator('[data-testid="stAppViewContainer"], .stApp').count() > 0:
                return True
        except Exception:
            continue
    return False

def esperar_app_lista(page, timeout_segundos=150):
    """Espera activamente hasta que la app cargue dentro de su iframe."""
    inicio = time.time()
    while time.time() - inicio < timeout_segundos:
        if app_cargada_en_frames(page):
            return True
        page.wait_for_timeout(2000)
    return False

def despertar_todas():
    errores = []
    print(f"🚀 Iniciando revisión de {len(URLS_APPS)} aplicaciones...", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        for i, url in enumerate(URLS_APPS, start=1):
            print(f"\n[{i}/{len(URLS_APPS)}] 🔗 Visitando: {url}", flush=True)
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(4000)

                boton = page.locator('button:has-text("Yes, get this app back up!")')
                if boton.count() == 0:
                    for frame in page.frames:
                        b_frame = frame.locator('button:has-text("Yes, get this app back up!")')
                        if b_frame.count() > 0:
                            boton = b_frame
                            break

                if boton.count() > 0:
                    print("⚠️ App dormida (Zzz). Haciendo clic para despertar...", flush=True)
                    boton.first.click()
                    if esperar_app_lista(page, timeout_segundos=150):
                        page.wait_for_timeout(4000)
                        print("🎉 ¡Despertada y verificada dentro del iframe!", flush=True)
                    else:
                        raise TimeoutError("Se hizo clic pero la app no cargó en 150s.")
                else:
                    if esperar_app_lista(page, timeout_segundos=45):
                        page.wait_for_timeout(2000)
                        print("✅ Ya estaba despierta y verificada.", flush=True)
                    else:
                        raise TimeoutError("No apareció botón de despertar ni cargó la app en 45s.")

            except Exception as e:
                print(f"❌ Error con {url}: {e}", flush=True)
                errores.append(url)

        browser.close()
        print("\n🛑 Navegador cerrado.", flush=True)

    if errores:
        print(f"\n⚠️ Resumen: Fallaron {len(errores)} aplicaciones:", flush=True)
        for err in errores:
            print(f" - {err}", flush=True)
        sys.exit(1)
    else:
        print("\n✨ ¡Todas las aplicaciones están despiertas y operativas!", flush=True)

if __name__ == "__main__":
    despertar_todas()
