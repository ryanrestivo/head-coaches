#!/usr/bin/env python3
"""Game-contract extractor: scanned Athletic Contest Agreement PDFs -> JSON.

Pipeline (deterministic, no network):
  1. Render each page with PyMuPDF at --dpi (default 200).
  2. OCR with the tesseract binary (subprocess; must be on PATH).
  3. Parse the labeled fields with regexes over whitespace-normalized text.
  4. Print one JSON-serializable dict per contract (stdout, or --out path).

The contracts in games/ are SCANS with no text layer, so OCR is the only
machine path. OCR misreads money figures and small print, so the output
carries an `extraction` block listing every field the companion skill
(head-coaches-game-contracts) requires a human/agent to verify against a
rendered page before the value is trusted. The committed JSONs record those
verifications in the same block (ocr_misreads_corrected / vision_verified)
so a reviewer can see machine-read vs verified at a glance.

Usage:
    python3 game_contract_extract.py games/LeMoyne_Binghamton_2026.pdf
    python3 game_contract_extract.py games/X.pdf --dpi 300 --out data/x.json
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover
    sys.exit("PyMuPDF (fitz) is required: python3 -m pip install pymupdf")

DPI_DEFAULT = 200

# Fields whose OCR reading is NOT trusted without a visual check against a
# rendered page (money figures and small print misread at scan quality).
VISION_CHECK_FIELDS = [
    "game.date_raw",
    "game.venue",
    "game.court",
    "game.officials",
    "terms.cancellation_fee_raw",
    "terms.force_majeure_raw",
    "terms.guarantee_raw",
    "signatures[].name",
    "signatures[].title",
    "signatures[].date_raw",
]


def _ocr_pages(pdf_path, dpi):
    """Render every page and OCR it; returns the concatenated text."""
    doc = fitz.open(pdf_path)
    chunks = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=dpi)
            img = os.path.join(tmp, "p%d.png" % i)
            pix.save(img)
            out = os.path.join(tmp, "p%d" % i)
            proc = subprocess.run(["tesseract", img, out, "--dpi", str(dpi)],
                                  capture_output=True, text=True, timeout=120)
            if proc.returncode != 0:
                sys.exit("tesseract failed on page %d: %s"
                         % (i + 1, proc.stderr.strip()[:200]))
            with open(out + ".txt", errors="ignore") as fh:
                chunks.append(fh.read())
    return "\n".join(chunks), len(doc)


def _norm(text):
    """Collapse every whitespace run (incl. newlines) to single spaces so a
    label that wrapped across lines in the scan still matches one regex."""
    return re.sub(r"\s+", " ", text)


def _first(pattern, text, flags=0):
    m = re.search(pattern, text, flags)
    if not m:
        return None
    return (m.group(1) if m.groups() else m.group(0)).strip()


def extract(pdf_path, dpi=DPI_DEFAULT):
    raw_text, pages = _ocr_pages(pdf_path, dpi)
    t = _norm(raw_text)

    document_type = _first(r"ATHLETIC CONTEST AGREEMENT", t)
    school_a = school_b = None
    m = re.search(r"between (.+?) and (.+?) SPORT:", t)
    if m:
        school_a, school_b = m.group(1).strip(), m.group(2).strip()
    sport = _first(r"SPORT: (.+?) DATE:", t)
    # OCR sometimes fuses a stray mark onto the sport ("Men's Basketball ot");
    # a trailing 1-3 letter lowercase token is never part of the printed value.
    if sport:
        sport = re.sub(r"\s+[a-z]{1,3}$", "", sport)
    date_raw = _first(r"DATE: ((?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) [A-Za-z]+ "
                      r"\d{1,2} \d{4})", t)
    date_iso = None
    if date_raw:
        try:
            date_iso = datetime.strptime(date_raw, "%a %b %d %Y").date() \
                .isoformat()
        except ValueError:
            date_iso = None
    time_raw = _first(r"TIME: (\d{1,2}:\d{2} ?(?:AM|PM)?)", t)
    location = _first(r"LOCATION: (.+?) OFFICIALS:", t)
    venue = court = None
    if location:
        parts = [p.strip() for p in location.split(" - ", 1)]
        venue = parts[0]
        court = parts[1] if len(parts) > 1 else None
    officials = _first(r"OFFICIALS: (.+?) COMPLIMENTARY", t)
    # The scan wraps this label ("COMPLIMENTARY — 60 / TICKETS;"), so the
    # value can sit between the two fragments — try both orders.
    tickets = _first(r"COMPLIMENTARY — (\d+) TICKETS", t) \
        or _first(r"TICKETS: ?(\d+)", t)
    # OCR misreads "Reserved" variously (Reserbed/Rescrved...); anchor on
    # the stable fragments instead.
    home_school = _first(r"All Rights Res\w* by (.+?) for Home Contest", t)
    cancellation_fee_raw = _first(r"cancellation fee of \$([\d,]+)", t)
    force_majeure_raw = _first(
        r"forfeit money in the amount of (.+?) unless", t)
    # The Financial Considerations clause: "The VISITING TEAM will receive
    # a flat guarantee of $90,000 for this game." Anchor on the stable
    # "guarantee of $" fragment (OCR garbles the words around it). MONEY:
    # never trust this without a cropped vision check (see the skill).
    guarantee_raw = _first(r"guarantee of \$([\d,]+)", t)

    # Signature blocks: after "Approved By:" each party's printed
    # Name/Title/Date lines sit under its signature. Segment the tail on the
    # TWO known school names (the handwritten signatures themselves are OCR
    # noise, never used as party names). The head-coach block that follows
    # each representative block is captured separately — this repo is about
    # head coaches, so the HC name matters.
    signatures = []
    tail = t.split("Approved By:", 1)
    if len(tail) == 2 and school_a and school_b:
        body = tail[1]
        pos = sorted((body.find(s), s) for s in (school_a, school_b))
        if all(i >= 0 for i, _ in pos):
            for k, (i, party) in enumerate(pos):
                end = pos[k + 1][0] if k + 1 < len(pos) else len(body)
                seg = body[i:end]
                name = _first(r"Name: ([A-Z][a-zA-Z'.-]+(?: [A-Z][a-zA-Z'.-]+)+)"
                              r" Title:", seg)
                title = _first(r"Title: (.+?) (?:Date:|Phone:|Email:)", seg)
                sig_date = _first(r"Date: ((?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) "
                                  r"[A-Za-z]+ \d{1,2} \d{4})", seg)
                hc = _first(r"Head Coach Information Name: "
                            r"([A-Z][a-zA-Z'.-]+(?: [A-Z][a-zA-Z'.-]+)*)", seg)
                signatures.append({
                    "party": party,
                    "role": "Athletic Representative",
                    "name": name,
                    "title": title,
                    "date_raw": sig_date,
                    "head_coach_name": hc,
                })

    return {
        "source_file": os.path.relpath(pdf_path),
        "document_type": document_type,
        "sport": sport,
        "parties": [school_a, school_b],
        "home_school": home_school,
        "visitor_school": None,
        "game": {
            "date_raw": date_raw,
            "date_iso": date_iso,
            "time": time_raw,
            "venue": venue,
            "court": court,
            "officials": officials,
            "complimentary_tickets": int(tickets) if tickets else None,
        },
        "rights_holder_home": home_school,
        "terms": {
            "cancellation_fee_raw": cancellation_fee_raw,
            "force_majeure_raw": force_majeure_raw,
            "guarantee_raw": guarantee_raw,
        },
        "signatures": signatures,
        "extraction": {
            "method": "tesseract OCR at %d dpi + field regexes" % dpi,
            "pages": pages,
            "vision_check": VISION_CHECK_FIELDS,
            "notes": "OCR is the only machine path on these scans; every "
                     "field in vision_check must be confirmed against a "
                     "rendered page before the value is trusted.",
        },
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", help="path to the scanned contract PDF")
    ap.add_argument("--dpi", type=int, default=DPI_DEFAULT)
    ap.add_argument("--out", help="write JSON here (default: stdout)")
    args = ap.parse_args()

    result = extract(args.pdf, args.dpi)
    # The rights clause names the HOME school; the visitor is whichever of
    # the two parties in document order is NOT the home school.
    home = result.get("home_school")
    parties = result.get("parties") or []
    visitor = None
    if home and len(parties) == 2 and all(parties):
        visitor = parties[1] if parties[0] == home else parties[0]
    result["visitor_school"] = visitor
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text)
        print("wrote %s" % args.out)
    else:
        print(text)


if __name__ == "__main__":
    main()