# Wissensbasis des Lehrkraftmentors

Aus den Podcast-Transkripten wird die Datei `mentor-api/corpus.json` gebaut — die
„Datenbank", aus der der Chatbot (siehe `mentor-api/`) zur Laufzeit zitiert.
Zweischichtig (**Hybrid**):

- **Insight-Karten** (`distilled/<id>.json`) — destillierte Erkenntnisse je Folge:
  Thema, Kernaussage, wer es gesagt hat (Preisträger:in vs. Moderator), Beleg-Zitat,
  **Zeitmarke** und **Deeplink** zur Minute. Das ist die kuratierte, **editierbare**
  Quelle der Wahrheit — Korrekturen hier landen beim nächsten Build im Corpus.
- **Roh-Häppchen** — ~1.800-Zeichen-Stücke der Originaltranskripte (Beleg-Ebene),
  beim Build aus `extracted/` erzeugt.

## Pipeline

```
DOCX/SRT  ──①──>  extracted/*.txt (+ episode-map.json)  ──②──>  distilled/*.json  ──③──>  mentor-api/corpus.json
        extract_transcripts.py            (Destillation je Folge)            build-corpus.mjs
```

1. `python3 scripts/extract_transcripts.py` — splittet die Sammel-DOCX (+ SRT) in
   Einzelfolgen mit erhaltenen Zeitmarken, matcht jede Folge per „#Nummer" auf ihre
   Podigee-URL. Quelle = die DOCX auf dem Desktop (Pfade oben im Skript).
2. **Destillation** je Folge → `distilled/<id>.json` (Karten-Schema s. u.).
3. `npm run build:corpus` — baut `mentor-api/corpus.json` aus Karten + Roh-Häppchen.

`extracted/` ist **gitignored** (rohe Volltexte, regenerierbar, öffentliches Repo).

## Karten-Schema (`distilled/*.json`)

Array von Objekten: `topic`, `insight`, `speaker`, `role`
(`Moderator` | `Gast/Experte` | `Preisträger:in` | `unklar`), `quote` (wörtlich),
`tsDisplay` (Zeitmarke verbatim), `category`
(`Methode`|`Tipp`|`Tool`|`Haltung`|`Fallbeispiel`|`Fortbildung`|`Literatur`).

## Abdeckung (Stand 2026-12-17)

45 Folgen destilliert, 1.180 Karten — **alle veröffentlichten Folgen beider Podcasts** (die BONUS-Teaser im LBJDW-Feed sind keine eigenen Folgen).

- **Bester Job der Welt:** 28 (#1–#20, Minifolge, Krankenbett, Positive Psychologie, ADHS, Rudi Rhode, Beziehungsaufbau, Schule ohne Unterricht, Weihnachtsspecial 2026).
- **Ausgezeichnete Lehrkräfte:** 17 (#1–#17).

Quellen je Folge (`episode-map.json → source`): gereinigte **DOCX** (Großteil bis Juni 2026), **Podigee-VTT** (#4, #18, #19 und alle LBJDW-Folgen ab Juni 2026 sowie Ausgez. #14/#15; via `scripts/add_from_podigee_vtt.py`), **Schneide-Bot-SRT** (Krankenbett) und **lokales Whisper** (Ausgez. #5, #7, #16, #17, Minifolge; via `scripts/whisper_to_extracted.py`). VTT/SRT/Whisper-Folgen haben keine Sprechernamen — die Zuordnung wird beim Destillieren aus dem Inhalt erschlossen.

## Neue Folge nachliefern

Zuständig ist seit 17.12.2026 der Schneide-Bot beim Veröffentlichen einer Folge.

1. Volltext anlegen: Podigee-Transkript per `scripts/add_from_podigee_vtt.py` (Folge in `SPECS` eintragen) oder, wenn keins da ist, Whisper auf die veröffentlichte MP3 und `scripts/whisper_to_extracted.py`. Die Zeiten müssen zur veröffentlichten Fassung passen.
2. Karten nach `KARTENREGELN.md` schreiben → `distilled/<id>.json`.
3. `python3 scripts/check_cards.py <id>` — 0 fehlende Zitate.
4. `npm run build:corpus`, dann Karten, `episode-map.json` und `corpus.json` committen & pushen.

`extract_transcripts.py` (Sammel-DOCX) nur laufen lassen, wenn die DOCX wieder vorliegen: Es überschreibt die DOCX-Folgen und `episode-map.json`.

## Smartere Suche aktivieren (Embeddings, optional)

Ohne Key läuft die Laufzeit-Suche **lexikalisch** (keyless, funktioniert sofort).
Für semantische Vektor-Suche:

1. `OPENAI_API_KEY` in `.env` (Projekt-Root) setzen → `npm run build:corpus`
   (schreibt jetzt Vektoren in `corpus.json`).
2. Denselben `OPENAI_API_KEY` in den **Vercel**-Env-Vars des Projekts hinterlegen
   (Laufzeit-Embedding der Frage). Dann schaltet `mentor-api` automatisch auf
   Vektor-Suche um.
