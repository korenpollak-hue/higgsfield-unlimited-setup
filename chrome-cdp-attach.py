#!/usr/bin/env python3
"""Chrome CDP Attach — verbindet Playwright an ein laufendes Chrome mit echten Logins.

Nutzt ein dediziertes "Automation"-Profil, damit es nicht mit Korens normalem Chrome kollidiert.
Einmal in dieses Profil einloggen (LinkedIn, Gmail, Airtable etc.) und dann können alle Skills
diese Session mitbenutzen — kein 2FA-Theater, kein Bot-Detection-Stress.

Usage:
    # CLI
    python3 attach.py start          # Chrome mit Debug-Port starten
    python3 attach.py status         # Läuft Chrome im Debug-Modus?
    python3 attach.py kill           # Debug-Chrome beenden
    python3 attach.py open <url>     # URL im Debug-Chrome öffnen

    # Als Library (in anderen Skills)
    from attach import get_browser
    with get_browser() as browser:
        page = browser.contexts[0].pages[0]  # aktiver Tab
        page.goto("https://linkedin.com/...")
"""

from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEBUG_PORT = 9223
PROFILE_DIR = Path.home() / "Library/Application Support/Google/Chrome-Automation"
CDP_URL = f"http://127.0.0.1:{DEBUG_PORT}"


def is_running() -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(0.3)
    try:
        return sock.connect_ex(("127.0.0.1", DEBUG_PORT)) == 0
    finally:
        sock.close()


def get_ws_endpoint() -> str:
    with urllib.request.urlopen(f"{CDP_URL}/json/version", timeout=2) as r:
        data = json.loads(r.read())
    return data["webSocketDebuggerUrl"]


def start_chrome() -> None:
    if is_running():
        print(f"Chrome läuft bereits auf Port {DEBUG_PORT}")
        return

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        CHROME_BIN,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={PROFILE_DIR}",
        "--remote-allow-origins=*",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for _ in range(40):
        time.sleep(0.25)
        if is_running():
            print(f"Chrome gestartet auf Port {DEBUG_PORT}")
            print(f"Profil: {PROFILE_DIR}")
            print()
            print("Erster Start? Logge dich jetzt manuell ein bei:")
            print("  - LinkedIn")
            print("  - Gmail")
            print("  - Airtable")
            print("Danach merkt sich Chrome die Sessions im Automation-Profil.")
            return
    print("Chrome konnte nicht gestartet werden", file=sys.stderr)
    sys.exit(1)


def kill_chrome() -> None:
    subprocess.run(
        ["pkill", "-f", f"--user-data-dir={PROFILE_DIR}"],
        check=False,
    )
    print("Debug-Chrome beendet")


def status() -> None:
    if not is_running():
        print(f"Chrome läuft NICHT auf Port {DEBUG_PORT}")
        print(f"Starten mit: python3 {Path(__file__).name} start")
        return
    try:
        with urllib.request.urlopen(f"{CDP_URL}/json", timeout=2) as r:
            tabs = json.loads(r.read())
        print(f"Chrome läuft auf Port {DEBUG_PORT}, {len(tabs)} Tabs offen:")
        for t in tabs[:10]:
            print(f"  - {t.get('title', '?')[:60]}  →  {t.get('url', '')[:80]}")
    except urllib.error.URLError as e:
        print(f"Port offen, aber CDP antwortet nicht: {e}")


def open_url(url: str) -> None:
    if not is_running():
        start_chrome()
        time.sleep(1)
    req = urllib.request.Request(
        f"{CDP_URL}/json/new?{url}",
        method="PUT",
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        tab = json.loads(r.read())
    print(f"Tab geöffnet: {tab.get('url')}")


@contextmanager
def get_browser():
    """Library API: liefert einen verbundenen Playwright-Browser zurück.

    Startet Chrome falls nötig. Schließt Chrome NICHT am Ende —
    die Session soll persistent bleiben.
    """
    from playwright.sync_api import sync_playwright

    if not is_running():
        start_chrome()
        time.sleep(2)

    pw = sync_playwright().start()
    try:
        browser = pw.chromium.connect_over_cdp(CDP_URL)
        yield browser
    finally:
        pw.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("start", help="Chrome mit Debug-Port starten")
    sub.add_parser("status", help="Status prüfen")
    sub.add_parser("kill", help="Debug-Chrome beenden")
    p_open = sub.add_parser("open", help="URL im Debug-Chrome öffnen")
    p_open.add_argument("url")

    args = parser.parse_args()
    if args.cmd == "start":
        start_chrome()
    elif args.cmd == "status":
        status()
    elif args.cmd == "kill":
        kill_chrome()
    elif args.cmd == "open":
        open_url(args.url)


if __name__ == "__main__":
    main()
