# Prompt für Eva — Copy-Paste in Claude Code

Eva, kopier den folgenden Block **komplett** in dein Claude Code und schick ihn ab. Claude erledigt alles selbst — Setup, Test, Konfig.

Du musst nur:
1. Bei Higgsfield eingeloggt sein im Browser (Ultimate-Account)
2. Während des OAuth-Flow einmal den Browser-Tab bestätigen
3. Am Ende prüfen ob deine Credits gleich geblieben sind

---

## Prompt zum Kopieren

```
Hi Claude. Ich bin Eva, Praktikantin bei Film-labor. Ich habe einen Higgsfield Ultimate Plan und möchte Bilder generieren OHNE Credits zu verbrauchen — über den Unlimited-Modus.

Koren hat ein komplettes Setup-Paket auf GitHub vorbereitet. Bitte mach folgendes Schritt für Schritt selbstständig — du musst mich nicht für jeden Schritt fragen, leg einfach los:

1. **Repo clonen** in mein Home-Verzeichnis:
   git clone https://github.com/korenpollak-hue/higgsfield-unlimited-setup.git ~/higgsfield-unlimited-setup

2. **README.md lesen** in ~/higgsfield-unlimited-setup/ — das ist der Plan. Es gibt Plan A (MCP, einfach) und Plan B (Playwright, Fallback).

3. **Plan A umsetzen — MCP-Server registrieren**:
   - Öffne ~/.claude.json
   - Füge unter `mcpServers` den Block hinzu:
     ```json
     "higgsfield-remote": {
       "type": "http",
       "url": "https://mcp.higgsfield.ai/mcp"
     }
     ```
   - Wenn `mcpServers` noch nicht existiert, leg den Key neu an
   - Pass auf dass das JSON valide bleibt (keine doppelten Kommas, etc.)

4. **Sag mir was als nächstes passiert** — ich muss Claude Code einmal neu starten damit der MCP-Server geladen wird, und beim ersten Tool-Call läuft ein OAuth-Flow im Browser. Erkläre mir das in 2-3 Sätzen.

5. **Nach Neustart**: wenn ich zurück bin, generier mir ein Test-Bild als Beweis dass es klappt. Prompt-Idee: ein Documentary-Shot von einem Café in Köln bei goldenem Morgenlicht — du darfst den Prompt selbst formulieren mit dem Stil aus example-prompts.py im geclonten Repo. WICHTIG: nutze Modell "Nano Banana Pro" oder "Soul Cinematic" — beide sind im Ultimate-Plan unlimited.

6. **Credit-Check anleiten**: sag mir was ich auf https://higgsfield.ai/account prüfen muss um zu verifizieren dass kein Credit gezogen wurde. Wenn doch Credit gezogen wurde, sag es mir klar — dann müssen wir auf Plan B umsteigen (Playwright Web-UI Automation, siehe playwright-setup.md im Repo).

Sei autonom. Frag mich nicht für jeden Schritt — leg los. Wenn du irgendwo wirklich nicht weiterkommst (z.B. ~/.claude.json hat eine Struktur die du nicht verstehst), zeig mir die relevante Stelle und schlag eine konkrete Änderung vor — frag nicht „darf ich das machen?", sondern „ich werde X tun, sag stopp wenn das falsch ist".

Falls Plan A NICHT funktioniert (MCP zieht doch Credits oder OAuth schlägt fehl), fall direkt auf Plan B zurück — lies playwright-setup.md und hilf mir den Automation-Chrome zu starten.

Los geht's.
```

---

## Was Eva selbst noch checken muss

**Vor dem Start:**
- Bist du im Browser bei Higgsfield eingeloggt? → [higgsfield.ai/account](https://higgsfield.ai/account)
- Siehst du dort „Ultimate" als aktiven Plan?
- Notier dir deinen aktuellen Credit-Stand (wichtig für den Test danach!)

**Während des OAuth-Flow:**
- Wenn ein Browser-Tab aufgeht der nach Higgsfield-Login fragt: einfach mit deinem Account autorisieren. Einmalig.

**Nach dem Test-Bild:**
- Geh auf [higgsfield.ai/account](https://higgsfield.ai/account)
- Vergleiche Credits **vorher vs. nachher**
- **Gleich geblieben** → läuft auf Unlimited, alles gut → du kannst loslegen
- **Gesunken** → Plan A zieht doch Credits → Claude erklären, dass wir Plan B brauchen

**Bei Fragen:**
- Koren schreiben: koren@film-labor.de
- Oder Slack/WhatsApp wie ihr es sonst macht
