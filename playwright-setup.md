# Plan B · Playwright Web-UI Automation (Detail)

Wenn Plan A (MCP) nicht funktioniert oder Credits zieht — dann dieser Weg. Er funktioniert garantiert, ist aber komplexer.

**Kernidee:** Ein Python-Skript fährt einen echten Chrome-Browser, klickt im Higgsfield Web-UI den Unlimited-Toggle an, gibt Prompts ein und lädt Bilder runter. So nutzt es exakt dasselbe Quota wie wenn du es per Hand machst — also unlimited im Ultimate-Plan.

---

## Voraussetzungen

- macOS oder Linux (auf Windows habe ich es nicht getestet)
- Python 3.11+
- Chrome installiert
- Higgsfield Ultimate Account, eingeloggt

---

## Schritt 1 · Playwright installieren

```bash
pip install playwright
playwright install chromium
```

`playwright install chromium` lädt einen separaten Chrome runter (~150 MB). Das ist gewollt — wir wollen einen dedizierten Browser nur für Automation, kein Chaos mit deinem normalen Chrome.

---

## Schritt 2 · Automation-Chrome starten

Das hier ist das Herzstück. Wir starten einen Chrome mit eigenem Profil und Debug-Port. Der bleibt im Hintergrund laufen, du kannst ihn auf einem zweiten Monitor stehen lassen.

```bash
mkdir -p ~/automation-chrome-profile

/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=9223 \
  --user-data-dir=$HOME/automation-chrome-profile \
  --no-first-run \
  --no-default-browser-check &
```

(Auf Linux: `google-chrome` statt `/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome`)

Ein neues Chrome-Fenster öffnet sich. Das ist dein **Automation-Chrome**.

---

## Schritt 3 · Bei Higgsfield einloggen (einmalig)

In dem neu geöffneten Chrome:

1. Gehe zu [higgsfield.ai](https://higgsfield.ai)
2. Logge dich mit deinem Ultimate-Account ein
3. Klicke einmal auf „Image" → Modell „Nano Banana Pro" auswählen
4. **Aktiviere den Unlimited-Toggle** (lime-grüner Button, unten links bei „Generate")
5. Lass das Fenster offen

Der Login bleibt in dem Profil-Ordner gespeichert. Du musst das nie wieder machen, solange du `--user-data-dir=$HOME/automation-chrome-profile` benutzt.

---

## Schritt 4 · `chrome-cdp-attach.py` testen

```bash
python3 chrome-cdp-attach.py
```

Wenn das ohne Fehler durchläuft und „Connected to Chrome" oder ähnliches ausgibt, klappt die Verbindung. Wenn nicht: Port 9223 prüfen, Chrome-Prozess neu starten.

---

## Schritt 5 · Prompts vorbereiten

Öffne `example-prompts.py` und schreibe deine Prompts rein. Format:

```python
STYLE = (
    "Documentary cinematography, Kodak Ektar 100 film stock, fine grain, "
    "natural color grading slight teal-orange, shallow depth of field, "
    "soft natural light, 8k hyperrealistic, 16:9."
)

PROMPTS = {
    "shot-01-aerial-koeln": (
        "Aerial drone shot at golden hour over Köln Altstadt, "
        "Rhine river winding through frame, soft autumn light, "
        "Cologne cathedral visible. " + STYLE
    ),
    "shot-02-interview-mayor": (
        "Documentary portrait of a German mayor in his 50s, "
        "charcoal suit, standing in front of city hall, "
        "looking slightly off-camera mid-interview. " + STYLE
    ),
    # … beliebig viele
}

ORDER = list(PROMPTS.keys())
```

**Wichtig:** Die Slugs (`shot-01-...`) werden zu Dateinamen. Halte sie kurz, mit Bindestrichen, ohne Umlaute oder Sonderzeichen.

---

## Schritt 6 · Batch-Generierung starten

```bash
python3 higgsfield-batch.py
```

Was passiert:

1. Skript verbindet sich zum laufenden Automation-Chrome
2. Findet den schon offenen Higgsfield-Tab (oder öffnet einen neuen)
3. Für jeden Prompt in `PROMPTS`:
   - Tippt den Prompt ins Eingabefeld
   - **Prüft strikt**: ist der Submit-Button im Unlimited-Modus? (lime, Text „Unlimited"). Wenn nicht: überspringen.
   - Klickt Submit
   - Wartet bis ein neues Bild auftaucht (bis zu 5 Minuten)
   - Lädt das Bild runter in den Output-Ordner
4. Loggt alles in `/tmp/higgsfield-batch.log`

Du kannst nebenher arbeiten. Im Automation-Chrome läuft die Generierung sichtbar — schaue ruhig zu.

---

## Schritt 7 · Ergebnisse prüfen

Nach jedem Bild visuell prüfen:
- Stimmt der Inhalt mit dem Prompt überein?
- Cross-Contamination? (Bild zeigt was vom vorherigen Prompt)

Falls ja: Bild löschen, Prompt neu starten mit explizit anderem Wording.

---

## Wenn etwas schiefgeht

### Chrome ist nicht erreichbar

```
Error: connect ECONNREFUSED 127.0.0.1:9223
```

→ Automation-Chrome ist abgestürzt oder nicht gestartet. Schritt 2 wiederholen.

### „No unlimited button"

```
[14:32:11] [3/8] shot-03-...
  ! no unlimited — skip
```

→ Im Automation-Chrome den Unlimited-Toggle wieder aktivieren (siehe Schritt 3, Punkt 4). Manchmal vergisst Higgsfield das nach Inaktivität.

### Bild kommt nicht nach 5 Min

```
  ! timeout
```

→ Higgsfield-Queue ist gerade voll. Skript überspringt, du kannst das später einzeln nachholen.

### Cross-Contamination

Bild zeigt Bauarbeiter, obwohl du „Bürgermeister" gepromptet hast.

→ Nano Banana mischt Context. Lösung:
1. Tab im Automation-Chrome schließen, neuen aufmachen
2. Higgsfield Image-Page laden, Unlimited-Toggle wieder rein
3. Bild einzeln neu prompten

---

## Output-Struktur

Standardmäßig schreibt das Skript in `./output/`. Anpassen in `higgsfield-batch.py`:

```python
OUT_DIR = "./output"  # ändern auf deinen gewünschten Pfad
```

Beispiel-Output:
```
output/
├── shot-01-aerial-koeln.png
├── shot-02-interview-mayor.png
└── shot-03-...
```

---

## Tipps

### Über Nacht laufen lassen

Bei 30+ Bildern Batch-Generierung läuft ca. 30-60 Min. Tipp: Setz dein Mac auf „Nicht in Ruhezustand" (`pmset noidle &`) während der Generierung, sonst pausiert Chrome.

### Parallel arbeiten geht NICHT

Higgsfield erlaubt nur **eine** aktive Generierung pro Account. Wenn du parallel zwei Skripte laufen lässt, wirst du gerate-limited.

### Prompts iterativ verfeinern

Erster Durchlauf — alle Bilder generieren. Dann kritisch durchgehen, schlechte Prompts neu schreiben, einzeln nachgenerieren statt Komplettbatch zu wiederholen.

---

## Zurück zu README

Mehr zu Modellen und Prompt-Stil siehe [`README.md`](./README.md).
