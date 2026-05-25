# Higgsfield Ultimate Unlimited — Setup für Eva

Du willst Higgsfield Bilder generieren **ohne Credits zu verbrauchen**. Das geht, weil dein Ultimate-Plan im **Unlimited-Modus** unbegrenzte Generierungen freischaltet. Aber nicht jeder Pfad respektiert das.

Hier sind beide Wege erklärt — mit der Empfehlung welcher zuerst.

---

## Wichtigste Erkenntnis vorab

| Pfad | Unlimited? | Wie schwer einzurichten |
|---|---|---|
| **Higgsfield CLI** (`higgsfield` command) | ✗ zieht Credits | einfach |
| **Web-UI im Browser** (higgsfield.ai/ai/image) | ✓ wenn Unlimited-Toggle AN | einfach |
| **Remote MCP** (`mcp.higgsfield.ai/mcp`) in Claude Code | ✓ vermutlich (gleicher Account wie Web-UI) | mittel — OAuth |
| **Lokaler Python MCP** | ✗ zieht Credits via Developer API | komplex |

→ **Empfehlung:** Erst Plan A (MCP), als Fallback Plan B (Playwright Web-UI).

---

## Plan A · MCP in Claude Code (empfohlen)

Wenn das funktioniert, kannst du in Claude Code direkt sagen *„generier mir ein Bild von …"* und das Tool nutzt automatisch dein Ultimate-Quota.

### Schritte

**1. Higgsfield MCP-Server in `~/.claude.json` registrieren**

Öffne `~/.claude.json` in einem Editor und füge unter `mcpServers` diesen Block ein:

```json
"higgsfield-remote": {
  "type": "http",
  "url": "https://mcp.higgsfield.ai/mcp"
}
```

Beispiel der relevanten Stelle:

```json
{
  "mcpServers": {
    "higgsfield-remote": {
      "type": "http",
      "url": "https://mcp.higgsfield.ai/mcp"
    }
  }
}
```

**2. Claude Code neu starten**

Im Terminal: `/exit` oder `Ctrl+C`, dann wieder `claude`. Bei einem `claude -c` werden alte Sessions fortgesetzt.

**3. OAuth-Flow durchlaufen**

Beim ersten Tool-Call auf den MCP wird ein Browser-Tab geöffnet — autorisiere mit deinem Higgsfield-Account. Einmalig.

**4. Tools testen**

In Claude Code: *„Generiere ein Bild von einer Köln-Aerial-Aufnahme bei Sonnenuntergang"*. Claude findet automatisch das Tool `mcp__higgsfield-remote__generate_image`.

**5. Credit-Test**

Lass dir 1 Bild generieren und check vorher/nachher auf [higgsfield.ai/account](https://higgsfield.ai/account) ob Credits abgezogen wurden:

- **Credits gleich geblieben** → läuft auf Unlimited-Quota → alles gut, weiter so
- **Credits gesunken** → MCP zieht Credits → fallback auf Plan B (Playwright)

### Wichtig zur Modell-Wahl im MCP

Sag explizit *„nutze Nano Banana"* oder *„nutze Soul Cinematic"* — diese sind im Ultimate-Plan unlimited. Modelle wie GPT Image 2 oder Seedance 2.0 sind Premium und ziehen Credits auch im Ultimate-Plan.

---

## Plan B · Web-UI mit Playwright (Fallback)

Wenn der MCP nicht funktioniert oder doch Credits zieht. Dieser Weg ist 100% getestet, aber komplexer einzurichten.

**Was er macht:**
1. Startet ein dediziertes „Automation"-Chrome mit eigenem Profil
2. Du loggst dich einmal manuell bei Higgsfield ein
3. Ein Python-Skript automatisiert: Prompt eingeben → Unlimited-Toggle aktivieren → Generieren → Bild downloaden

Details: siehe [`playwright-setup.md`](./playwright-setup.md) in diesem Ordner.

---

## Welche Modelle sind Unlimited im Ultimate-Plan?

Aus der Higgsfield Web-UI bei aktiviertem Unlimited-Toggle (keine Credit-Abzüge):

- **Nano Banana** (Standard, schnell)
- **Nano Banana Pro** (höhere Qualität)
- **Soul Cinematic** (cinematic stills)
- **Soul Location** (Architektur, Landschaft, ohne Menschen)
- **Soul V2** (general purpose)

**NICHT unlimited (ziehen Credits auch im Ultimate):**

- GPT Image 2 (7 Credits / Bild!)
- Seedance 2.0 Video (sehr teuer)
- Cinematic Studio 3.0 (Video)
- Veo 3 (Google Video, premium)

---

## Tipps von meiner Erfahrung mit dem Tool

### 1. Cross-Contamination zwischen Prompts

Nano Banana mischt **manchmal** den Kontext vorheriger Prompts in neue Generierungen. Beispiel: Du promptest „Bürgermeister vor Krankenhaus", aber bekommst ein Bild von einem Bauarbeiter (vom vorherigen Prompt).

**Lösung:** Nach jedem Prompt visuell prüfen. Bei Fehlern: einzelne Bilder nachgenerieren mit explizit anderem Wording.

### 2. Standard-Queue ist langsam (aber gratis)

Im Unlimited-Modus läuft Generierung über die „Standard-Queue", die langsamer ist (10-60 Sek pro Bild) als die Priority-Queue (5 Sek). Das ist der Trade-off für 0 Credits.

### 3. Prompt-Stil für Documentary/Realistic

Für seriöse Pitch-Bilder (kein KI-Slop) — füge diese Stilbeschreibungen hinzu:

```
Documentary cinematography, Kodak Ektar 100 film stock look, fine film grain,
natural color grading with slight teal-orange balance, anamorphic lens characteristics,
8k hyperrealistic photography, 16:9 aspect ratio, golden hour or early morning light.
```

### 4. Bei Personen-Shots

Vermeide „talking head"-Cliché. Stattdessen:
- „Mid-shot of a German [Beruf] in [Setting], mid-interview, looking slightly off-camera, soft natural side light, shallow depth of field"

---

## Nächste Schritte

1. **Lies zuerst** diese README.md komplett
2. **Versuche Plan A** (MCP) — 5 Minuten Setup
3. **Wenn MCP nicht klappt** → [`playwright-setup.md`](./playwright-setup.md) lesen für Plan B
4. **Beispiel-Skripte** zum direkten Nutzen:
   - [`example-prompts.py`](./example-prompts.py) — Template für strukturierte Prompts
   - [`higgsfield-batch.py`](./higgsfield-batch.py) — Playwright-Skript für batch-Generierung (Plan B)
   - [`chrome-cdp-attach.py`](./chrome-cdp-attach.py) — Hilfsskript für Automation-Chrome

Bei Fragen oder Problemen: Koren fragen, er hat das ganze Setup einmal durchgemacht und kennt jeden Stolperstein.
