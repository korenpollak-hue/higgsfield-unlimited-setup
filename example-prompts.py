"""
Template für strukturierte Higgsfield-Prompts

So funktioniert es:
- STYLE ist die gemeinsame Stilbeschreibung (Look, Filmstock, Lichtstimmung)
- PROMPTS ist ein Dictionary slug → vollständiger Prompt
- ORDER ist die Reihenfolge in der die Prompts abgearbeitet werden

Jeder slug wird zum Dateinamen: "shot-01-aerial.png", "akteur-mayor.png", …

Schreib hier deine eigenen Prompts rein, dann starte higgsfield-batch.py.
"""

# ============================================================================
# STIL — wird an jeden Prompt angehängt
# ============================================================================

STYLE = (
    "Documentary cinematography, Kodak Ektar 100 film stock look, fine film grain, "
    "natural color grading with slight teal-orange balance, anamorphic lens characteristics, "
    "8k hyperrealistic photography, 16:9 aspect ratio, golden hour or early morning light, "
    "shallow depth of field."
)

# Alternative Stile — auskommentiert, falls du wechseln willst:

# STYLE_PORTRAIT = (
#     "Documentary mid-shot portrait, subject looking slightly off-camera mid-interview, "
#     "soft natural side light, 35mm lens, shallow depth of field, "
#     "Kodak Portra 400 film stock, fine grain, 8k hyperrealistic, 16:9."
# )

# STYLE_AERIAL = (
#     "Aerial drone shot, golden hour, soft warm light, slow camera movement, "
#     "anamorphic lens, Kodak Ektar 100, 8k cinematic, 16:9."
# )


# ============================================================================
# PROMPTS — slug → Prompt
# ============================================================================

PROMPTS = {

    # Beispiel 1: Luftaufnahme
    "shot-01-koeln-aerial-sunset": (
        "Aerial drone shot at golden hour over Köln Altstadt, "
        "Rhine river winding through frame, Cologne cathedral spires "
        "visible in soft autumn light, golden warm tones. " + STYLE
    ),

    # Beispiel 2: Interview / Porträt
    "shot-02-mayor-mid-interview": (
        "Documentary mid-shot of a German mayor in his late 50s, "
        "short grey hair, charcoal suit jacket over open-collar white shirt, "
        "standing in front of a red-brick town hall facade, "
        "looking slightly off-camera mid-interview, calm thoughtful expression. "
        "Strictly no microphone visible. " + STYLE
    ),

    # Beispiel 3: Architektur-Detail
    "shot-03-abandoned-clinic-windeck": (
        "Documentary detail shot of abandoned red-brick hospital building "
        "in autumn forest, late October golden light filtering through bare oak branches, "
        "ivy creeping up brick wall, broken windows reflecting sky. " + STYLE
    ),

    # Beispiel 4: Menschen im Kontext
    "shot-04-park-cafe-opladen": (
        "Documentary wide-shot of a quiet morning at a small outdoor café in a "
        "renovated railway-station district, two men in their 30s having coffee at a "
        "wooden table, brick warehouse architecture in soft background blur, "
        "morning side-light, autumn warm tones. " + STYLE
    ),

    # Hier weiter mit deinen eigenen Prompts …
    # "shot-05-...": ("Dein Prompt hier. " + STYLE),
    # "shot-06-...": ("Dein Prompt hier. " + STYLE),
}


# ============================================================================
# REIHENFOLGE
# ============================================================================

ORDER = list(PROMPTS.keys())


# ============================================================================
# Hinweise zum Prompt-Schreiben
# ============================================================================
#
# 1. Anfang IMMER mit „Documentary …" oder „Aerial …" — Higgsfield versteht das
#    als Mode-Signal.
#
# 2. Personen IMMER mit konkreten Eigenschaften:
#    - Alter ("in his late 50s", nicht „middle-aged")
#    - Haare ("short grey hair", „shoulder-length silver-blond")
#    - Kleidung ("forest-green wool cardigan over cream blouse")
#    - Pose ("mid-shot, looking slightly off-camera mid-interview")
#
# 3. Setting konkret:
#    - „red-brick Waldkrankenhaus in Windeck-Rosbach"
#    - „freshly opened track-park at Zanders site, Bergisch Gladbach"
#    - „autumn forest, late October"
#    NICHT „in a building" oder „outside".
#
# 4. Verbote explizit ausschreiben:
#    - „Strictly no microphone visible."
#    - „No text or logos in frame."
#    - „No modern cars in shot."
#    Higgsfield ignoriert Standard-Negativ-Prompts, deswegen direkt im Prompt.
#
# 5. Bei Cross-Contamination (Modell mischt vorherigen Prompt rein):
#    - Anderen Slug nehmen, Wording stark variieren
#    - Im Automation-Chrome neuen Tab öffnen, Unlimited wieder aktivieren
#    - Einzeln nachgenerieren statt im Batch
#
# 6. Modell-Hinweis: Wir nutzen Nano Banana Pro (Standard im Image-Tab).
#    Wenn du Soul Cinematic willst, vorher im UI das Modell wechseln.
#    Beide sind im Ultimate-Plan unlimited.
