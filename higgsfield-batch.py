"""
Higgsfield Batch-Generator — strikter Unlimited-Only Modus

Was es macht: Geht durch alle Prompts in example-prompts.py und generiert
für jeden ein Bild über das Higgsfield Web-UI. WICHTIG: klickt NUR wenn
der Submit-Button im Unlimited-Modus ist (lime, Text "Unlimited"). Niemals
im Credit-Modus. Wenn der Unlimited-Toggle nicht aktiviert ist, wird der
Prompt übersprungen.

Voraussetzung:
- Automation-Chrome läuft auf Port 9223 (siehe playwright-setup.md)
- chrome-cdp-attach.py liegt im selben Ordner
- Du bist im Automation-Chrome bei Higgsfield eingeloggt
- Im Higgsfield Image-Tab ist der Unlimited-Toggle aktiviert

Start: python3 higgsfield-batch.py
"""
import sys, os, time, re
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module

# Chrome-CDP attach Helper (aus chrome-cdp-attach.py im selben Ordner)
spec_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chrome-cdp-attach.py")
import importlib.util
spec = importlib.util.spec_from_file_location("attach", spec_path)
attach = importlib.util.module_from_spec(spec)
spec.loader.exec_module(attach)

# Prompts laden aus example-prompts.py
prompts_mod = import_module("example-prompts")
PROMPTS = prompts_mod.PROMPTS
ORDER = prompts_mod.ORDER

# Wohin speichern?
OUT_DIR = "./output"
os.makedirs(OUT_DIR, exist_ok=True)

LOG_FILE = "/tmp/higgsfield-batch.log"
TODAY = date.today().strftime("%Y%m%d")


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def get_submit_state(page):
    """Liest aus, in welchem Zustand der Submit-Button gerade ist.

    Returnt:
      'Unlimited' wenn Button lime ist und mit 'Unlimited' beginnt → SAFE zu klicken
      'Generate' wenn Button lime ist und mit 'Generate' beginnt → würde Credits ziehen
      None wenn kein passender Button da ist
    """
    return page.evaluate(
        """
    () => {
        for (const b of document.querySelectorAll('button')) {
            const t = (b.innerText || '').trim();
            const r = b.getBoundingClientRect();
            const bg = getComputedStyle(b).backgroundColor;
            // rgb(209, 254, 23) = lime/yellow Higgsfield-Brand
            if (r.height >= 50 && r.width >= 100 && bg.includes('209, 254')) {
                if (t.startsWith('Unlimited')) return 'Unlimited';
                if (t.startsWith('Generate')) return 'Generate';
                return t.substring(0, 30);
            }
        }
        return null;
    }
    """
    )


def toggle_unlimited(page):
    """Klickt den Unlimited-Toggle im Higgsfield-UI an."""
    page.evaluate(
        """
    () => {
        for (const el of document.querySelectorAll('div')) {
            if ((el.textContent || '').trim() === 'Unlimited' && (el.className||'').includes('rounded-xl')) {
                el.click();
                return true;
            }
        }
    }
    """
    )


def ensure_unlimited(page):
    """Versucht bis zu 4x den Unlimited-Modus sicherzustellen."""
    for i in range(4):
        s = get_submit_state(page)
        if s == "Unlimited":
            return True
        if s == "Generate":
            toggle_unlimited(page)
            page.wait_for_timeout(1000)
            continue
        page.wait_for_timeout(1500)
    return False


def collect_urls(page):
    """Sammelt alle aktuell auf der Seite sichtbaren Higgsfield-Bild-URLs."""
    return set(
        page.evaluate(
            f"""
    () => {{
        const out = new Set();
        for (const img of document.querySelectorAll('img')) {{
            const src = img.src || '';
            const m = src.match(/[?&]url=([^&]+)/);
            const inner = m ? decodeURIComponent(m[1]) : src;
            if (inner.includes('cloudfront') && inner.includes('hf_{TODAY}')) out.add(inner);
        }}
        return [...out];
    }}
    """
        )
    )


