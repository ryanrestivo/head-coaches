#!/usr/bin/env python3
"""validate_coach_data.py — accuracy + schema audit of data/coaches.json.

Encodes the rules in coach-data-extraction-rubric.md and playings-extraction-rubric.md
against the master CSV (source of truth for School/Conference/Coach Name/Year).

Read-only. Exits 0 when no HARD errors, 1 when hard errors are found.
Benign conference-abbreviation variants are reported separately from genuine
conference disagreements so a human can triage.

Usage:  python3 validate_coach_data.py [--json]
"""
import csv, json, re, sys, os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "coaches.json")
CSVP = os.path.join(ROOT, "coaching_changes_master_2016_2026csv.csv")

# Fallbacks if run from a worktree where the CSV lives at repo root under a slightly
# different name (the rubric calls it coaching_changes_master_2016_2026.csv).
if not os.path.exists(CSVP):
    for alt in ("coaching_changes_master_2016_2026.csv",):
        p = os.path.join(ROOT, alt)
        if os.path.exists(p):
            CSVP = p
            break

URL = re.compile(r"^https?://[^\s]+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REC = re.compile(r"^\s*(\d+)\s*-\s*(\d+)\s*$")

# Conference aliases that denote the SAME conference (benign abbreviation variants).
# Anything not in the same group is a genuine disagreement -> needs human review.
CONF_GROUPS = [
    {"AE", "AEast", "AmericaEast", "America East"},
    {"Sum", "Summit", "SummitLeague"},
    {"B10", "Big10", "Big Ten", "BigTen"},
    {"SC", "SoCon", "Southern", "SouthernConf"},
    {"P12", "Pac12", "Pac-12", "Pac12"},
    {"ASun", "A-Sun", "ASun", "AtlanticSun"},
    {"Horz", "Horizon", "HorizonLeague", "Horizon League"},
    {"MWC", "MW", "MountainWest", "Mountain West"},
    # NOTE: "SB" is deliberately NOT mapped — it is ambiguous in the CSV
    # (Southland vs. Sun Belt). Any SB mismatch goes to "needs review".
    {"SunBelt", "Sun Belt"},
    {"Southland", "SouthlandConf", "Southland Conference"},
    {"BSth", "BigSouth", "Big South"},
    {"MAAC", "MAAC"},
    {"CUSA", "C-USA", "ConferenceUSA"},
    {"B12", "Big12", "Big 12"},
    {"BE", "BigEast", "Big East", "BigE"},
    {"AAC", "American", "Amer", "AmericanAthletic"},
    {"WAC", "WAC"},
    {"A10", "Atlantic10", "Atlantic 10"},
    {"MVC", "MVC", "MissouriValley", "Missouri Valley"},
    {"ACC", "ACC"},
    {"CAA", "CAA", "ColonialAthletic", "Colonial Athletic"},
    {"NEC", "NEC", "Northeast"},
    {"MAC", "MAC", "MidAmerican"},
    {"BW", "BigWest", "Big West"},
    {"WCC", "WCC", "WestCoast"},
    {"SWAC", "SWAC"},
    {"SIAC", "SIAC"},
    {"OVC", "OVC", "OhioValley", "Ohio Valley"},
    {"Pat", "Patriot", "PatriotLeague"},
    {"Ivy", "Ivy"},
    {"MEAC", "MEAC"},
    {"ECAC", "ECAC"},
    {"Independent", "Ind"},
]
# Build alias -> canonical group index
CONF_CANON = {}
for gi, group in enumerate(CONF_GROUPS):
    for a in group:
        CONF_CANON.setdefault(a.strip().lower(), gi)

def conf_canon(c):
    return CONF_CANON.get(re.sub(r"[\s\-]", "", str(c or "")).lower())

def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()

def load():
    coaches = json.load(open(DATA))
    rows = list(csv.DictReader(open(CSVP, newline="", encoding="utf-8")))
    return coaches, rows

def audit():
    coaches, rows = load()
    hard = []          # clear rubric violations / data errors
    benign_conf = []   # same conference, different abbreviation
    real_conf = []     # genuinely different conference -> human review
    notes = []

    # --- counts ---
    if len(coaches) != len(rows):
        notes.append(f"entry count {len(coaches)} != CSV rows {len(rows)}")

    csv_idx = defaultdict(list)
    for r in rows:
        csv_idx[(norm(r["Coach Name"]), int(r["Year"]))].append(r)

    # --- per-entry checks ---
    for i, c in enumerate(coaches):
        name, school, year = c.get("Coach Name"), c.get("School"), c.get("Year")
        key = (norm(name), year)

        # ResearchDate format
        if not DATE.match(str(c.get("ResearchDate", ""))):
            hard.append((i, name, "ResearchDate not YYYY-MM-DD", c.get("ResearchDate")))

        # Sources must be URLs
        for s in c.get("Sources", []) or []:
            if not URL.match(str(s).strip()):
                hard.append((i, name, "Sources entry not a URL", str(s)[:70]))

        # CSV-truth match
        cand = csv_idx.get(key)
        if not cand:
            hard.append((i, name, "no matching CSV (name,year) row", f"{school} {year}"))
            continue
        r = cand[0]
        if norm(school) != norm(r.get("School")):
            hard.append((i, name, "School != CSV", f"json='{school}' csv='{r.get('School')}'"))
        jc, cc = norm(c.get("Conference")), norm(r.get("Conference"))
        if jc != cc:
            gj, gc = conf_canon(jc), conf_canon(cc)
            if gj is not None and gj == gc:
                benign_conf.append((i, name, jc, cc))
            else:
                real_conf.append((i, name, school, year, jc, cc))

        # HeadCoachingRecords integrity (object form)
        for h in c.get("HeadCoachingRecords", []) or []:
            if not isinstance(h, dict):
                hard.append((i, name, "HeadCoachingRecords entry is not an object", str(h)[:50]))
                continue
            rec, wp, w, l = h.get("Record"), h.get("WinPct"), h.get("Wins"), h.get("Losses")
            if rec is None:
                continue
            m = REC.match(str(rec))
            if not m:
                hard.append((i, name, "Record not W-L", rec))
                continue
            ww, ll = int(m.group(1)), int(m.group(2))
            if w is not None and int(w) != ww:
                hard.append((i, name, "Wins != Record", f"{rec} Wins={w}"))
            if l is not None and int(l) != ll:
                hard.append((i, name, "Losses != Record", f"{rec} Losses={l}"))
            if wp is not None and ww + ll > 0:
                calc = round(ww / (ww + ll), 4)
                if abs(float(wp) - calc) > 0.00005:
                    hard.append((i, name, "WinPct != W/(W+L) rounded 4dp", f"{rec} WinPct={wp} calc={calc}"))

        # Playing types
        p = c.get("Playing")
        if isinstance(p, list):
            for e in p:
                if not isinstance(e, dict):
                    hard.append((i, name, "Playing entry not an object", str(e)[:50]))
                    continue
                for fld in ("Start", "End"):
                    v = e.get(fld)
                    if v is not None and not isinstance(v, int):
                        hard.append((i, name, f"Playing {fld} not int/null", repr(v)))

    # --- duplicates ---
    jk = Counter((norm(c.get("Coach Name")), c.get("Year")) for c in coaches)
    dup_keys = [k for k, v in jk.items() if v > 1]
    for k in dup_keys:
        idxs = [i for i, c in enumerate(coaches) if (norm(c.get("Coach Name")), c.get("Year")) == k]
        hard.append((idxs[0], k[0], f"duplicate (name,year) at rows {idxs}", ""))

    # --- CSV rows with no JSON entry ---
    for r in rows:
        if (norm(r["Coach Name"]), int(r["Year"])) not in jk:
            hard.append((None, r["Coach Name"], "CSV row missing from JSON", f"{r['School']} {r['Year']}"))

    return coaches, rows, hard, benign_conf, real_conf, notes

def main():
    as_json = "--json" in sys.argv
    coaches, rows, hard, benign_conf, real_conf, notes = audit()
    if as_json:
        print(json.dumps({
            "entries": len(coaches), "csv_rows": len(rows),
            "hard_errors": len(hard), "benign_conference_variants": len(benign_conf),
            "conference_disagreements": len(real_conf), "notes": notes,
        }, indent=1))
        return
    print(f"entries={len(coaches)}  csv_rows={len(rows)}")
    for n in notes:
        print("NOTE:", n)
    print(f"\nHARD errors / rubric violations: {len(hard)}")
    for h in hard[:60]:
        print("  ", h)
    if len(hard) > 60:
        print(f"   ... and {len(hard)-60} more")
    print(f"\nBenign conference abbreviation variants (same conf): {len(benign_conf)}")
    print(f"Genuine conference disagreements (need review): {len(real_conf)}")
    for rc in real_conf:
        print("  ", rc)
    sys.exit(1 if hard else 0)

if __name__ == "__main__":
    main()
