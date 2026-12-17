# Kartenregeln für den Lehrkraftmentor

Aus dem Volltext einer Folge (`transcripts/extracted/<id>.txt`) entstehen die Karten
`transcripts/distilled/<id>.json`. Der Mentor zitiert aus diesen Karten und springt per
Link genau an die Zeitmarke. Darum gilt: **nichts erfinden, wörtlich zitieren, Zeit exakt.**

## Format

Eine JSON-Datei je Folge: ein Array von Karten, UTF-8, ohne Kommentare.

```json
{
  "topic": "Stärkenbrief mit KI",
  "insight": "Ein bis drei Sätze: was genau getan oder gedacht wird, konkret genug zum Nachmachen.",
  "speaker": "Alexander Böhle",
  "role": "Moderator",
  "quote": "wörtlicher Ausschnitt aus dem Volltext",
  "tsDisplay": "4:16",
  "category": "Methode"
}
```

| Feld | Regel |
|---|---|
| `topic` | Kurzer Titel der Idee, höchstens etwa acht Wörter |
| `insight` | 1–3 Sätze, sachlich in der dritten Person, nur was in der Folge gesagt wird; Begründung aus dem Gespräch ableiten |
| `speaker` | Voller Name: `Tobias Kammer`, `Alexander Böhle`, `Bianca Weber`, Gäste mit vollem Namen aus den Shownotes. Nicht erkennbar: `unklar` |
| `role` | `Moderator` (Tobias, Alexander, Bianca als Co-Host) · `Preisträger:in` (Deutscher Lehrkräftepreis) · `Gast/Experte` (andere Gäste) · `unklar` |
| `quote` | **Wörtlich und zusammenhängend** aus **einer** Zeile des Volltexts kopiert, 8–40 Wörter, ohne Korrekturen, Auslassungen oder Ergänzungen (auch Transkriptionsfehler bleiben stehen) |
| `tsDisplay` | Die Zeitmarke in Klammern am Anfang **dieser** Zeile, ohne Klammern, z. B. `12:34` |
| `category` | genau eine von `Methode`, `Tipp`, `Tool`, `Haltung`, `Fallbeispiel`, `Fortbildung`, `Literatur` |

## Was eine Karte wird

- Was Lehrkräften hilft: Methoden, konkrete Tipps, Werkzeuge, Haltungen, Fallbeispiele aus dem Unterricht, Fortbildungen, genannte Bücher und Studien.
- Nicht: Begrüßung, Jingles, Werbung, Organisatorisches, reine Plauderei, Wiederholungen.
- 15–30 Karten je Folge; bei Folgen mit wenig Fachinhalt (Specials, Rückblicke) auch weniger. Lieber eine Karte weniger als eine erfundene.

## Sprecher erkennen

Die Volltexte aus Podigee oder Whisper haben keine Namen, höchstens `Speaker 0/1/2`. Wer spricht, ergibt sich aus Shownotes, Anrede („Tobi, was meinst du?“), Selbstvorstellung und Inhalt. Liegt ein Sprecher-Transkript des Schneide-Bots vor, hilft es bei den Namen; seine Zeitmarken passen aber nicht zur veröffentlichten Fassung und werden nie übernommen. Im Zweifel `unklar`.

## Prüfen

`python3 scripts/check_cards.py <id> [<id> …]` sucht jedes Zitat im Volltext, setzt die Zeitmarke auf die Zeile, in der es steht, und meldet Karten, deren Zitat nicht vorkommt. Solche Karten korrigieren oder streichen.
