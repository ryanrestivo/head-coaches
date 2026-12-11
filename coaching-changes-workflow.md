# Coach Data Extraction — Procedural Memory

## Purpose
Document the workflow for converting NCAA head coaching change records (CSV) into structured JSON — including the extraction rubric, sourcing rules, fabrication guardrails, and commit cadence.

## Data Flow

```
CSV row (School, Conference, Coach Name, Year)
   → Wikipedia (coaching career → Background, Education, Playing)
   → School athletics site (staff bio, Background verification)
   → School news / press release (hiring announcement, Bio link, Postseason results)
   → ProPublica Form 990 (compensation, if applicable)
   → JSON object → commit → push → PR
```

## Schema (per coach JSON object)

```json
{
  "School": "string (from CSV)",
  "Conference": "string (from CSV)",
  "Coach Name": "string (from CSV)",
  "Year": "integer (hiring year)",

  "Background": [
    {"Organization": "string", "Role": "string", "Start": "string|null", "End": "string|null"}
  ],

  "Education": [
    {"Undergraduate College": "string|null", "Undergraduate Year": "int|null", "Undergraduate Degree": "string|null"}
  ],

  "HeadCoachingRecords": [
    {
      "Organization": "string",
      "Role": "string",
      "Start": "string|null",
      "End": "string|null",
      "Record": "string (W-L)",
      "WinPct": "float (4 decimals)",
      "Wins": "int",
      "Losses": "int"
    }
  ],

  "PostseasonExperience": [
    {"Season": "string", "Tournament": "string", "Result": "string", "School": "string"}
  ],

  "Playing": [
    {"Team": "string", "Position": "string", "Start": "string|null", "End": "string|null", "Points": "string|optional", "Rebounds": "string|optional", "Assists": "string|optional"}
  ],

  "Compensation": {
    "annual_salary": "string",
    "extras": "string",
    "contract": "string|optional",
    "note": "string"
  },

  "Sources": ["string URL"],
  "ResearchDate": "YYYY-MM-DD",
  "ReviewNote": "string"
}
```

## Rules

### Mandatory
1. School, Conference, Coach Name, Year — from CSV (source of truth)
2. Background — array of coaching jobs in order (coaching only, no playing)
3. Sources — URLs used (target 5, minimum whatever is findable)
4. ResearchDate — YYYY-MM-DD

### Optional (include ONLY if source explicitly supports them)
1. Education — Undergraduate/Graduate (college, year, degree)
2. HeadCoachingRecords — W-L, WinPct, Wins, Losses
3. PostseasonExperience — Season, Tournament, Result, School
4. Playing — Team, Position, Start, End (+ stats)
5. Compensation — salary + structure
6. ReviewNote — key context for reader

### Fabrication Guardrails
- **No data without a source** — if years aren't in any source, use null
- **No WinPct without W-L in source**
- **No Postseason without source naming tournament/result**
- **Wikipedia "playing career" ≠ coaching** — never pull player stats into Background
- **CSV vs source conflict:** don't silently "fix" — flag as "csv-disputed", move on

### Workflow
- **One commit per coach** — message: `Row <N> <Coach Name> (<School>, <Year>)`
- **Branch:** `090426-grant-mccasland-coach-json` (never main)
- **Validate JSON** (`python3 -m json.tool data/coaches.json`) before every commit
- **Push + verify** `git ls-remote` or `git log origin`
- **PR review** every ~10 coaches: completed rows, thin rows, skipped rows
- **CSV order** for appending (row 11→633)