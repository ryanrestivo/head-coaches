# Coach-to-JSON Data Extraction Skill

## Purpose
Extract comprehensive head coach data from NCAA Division I basketball coaching change records (2016–2026) into structured JSON format. Each coach entry captures career history, education, records, and sources from verified public information.

---

## Source Material

1. **Primary source:** `coaching_changes_master_2016_2026.csv` — CSV with:
   - `Year`, `School`, `Conference`, `Coach Name`, `Previous School / Organization`, `Previous Position / Role`, `Search Firm`

2. **Supplementary sources (per coach):**
   - School athletics website (staff directory page)
   - School news / press releases (BullRun, etc.)
   - Wikipedia coaching-career section
   - Major sports outlet coverage (ESPN, AP syndication)
   - ProPublica Form 990 (for compensation, public universities)

---

## Uniform JSON Schema

Each coach = one object with these fields:

```json
{
  "School": "Western Michigan",
  "Conference": "MAC",
  "Coach Name": "Kahil Fennell",
  "Year": 2026,

  "Background": [
    {
      "Organization": "Portland State",
      "Role": "Assistant Coach",
      "Start": null,
      "End": null
    },
    {
      "Organization": "UT Rio Grande Valley",
      "Role": "Head Coach",
      "Start": null,
      "End": "2026"
    }
  ],

  "Education": [
    {
      "Undergraduate College": "Redlands",
      "Undergraduate Year": 2004,
      "Undergraduate Degree": "B.A. History"
    }
  ],

  "HeadCoachingRecords": [
    {
      "Organization": "UT Rio Grande Valley",
      "Role": "Head Coach",
      "Start": null,
      "End": "2026",
      "Record": "35-29",
      "WinPct": 0.5469,
      "Wins": 35,
      "Losses": 29
    }
  ],

  "PostseasonExperience": [
    {
      "Season": "2022-23",
      "Tournament": "WAC",
      "Result": "Reg. Season + Tournament Champion (as UTRGV HC; WAC COY)",
      "School": "UTRGV"
    }
  ],

  "Playing": [
    {
      "Team": "Creighton",
      "Position": "Guard",
      "Start": "2017",
      "End": "2021",
      "Points": "9.5 PPG (198 games)",
      "Rebounds": "3.5",
      "Assists": "3.5"
    }
  ],

  "Compensation": {
    "annual_salary": "$400,000 (base, 2026-27, Western Michigan)",
    "extras": "5-yr contract: $400K → $425K → $450K → $475K → $500K ($25K/yr raises); bonuses: $5K (MAC winning record), $5K (nonconference winning record), $5K (MAC COY), $2.5K (NIT bid), up to $7.5K (attendance), up to $5K (academic); 75% buyout (both ways)",
    "note": "ProPublica Form 990 data from San Diego State non-profit records"
  },

  "Sources": [
    "https://en.wikipedia.org/wiki/Kahil_Fennell",
    "https://wmubroncos.com/news/2026/10/31/new-era-of-mens-basketball-begins-monday-night-at-old-dominion.aspx"
  ],

  "ResearchDate": "2026-12-10",
  "ReviewNote": "Contract data from ProPublica Form 990 (EIN XXXX). Fennell fired from UTRGV after being hired by Western Michigan. 35-29 at UTRGV 2025-26. 3x WAC regular season + tournament champs as UTRGV HC."
}
```

---

## Field Rules

### Mandatory Fields (always present, this order)
| Field | Source | Notes |
|-------|--------|-------|
| `School` | CSV | Source of truth |
| `Conference` | CSV | Source of truth |
| `Coach Name` | CSV | Source of truth |
| `Year` | CSV | Hiring year (may be previous year) |
| `Background` | School bio / press release | Coaching experience only (no playing career). Chronological order. `{Organization, Role, Start, End}` |
| `Sources` | — | Array of URLs. Target 5, minimum whatever is findable. |
| `ResearchDate` | — | YYYY-MM-DD of source pull |

### Optional Fields (include ONLY when a cited source explicitly supports them)
| Field | Notes |
|-------|-------|
| `Education` | `{Undergraduate College/Year/Degree, Graduate College/Year/Degree}` — if bio states them |
| `HeadCoachingRecords` | One object per head-coaching stint. `{Organization, Role, Start, End, Record, WinPct}` |
| `PostseasonExperience` | `{Season, Tournament, Result, School}` — only if source names the result |
| `Playing` | `Team, Position, Start, End` (+ stats if available) — College playing career only |
| `Compensation` | Salary + bonuses/structure + contract terms (from Form 990 or public records) |
| `ReviewNote` | Summary of key context: what sources were used, any data gaps, notable events |