def click_submit(page):
    """Klickt den Submit-Button — ABER NUR wenn er Unlimited zeigt."""
    return page.evaluate(
        """
    () => {
        for (const b of document.querySelectorAll('button')) {
            const t = (b.innerText || '').trim();
            const r = b.getBoundingClientRect();
            const bg = getComputedStyle(b).backgroundColor;
            if (r.height >= 50 && r.width >= 100 && bg.includes('209, 254') && t.startsWith('Unlimited')) {
                b.click();
                return true;
            }
        }
        return false;
    }
    """
    )


def main():
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    with attach.get_browser() as browser:
        ctx = browser.contexts[0]

        # Bestehenden Higgsfield-Tab finden oder neu öffnen
        page = None
        for p in ctx.pages:
            try:
                if "/ai/image" in p.url:
                    page = p
                    break
            except:
                pass
        if not page:
            page = ctx.new_page()
            page.goto(
                "https://higgsfield.ai/ai/image?model=nano-banana-pro",
                wait_until="domcontentloaded",
                timeout=30000,
            )
            page.wait_for_timeout(4000)

        page.bring_to_front()
        page.wait_for_timeout(2000)

        success = 0
        for i, slug in enumerate(ORDER, 1):
            out = os.path.join(OUT_DIR, f"{slug}.png")

            # Skip wenn schon vorhanden
            if os.path.exists(out) and os.path.getsize(out) > 50000:
                log(f"[{i}/{len(ORDER)}] {slug} ✓ skip (existiert)")
                success += 1
                continue

            prompt = PROMPTS[slug]
            log(f"\n[{i}/{len(ORDER)}] {slug}")

            try:
                before = collect_urls(page)

                # Prompt eintippen
                el = page.locator('[contenteditable="true"][role="textbox"]').first
                el.click()
                page.wait_for_timeout(300)
                page.keyboard.press("Meta+A")
                page.keyboard.press("Delete")
                page.wait_for_timeout(200)
                page.keyboard.type(prompt, delay=1)
                page.wait_for_timeout(800)

                # STRIKT prüfen ob Unlimited aktiv ist
                if not ensure_unlimited(page):
                    log("  ! kein Unlimited-Modus — übersprungen (würde Credits ziehen)")
                    continue

                # Submit klicken (nur wenn Unlimited)
                if not click_submit(page):
                    log("  ! Submit-Button nicht gefunden — übersprungen")
                    continue

                log("  → abgeschickt, warte auf Bild...")

                # Warten auf neues Bild (max 5 Min)
                t0 = time.time()
                new_url = None
                while time.time() - t0 < 300:
                    time.sleep(5)
                    new = collect_urls(page) - before
                    if new:
                        def ts(u):
                            m = re.search(r"hf_(\d{8}_\d{6})", u)
                            return m.group(1) if m else ""
                        new_url = sorted(new, key=ts, reverse=True)[0]
                        log(f"  ✓ {int(time.time()-t0)}s")
                        break

                if not new_url:
                    log("  ! Timeout nach 5 Min — übersprungen")
                    continue

                # Bild runterladen
                resp = page.context.request.get(new_url)
                if resp.ok:
                    with open(out, "wb") as f:
                        f.write(resp.body())
                    log(f"  ✓ gespeichert: {slug}.png ({os.path.getsize(out)//1024} KB)")
                    success += 1
                else:
                    log(f"  ! Download fehlgeschlagen: HTTP {resp.status}")

                # Kurz Pause damit das UI sich erholt
                page.wait_for_timeout(2500)

            except Exception as e:
                log(f"  ! Fehler: {type(e).__name__}: {e}")

        log(f"\nFERTIG. {success}/{len(ORDER)} Bilder generiert.")
        log(f"Output: {os.path.abspath(OUT_DIR)}")


if __name__ == "__main__":
    main()
