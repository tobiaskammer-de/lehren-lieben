#!/usr/bin/env python3
"""
Prüft die Karten einer Folge gegen ihren Volltext (Regeln: transcripts/KARTENREGELN.md).

Je Karte:
  - Pflichtfelder, erlaubte Rolle und Kategorie
  - Zitat wörtlich in einer Zeile von transcripts/extracted/<id>.txt?
  - Zeitmarke = Zeitmarke dieser Zeile? (mit --fix wird sie gesetzt)
Karten, deren Zitat nicht wörtlich vorkommt, werden gemeldet; mit --drop entfernt.

Aufruf: python3 scripts/check_cards.py <id> [<id> ...] [--fix] [--drop]
Exit-Code 1, solange noch nicht gefundene Zitate übrig sind.
"""
import difflib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLES = {"Moderator", "Gast/Experte", "Preisträger:in", "unklar"}
CATS = {"Methode", "Tipp", "Tool", "Haltung", "Fallbeispiel", "Fortbildung", "Literatur"}
FIELDS = ["topic", "insight", "speaker", "role", "quote", "tsDisplay", "category"]
LINE_RE = re.compile(r"^(?:.*?\s)?\((\d{1,3}:\d{2}(?::\d{2})?(?:[.,]\d+)?)\)\s?(.*)$")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def loose(s):
    return re.sub(r"[^\wäöüß ]+", "", norm(s).lower())


def load_lines(ep_id):
    txt = open(os.path.join(ROOT, "transcripts", "extracted", f"{ep_id}.txt"), encoding="utf-8").read()
    i = txt.find("=" * 60)
    body = txt[i + 60:] if i != -1 else txt
    lines = []
    for raw in body.splitlines():
        m = LINE_RE.match(raw.strip())
        if m:
            lines.append((m.group(1), norm(m.group(2))))
    return lines


def check(ep_id, fix, drop):
    path = os.path.join(ROOT, "transcripts", "distilled", f"{ep_id}.json")
    cards = json.load(open(path, encoding="utf-8"))
    lines = load_lines(ep_id)
    keep, missing, fixed, warns = [], 0, 0, []
    for n, c in enumerate(cards, 1):
        for f in FIELDS:
            if not str(c.get(f, "")).strip():
                warns.append(f"#{n}: Feld '{f}' leer")
        if c.get("role") not in ROLES:
            warns.append(f"#{n}: Rolle '{c.get('role')}' unbekannt")
        if c.get("category") not in CATS:
            warns.append(f"#{n}: Kategorie '{c.get('category')}' unbekannt")
        q = norm(c.get("quote", ""))
        words = len(q.split())
        if words < 6 or words > 45:
            warns.append(f"#{n}: Zitat hat {words} Wörter")
        ts = str(c.get("tsDisplay", "")).strip("() ")
        hits = [t for t, text in lines if q and q in text]
        if not hits:
            hits = [t for t, text in lines if q and loose(q) in loose(text)]
            if hits:
                warns.append(f"#{n}: Zitat nur bis auf Satzzeichen/Großschreibung gleich ({hits[0]})")
        if hits:
            if ts not in hits:
                if fix:
                    c["tsDisplay"] = hits[0]
                    fixed += 1
                else:
                    warns.append(f"#{n}: Zeitmarke {ts} passt nicht, Fundstelle {hits[0]}")
            keep.append(c)
            continue
        best = max(lines, key=lambda l: difflib.SequenceMatcher(None, loose(q), loose(l[1])).find_longest_match(0, len(loose(q)), 0, len(loose(l[1]))).size, default=None)
        where = f" (ähnlichste Zeile {best[0]})" if best else ""
        print(f"  [FEHLT] {ep_id} #{n} „{c.get('topic', '')}“: Zitat nicht wörtlich im Volltext{where}")
        missing += 1
        if not drop:
            keep.append(c)
    if fix or drop:
        json.dump(keep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for w in warns:
        print(f"  [HINWEIS] {ep_id} {w}")
    gone = len(cards) - len(keep)
    print(f"{ep_id}: {len(cards)} Karten, {missing} Zitate nicht gefunden"
          f"{f', {gone} entfernt' if gone else ''}{f', {fixed} Zeitmarken korrigiert' if fixed else ''}")
    return missing if not drop else 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fix, drop = "--fix" in sys.argv, "--drop" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(2)
    bad = sum(check(a, fix, drop) for a in args)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