---

## HeadCoachingRecords Formatting

Every record MUST include:
- `Record`: string `"W-L"` exactly as printed in source
- `WinPct`: number = `W / (W + L)`, rounded to 4 decimal places, **computed from the source's own W-L**
- `Wins`: integer, extracted from Record
- `Losses`: integer, extracted from Record

```json
{
  "Organization": "Midwestern State",
  "Role": "Head Coach",
  "Start": "2009",
  "End": "2011",
  "Record": "143-32",
  "WinPct": 0.8171,
  "Wins": 143,
  "Losses": 32
}
```

---

## End Year Rule

- **Use `null`** when:
  - Stint was still current at time source was published
  - Source doesn't specify an end year
  - Coach departed mid-year (document the date in End)
  - No departure is documented

- **Use a specific year** when:
  - Source names a departure year ("2015-2016 season")
  - Press release says "named... on April 3, 2016" and the previous coach's ten ended that year
  - Wikipedia infobox lists end year

---

## Sourcing Rules (Hard)

1. **Target 5 official sources per coach**
   - "Official" = school athletics site (current or archived), athletic-department press release, or coach's official bio page

2. **Acceptable source types:**
   - School staff directory / roster page
   - School news article (BullRun, etc.)
   - Press release / announcement from school domain
   - Coach's Wikipedia page (coaching-career section)
   - Major sports outlet (ESPN, AP syndication via local papers, USA Today)
   - ProPublica Nonprofit Explorer (Form 990 for compensation)
   - Wayback Machine snapshots (archive of school's own page)

3. **Never pad with low-quality or paywalled-gated pages as fake sources**

4. **Every factual cell** (Background entry, Record, WinPct, Education, Postseason) **must be traceable to ≥1 URL in Sources**

5. **If 2 sources disagree**, prefer the official school source; note the discrepancy in the PR review comment, **not** in the JSON

---

## Fabrication Guardrails (Critical)

1. **No data without a source.** If a stint's years aren't in any fetched source, use `null` — do NOT estimate
2. **No WinPct without the underlying W-L in a source**
3. **No PostseasonExperience without the source naming the tournament/result**
4. **Wikipedia "playing career" ≠ coaching.** Never pull a coach's college-player stats into `Background`
5. **End year matching:** If the CSV lists a coach at a school in a year, but every fetched source places them at a DIFFERENT school that year → DO NOT silently "fix" the CSV. Add sources to JSON, flag as `csv-disputed` in PR comment, move on

---

## Workflow Rules

### Per-Coach Process
1. Load CSV row → School, Conference, Coach Name, Year, Previous info
2. Search Wikipedia → coaching-career section → Background, Education, Playing
3. Search school athletics site → staff directory → Background
4. Search school news / press release → Hiring announcement, Bio, Postseason results
5. Fill JSON into schema (all required fields + whatever optional fields sources support)
6. **One commit per coach**
7. Commit message: `Row <CSV-row> <Coach Name> (<School>, <Year>)`
8. Push to branch
9. Verify `git ls-remote` or `git log origin` shows the SHA

### Commit Cadence
- One commit per coach (632 coaches = ~632 commits)
- Branch: existing PR branch (`090426-grant-mccasland-coach-json`)
- **NEVER commit to main/master**, NEVER merge PRs
- Validate JSON (`python3 -m json.tool data/coaches.json`) before every commit
- Append coaches in CSV row order

### PR Review Cadence
- Every ~10 coaches: add PR comment with list of rows completed, rows flagged "thin", rows skipped (with reason)
- This is the "review guide" for human oversight

---

## Data Integrity Notes

- The CSV is the source of truth for `School`, `Conference`, `Coach Name`, `Year`
- All other data comes from fetched sources (web, Wikipedia, Form 990)
- Commit message format: `Row <N> <Coach Name> (<School>, <Year>)`
- The `ReviewNote` is where you record what sources were used for each field
- If a coach's current official bio is gone (departed the school) AND no archived version or press release can be fetched → still create the record with the sources YOU DID fetch (possibly just the CSV-derived 4 mandatory fields + Sources array) and flag the row in the PR review comment as `"thin"`

---

## Skill File Structure (this file)

```
coach-contract-extraction/SKILL.md  → This file (the rules)
coach-contract-extraction/          → Supporting files
  - resources/                      → Reference documents
  - scripts/                        → Utility scripts
  - examples/                       → Sample coach JSON files
```

---

## Related Skills

- `coach-contract-extraction` — For salary/contract data from PDFs
- `hermes-agent` — Agent usage rules
- `hermes-agent/skill-construction` — How to build these skills from methodology docs