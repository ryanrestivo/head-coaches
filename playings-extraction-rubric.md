# Playing Careers — Data Extraction Rubric

## Purpose
Extract college playing career data for each head coach from Wikipedia, sports-reference.com, and school bio pages. Add the data to the `Playing` field of each coach's JSON object.

---

## Accuracy rounds — how we detect and fix fabricated entries (the procedure)

The seed data's `Playing` field is systematically fabricated (11 of 15 samples carried
the invented template in rounds 2-3, and every round since has found it or a close
relative). This section is the rulebook for an accuracy round; the round-by-round
sections below are the case law and evidence. Work the steps in order.

**Step 1 — Join, don't guess.** Join on `(Coach Name, Year)`; the CSV is ground truth
for the join. Fetch the article the ENTRY ITSELF cites — not a bare-title guess. A bare
title can be a disambig page, a no-article redirect, or a different person; resolve
titles with the opensearch API before declaring an entry unfetchable, and check BOTH the
bare and `(basketball)` variants before dropping either.

**Step 2 — Detect the fabrication.** A `Playing` block is fabricated when ANY of these
hold (structure is the signal, not any single number):
- a `Stats:{PPTS,PGR,APGS}` sub-object — the invented template (round 19: it also sits
  on entries whose years are NOT age-impossible);
- impossible years — a span the coach's age cannot contain: far-future (2049+, 2070+),
  before birth, or after the entry's OWN Education graduation year (check `birth_date`
  AND the Education year; rounds 10, 22);
- a school that contradicts the entry's OWN Education/Background (round 22);
- the same template copy-pasted across coaches — identical stat values + the same wrong
  school under different `(name, year)` entries (round 22);
- a composite team string ("Detroit Mercy + Lamar"), a family member's career attributed
  to the subject (round 18), or a sport that is not basketball — the article states the
  subject played baseball/football, so there is NO basketball `Playing` (round 23).

**Step 3 — Fix to the article's truth. Never invent, never extrapolate.**
- `Playing`: rebuild from the infobox `player_years1/2/3` + `player_team1/2/3` — read
  EVERY stint (overseas / semi-pro count, round 16/21). Where the article states NO
  basketball playing career (blank player fields + a "did not play" editor comment, or a
  different sport), set `Playing` to `[]` + a ReviewNote — a verified-empty is a result,
  not a miss (round 13/23). Where it states years but no stats, keep the years and omit
  `Stats`. Where it states a school but no years (`player_years = ?`), keep the school
  with `Start`/`End` null (round 7). An alma mater is not a playing career (round 21).
- `Sources`: ≤5 REAL URLs actually read. Drop dead links, bare-domain annotation strings
  ("espn.com (Gates extension, ...)"), scheme-less duplicates, and articles about a
  different person (round 7/22). A dead cited title whose real title is already listed →
  drop the dead one, do not add a duplicate (round 22).
- `Education`: the infobox `education` beats a bare-string value; an unstated year/degree
  becomes `null` while the stated school stays (round 10/12).
- `Honors`: college awards/records only — no prose, no sources, no coaching honors
  mislabeled as playing (round 14/22). Post-college pro lines go in `Notes` (round 11).
- `ReviewNote`: APPEND, check first — never blind-overwrite. State what was wrong, what
  was fixed, and what could NOT be verified (round 3/4).

**Step 4 — Verify + sweep.** `python3 -m json.tool` valid; ONE commit per coach (label
"Year School Coach Name"), author `Ryan Restivo <ryan.restivo@gmail.com>`; push and
confirm `local HEAD == origin/<branch>`; STOP on any failure. Then sweep every other
`(name, year)` entry carrying the same Coach Name for the same block — the sibling sweep
(round 13/20). Name over-cap / judgment-call trims for Ryan instead of forcing a drop of
a real source (round 22).

---

## Schema

```json
"Playing": [
  {
    "Team": "Virginia",
    "Position": "Forward",
    "Start": "2006",
    "End": "2010",
    "Stats": {
      "PPTS": 14.1,
      "PGR": 4.5,
      "APGS": 2.8
    },
    "Notes": "4 seasons, 587 games"
  }
],
```

**Fields per playing entry:**
- **Team** (string) — School name as written (prefer official name)
- **Position** (string) — Position name (e.g. "Forward", "Guard", "Center", "Guard/Forward")
- **Start** (integer or null) — Start year as integer (e.g. `2006`)
- **End** (integer or null) — End year as integer (e.g. `2010`)
- **Stats** (object or null) — Career totals for that school. Required if stats exist; can be null if unavailable.
  - **PPTS** (float, rounded to 1 decimal) — Points per game
  - **PGR** (float, rounded to 1 decimal) — Points per game
  - **APGS** (float, rounded to 1 decimal) — Assists per game
  - **STLS** (float, rounded to 1 decimal) — Steals per game
  - **BLS** (float, rounded to 1 decimal) — Blocks per game
  - **RPG** (float, rounded to 1 decimal) — Rebounds per game
- **Notes** (string or null) — Career highlights, awards, honors at that school.

**Optional fields per playing entry:**
- `CareerTotalGames` (integer) — If the player had stats for multiple schools, list total career games
- `CareerLeader` (string or null) — Career leader award if applicable

**Example (James Worthy, 1976-1978 at UNL):**
```json
"Playing": [
  {
    "Team": "University of North Carolina",
    "Position": "Point Guard",
    "Start": 1976,
    "End": 1978,
    "Stats": {
      "PPTS": 17.0,
      "PGR": 6.1,
      "APGS": 4.4,
      "STLS": 2.6,
      "BLS": 0.4,
      "RPG": 6.1
    },
    "Notes": "4 seasons, 133 games; 1978-79 Elite Eight"
  },
  {
    "Team": "Louisiana (McNeese)",
    "Position": "Guard",
    "Start": 1978,
    "End": 1980,
    "Stats": {
      "PPTS": 20.5,
      "PGR": 5.1,
      "APGS": 6.7,
      "STLS": 1.3,
      "BLS": 0.2,
      "RPG": 5.1
    },
    "Notes": "1980-81 A-10 tournament champion; 84-80 vs #2 Michigan in NCAA R64"
  }
]
```

**Example (Coach who only played at one school):**
```json
"Playing": [
  {
    "Team": "Alabama",
    "Position": "Point Guard",
    "Start": 1989,
    "End": 1993,
    "Stats": {
      "PPTS": 12.3,
      "PGR": 4.5,
      "APGS": 2.1
    },
    "Notes": "4 seasons, 120 games; 1993 NCAA champion"
  }
]
```

**Example (Coach with minimal info — use nulls):**
```json
"Playing": [
  {
    "Team": "Southern Miss",
    "Position": "Forward",
    "Start": null,
    "End": null,
    "Stats": null,
    "Notes": "4-year letterman at Southern Miss"
  }
]
```

---

## Source Priorities (in order)

1. **sports-reference.com** — Primary source for raw stats tables. Use `https://www.sports-reference.com/cbb/players/players/<slug>/`
2. **Wikipedia** — Use the "Playing career" section with infobox stats. Good for notes, awards, honors.
3. **School biography pages** — University athletics site bio pages. Best for "current" coaching info.
4. **Hall of Fame pages** — If the coach is in any Hall of Fame (NCAA, NCAA Division III, etc.), they often have detailed stats.

---

## Extraction Steps

### Step 1: Confirm whether the coach played at all
- Check Wikipedia coach bio → look for "Playing Career" section or infobox stats
- Check sports-reference coaching page → sometimes shows playing stats at the top
- If no playing data found in 2+ sources, skip (leave `Playing` field absent from JSON)

### Step 2: Extract raw stats from sports-reference
- Go to `https://www.sports-reference.com/cbb/players/players/<slug>/`
- Look for the "College Stats" section → "Career" table
- Extract from the table: `Pos`, `G`, `GPA`, `PPTG`, `PGR`, `APG`, `STL`, `BLK`, `RPG`
- Use **Career totals** only (not year-by-year, unless the coach had multiple schools)
- Note: Sports-reference uses "PPTG" (Points Per game), "RPG" (Rebounds Per game), "APG" (Assists Per game)

**Example page: https://www.sports-reference.com/cbb/players/earl_brian_2/index.html**

```
Career Table
Position | G | GPA | PPTG | PGR | APG | STL | BLK | RPG | ...
Center    | 120 | 89.2% | 12.1 | 6.3 | 4.2 | 1.5 | 0.8 | 6.3
```

### Step 3: Convert stats to correct schema
| Sports-Reference | Our Schema |
|-----------------|------------|
| `PPTG` | `PPTS` |
| `RPG` | `RPG` |
| `APG` | `APGS` |
| `STL` | `STLS` |
| `BLK` | `BLS` |

### Step 4: Add notes / honors from Wikipedia
- Go to Wikipedia → coaching-career section
- Extract: all-conference honors, all-American honors, tournament runs (Sweet 16, Elite Eight, Final Four, Championship), team championships, records
- Also extract: years played, number of seasons, notable teammates, injuries

**Example notes:**
```
"Notes": "4 seasons, 142 games; 2019 NCAA Division I Championship, 2017 SEC Tournament champion"
```

---

## Handling Multiple Schools
If the coach played at multiple schools:
- **List each school as a separate entry in the `Playing` array**
- In the **Notes** field, list seasons at that school:
  - `"2006-07: 23-10 (12-6, regular season champion)"`
  - `"2007-08: 25-8 (14-2, 2nd)"`
- Include **career stats total** only if the player's entire career was with one school

---

## Special Cases

### 1. Coaches who only played 1-2 seasons (DII/JSU/DIII)
- Use available stats. If only career totals are available, use those.
- If only one school, include that school's stats.

### 2. Coaches with NBA/G League/overseas stints
- Skip NBA/G League. Only include **D1/D2/DIII college playing**.
- For overseas stints (e.g., Australia, China, Europe): include in a `PostseasonExperience` note or Notes.

### 3. Coaches with "n/a" playing data
- If the coach's bio says "never played" or "never had a college playing career":
  - Omit `Playing` from the JSON object entirely (don't include an empty array)

### 4. Coaches who played at only one school
- Combine all stats from that one school into a single `Playing` entry
- Set `Start`/`End` to the total career years
- Put all career stats into that one entry's `Stats`

### 5. Coaches who played at multiple schools
- Create a `Playing` entry for each school
- The `Stats` in each entry are stats **at that school only**
- Put season-by-season stats in the `Notes` field

---

## Field Naming Conventions

| Field | Type | Values |
|-------|------|--------|
| `Team` | string | School name as listed on Wikipedia/sports-reference |
| `Position` | string | "Guard", "Forward", "Center", "Guard/Forward", "Point Guard" |
| `Start` | int or null | Start year as integer (e.g. `2006`) |
| `End` | int or null | End year as integer (e.g. `2010`) |
| `Stats` | object or null | Only include if stats exist; use `null` otherwise |
| `PPTS` | float | Points per game, rounded to 1 decimal |
| `PGR` | float | Points per game |
| `APGS` | float | Assists per game |
| `STLS` | float | Steals per game |
| `BLS` | float | Blocks per game |
| `RPG` | float | Rebounds per game |

---

## Data Sources (quick lookup cheatsheet)

### Wikipedia
- URL: `https://en.wikipedia.org/wiki/<Coach_Name>`
- Navigate to **"Playing career"** section
- Note: For coaches with Wikipedia page, get their **playing career**, not their **coaching career**

### Sports-Reference
- URL: `https://www.sports-reference.com/cbb/players/players/<slug>/`
- The player stats table has the full season-by-season record
- The "Career" row is the aggregated stats

### College bio pages
- URL: `{school-domain}/athletics/.../coaches/bio/<coach-name>/`
- Often has "Playing Career" summary with stats
- Note: Many schools only show current playing career (for current coaches)

### NCAA/Conference archives
- URL: `https://basketball-reference.com/bb/...` or conference site
- Some old-school stats are only in conference archives

---

## Validation Rules

### Always do:
- ✅ If a coach has a Wikipedia page, get their playing career stats from there
- ✅ If a coach has stats on sports-reference, use them
- ✅ Always include a "Notes" field with any awards, honors, or tournament runs

### Never do:
- ❌ Never estimate stats that aren't documented
- ❌ Never use a coach's playing career stats on their own college as a proxy for a different school
- ❌ Never include NBA/G League stats (only college playing stats)
- ❌ Never fabricate year-by-year stats if only career totals are available

---

## Review Cadence

- For each coach, if you have a Wikipedia page, get the stats from there
- If no Wikipedia page, try the college bio page
- If still no stats found, skip the coach

### Output the results as a PR comment with:
- List of coaches who now have Playing data added
- Number of coaches processed
- Number of coaches that had no playing data to find
- Any coaches that are "flagged" (need human review)

---

## Related Skill

- **coach-data-extraction** — For salary/contract data, background, education
- **coach-contract-extraction** — For Form 990 data from ProPublica
## Fabrication signature (detection — accuracy rounds 2-5)

- A `Playing` entry carrying a `Stats:{PPTS,PGR,APGS}` sub-object plus years that
  are impossible for the coach (far-future spans such as 2031-2035 or 2049-2053,
  or a school that contradicts the entry's OWN Education/Background) is a
  fabricated template, not data. Stat VALUES differ per entry — match on the
  STRUCTURE, never on exact figures.
- Where the cited article states NO playing career (no "Playing career" section
  and no `player_years`/`player_team` infobox params), set `Playing` to `[]` and
  add a ReviewNote; where it states years but no stats, keep the years and omit
  `Stats`. Never invent either.
- `Sources` entries must be real URLs actually read, capped at 5. Bare-domain
  annotation strings ("sports-reference.com (Magpayo coaching)") and duplicate
  wiki links are NOT sources — trim them.
- Fabrication is not only the `Stats:{PPTS,PGR,APGS}` shape (round 6): a
  `Playing` entry whose string fields ("9.3 PPG (241 games)") are unsupported
  by ANY cited source is equally fabricated — the test is always "does the
  cited article/infobox state this?", not "does it look like the other
  entries?"
- Check the infobox `player_years1/player_team1` BEFORE deciding an entry is
  blank or fake (round 6): it can FILL null years the entry left empty
  (school + span stated, stats not), and it can contradict a wrong school
  (entry said St. John's, infobox said UConn).
- A category-only sport mention (e.g. a "…BASEBALL players" category on a
  basketball coach's page) is NOT a basketball `Playing` career — note it in
  the ReviewNote, never fill the field from it.
- An infobox `player_years = ?` means the school IS stated but the years are
  unknown (round 7, Lundy): keep the school entries with `Start`/`End` null —
  that is neither fabrication nor a blank to fill.
- Source trims must also drop articles about a DIFFERENT person with the same
  surname (round 7, Ingelsby: an inquirer.com piece about screenwriter Brad
  Ingelsby) — a real URL is not a source for THIS coach.
- Verified facts survive a correction (round 7, Pearl: Tennessee 2007-2011 and
  the 101-game count are in the article and stayed); unverified stat VALUES
  not stated in the article (1.2/1.1/0.5) were removed, not kept "because
  they look right".
- Scheme-duplicate sources count once (round 8, Boynton): the same article
  listed as both `http://` and `https://` is ONE source — dedupe before
  trimming to the ≤5 cap.
- A tiny Wikipedia page is not proof of "no data" (round 8, Howlett): the
  bare title `Ben Howlett` is a 233-byte DISAMBIGUATION page; the real
  article is `Ben Howlett (basketball)` and it states the playing facts
  (23 PPG senior year, 1,663 career points). Always refetch with the
  `(basketball)` disambiguator before flagging an entry unfetchable.
- A hire release that states no playing career is itself the proof (round 9,
  Davis): when the cited source is the school's hire release and it never
  mentions a playing career — AND its own coaching timeline (HC at Indiana
  2000-06, UAB 2006-12) cannot contain the claimed playing span — the prior
  playing entry is removed and `Playing` set to `[]` with a ReviewNote.
  Absence of the fact in the cited source, plus a contradiction from the
  same source, is stronger evidence than silence alone.
- Blank infobox player fields plus an editor comment are a stated fact
  (round 9, Dutcher): `player_years1 =` / `player_team1 =` left blank AND a
  wikitext category comment like `<!--no indication he played basketball-->`
  means the article states there was no playing career — `Playing` becomes
  `[]`; bullets in a prior ReviewNote that the article never states
  (high-school stops, front-office work) are removed, and any degree year
  in the note that contradicts the infobox (`'82` vs a claimed 1985) is
  corrected to the infobox.
- Graduate education shape (round 9, Ivory): the Education list carries a
  second dict for grad school — `Graduate College` / `Graduate Year` /
  `Graduate Degree` set, with the undergraduate keys present and `null`
  (match `Grant McCasland`'s existing shape) — so filling a master's stated
  in the article never overwrites the undergrad row.
- The infobox `birth_date` is the impossibility check (round 10): a playing
  span the coach's age cannot contain is fabricated regardless of shape —
  Ferry's "Creighton 1974-1978" against a 1967 birth and Canales's
  "St. John's 2085-2089" against a 2026 hire at 47 both fail this test
  before any stat values are considered.
- Basketball-biography infoboxes state playing years in the `college` field,
  not `player_years` (round 10, Saddler): `college = [[UNC Greensboro…]]
  (2013–2015) <br> [[Nicholls…]] (2017–2018)` FILLS schools stored with
  null years — read `college` before declaring a block unfillable.
- An Education value that is a bare string of schools ("Clemson; Marquette")
  is not evidence (round 10, Haith): when the infobox `education` says
  otherwise (Elon), the infobox wins and unstated year/degree stay `null`.
- When the entry cites NO Wikipedia article but verification needs one
  (round 10, Ferry): keep the entry's own real-URL Sources untouched and
  name the verification article in the ReviewNote — Sources must be pages
  actually read, not every page read.
- A school that MATCHES is not a verified span (round 11, Payne): the
  entry said Louisville 1985-1989 while the article's Playing career
  section says 1986 to 1989 — re-read the years even when the school and
  the stat shape look right; plausible stats do not validate a span.
- Post-college pro lines (NBA/CBA/overseas stints) belong in `Notes`, not
  in `Honors` (round 11, Payne) — Honors stays college-only.
- Em-dash placeholder strings ("— (not specified)", "— (no stats)") are
  replaced with `null` (round 11, Groce) — they are annotation noise, not
  data.
- The same URL listed twice inside one entry's Sources (with or without a
  scheme/`www` difference) is ONE source (round 11, McCaffery and Groce
  both listed their Wikipedia article twice) — dedupe before the ≤5 trim.
- Read `player_years1` AND `player_years2` (round 12, Irvin): a single-stint
  playing entry that omits the infobox's FIRST stint (Irvin: Idaho only
  while the infobox carries Colorado State 1987-88 then Idaho 1990-91) is
  incomplete even when the listed span itself is right.
- When the entry cites NO Wikipedia article but verification needs one, the
  wiki URL that was read is ADDED to Sources (round 12, Trent Johnson) —
  Sources are pages actually read, and the verification page qualifies; the
  round-10 Ferry rule (keep the entry's own Sources) applies only when the
  entry's own Sources already carry a real article.
- A cited URL that returns a Wikimedia error on fetch is DROPPED from
  Sources (round 12, Todd Lee's `Todd_Lee_(basketball)`); the bare title
  may be the real article — check the bare page before trusting either.
- An Education year/degree the article does not state becomes `null` while
  the stated school stays (round 12, Calhoun's degree, Kevin Johnson's
  year/degree) — same honesty rule as unstated playing years.
- The SAME fabricated block can sit under several (name, year) entries for
  one person (round 13: Groce's 2017 Akron AND Spradlin's 2017 Morehead
  both carried "Creighton 2010-2014 Stats{5.8,…}"): fixing one entry does
  NOT fix its siblings — when verifying a (name, year), sweep every other
  entry carrying the same Coach Name for the same impossible block.
- A verified-empty `Playing` is a result, not a miss (round 13, McCall):
  when the article's infobox AND category comments state "did not play,"
  the existing `[]` is confirmed and the commit swaps the disambig-page
  citation URL for the real article instead of touching the field.
- An impossible FUTURE year (round 14, Miller: "St. John's 2055-2059") is
  a fabrication signal as strong as a wrong school — check the years
  against the entry's own birth/education timeline before anything else.
- A bare title that is an ambiguous `#REDIRECT` (round 14, Cronin:
  "Mick_Cronin" → Michael Cronin) is dropped from Sources like a
  disambig page — only the disambiguated article counts.
- Prose strings inside `Honors` ("Then coaching (Alabama, etc.)",
  "Sources: sports-reference…") are not honors (round 14, McMillan) —
  move them to `Notes` or drop them; Honors holds only awards/records.
- An Education year can be wrong even when the school is right (round 14,
  McMillan: 2006 vs the article's 2007 graduation) — re-read the
  graduation year, not just the school name.
- Silence about a playing career PLUS a contradiction with the entry's own
  education/coaching timeline is proof enough for `[]` (round 14, Medved:
  no player fields, no playing section, and the entry's own Education puts
  him at Minnesota in 1997 while the fabricated block had him playing
  2010-2014) — same rule as round 9's Davis fix.
- A prior "years left null — the article does not state them" note can
  itself be wrong (round 15, Keatts: the infobox player_years1 states
  Ferrum 1991-1995) — re-read the infobox before trusting any earlier
  null-years justification, in ANY round's note.
- A sentence carrying a `{{cn}}` (citation needed) tag in the article is
  NOT a verified source (round 15, Anderson's master's-degree sentence) —
  uncited claims never enter the entry, however plausible.
- The infobox and the body can disagree on the SAME span (round 16,
  Madlock: infobox player_years1 1989-1992 vs body "from 1988 to 1992") —
  use the infobox span and record both readings in Notes; never average
  them or pick silently.
- Semi-pro / overseas stints inside the infobox (round 16, Christian's
  player_years3 = Sydney City Comets 1988-89) ARE part of the playing
  career — read every player_years field, not just the first two.
- A correct span with unverified honors is still a fix (round 16, Barnett:
  Indiana 2009-2012 is right, but "Sweet 16 (2012)" / "3x Academic
  All-Big Ten" are not stated) — drop the honors, keep the span, cite the
  stated figures (49 games, 0.2/0.2/0.1).
- A `{{cn}}` tag can sit on ONE sentence of a sourced paragraph (round 17,
  Gray: "ranks 8th all-time in points scored…{{citation needed}}") — the
  tag covers that sentence only; per-school averages and honors from the
  cited sections of the same paragraph are still usable. Scope the cn,
  don't blanket-reject the paragraph.
- The bare title can be the real article while the cited `(basketball)`
  variant errors on fetch (round 17, Sanchez + Barone) — check BOTH before
  dropping either; swap Sources to whichever title actually resolves.
- The article may state an Education the entry left `[]` (round 17,
  Martin: FIU 1993 bachelor's in physical education) — fill it in; an
  empty Education is not automatically "nothing stated".
- Honor years can be mislabeled even when the honor is real (round 17,
  Gray: "2004-05 All-ACC First Team" vs the article's sophomore-year
  2003-04 First-Team) — re-read which season each honor belongs to.
- A COMPOSITE team string ("Detroit Mercy + Lamar", "Detroit Mercy; West
  Liberty") is wrong — one row per school, years per the infobox (round
  18, Fee); a coaching alma mater is not a playing stop.
- A family member's playing career is not the subject's (round 18,
  Schilling: the only player mention is his FATHER Ed Sr. at Butler, HOF
  2002) — never attribute it; the subject's own silence means `[]`.
- Round 19 (Crarey II, Aiken, Marsh, Kelsey, Beard):
  - The fabricated `Stats:{PPTS,PGR,APGS}` template also sits on entries
    whose years are NOT age-impossible (Crarey 2014-18 vs born 1983) —
    the STRUCTURE (Stats sub-object + a "4 years at X" note) is the
    detection signal, not year impossibility alone.
  - A bare wiki title can be a NO-ARTICLE page while the article exists
    under a suffix (Patrick_Crarey -> no article; the article is
    Patrick_Crarey_II) — resolve titles with the opensearch API before
    declaring an entry unfetchable; a Wikimedia error page on
    `action=raw` is not proof of absence either (the rendered
    en.m.wikipedia HTML and the API both worked when raw failed).
  - A staff/manager role listed inside a `Playing` block's Honors
    ("Student assistant under Tom Penders") is a mislabel signal: Beard's
    article states he turned down offers to play and was a student
    MANAGER — the infobox even carries
    `<!-- Did not play college basketball -->`.
  - Process: applying every edit in memory BEFORE a per-coach commit
    loop bundles all fixes into the first commit (round 19 hit this:
    488210d carried all five under one label, reverted by 9f80895 and
    redone one-commit-per-coach). Write + commit + push INSIDE the loop.
- Round 20 (Nored, Calhoun, Acker, Bradds, Beard-2016):
  - A CORRECT span with unstated career figures is still a fix (Nored:
    2008-12 Butler matches the infobox, but 5.8 PPG / 143 games /
    honors list are not in the article) — trim the figures, KEEP the
    stated ones (his 5.0 PPG junior average + sophomore co-DPOY stay).
  - The round-12/19 sibling sweep extends across (name, year) entries of
    the same person: Calhoun 2024 Utah St. still carried the 2000-02 span
    + unstated figures the 2017 Youngstown St. fix had corrected, and
    Beard 2016 Texas Tech still carried the Miami block the 2021 Texas
    fix had cleared.
  - An impossible FUTURE span (Bradds "St. John's 2071-75") vs born
    1994 is the strongest fabrication signal; when the article states the
    school but NO calendar years (no player_years in the infobox), fill
    the school and leave years null — never extrapolate.
  - Bare-domain annotation strings inside Sources ("sports-reference.com/
    cbb/players/...") get trimmed to real URLs in the same commit.
- Round 21 (Kennedy, Wade, Doty, Thomas, Mattox):
  - Read EVERY player_years field: Kennedy's infobox carries THREE
    stints (NC State 1986-87, UAB 1988-91, Valencia 1992-93) and the
    entry carried only one — the overseas stint counts (round 16b).
  - An ALMA MATTER is not a playing career (Wade: the LSU bio in Sources
    states "Alma Mater Clemson (2005)", the article states no playing
    career) — `Playing` [] while the Education row keeps the school.
  - A composite school string can ALSO be impossible on its own years
    (Thomas "Duquesne / Wright State 2005-2010" vs born 1992) — the
    infobox's Bridgewater 2010-2014 + Ulster Elks 2014-2015 matched the
    entry's own Education rows, which is the tell.
  - When the entry's stats are placeholder em-dash strings ("— (no
    stats)"), the split fix omits the stat keys entirely — never leave
    the placeholders behind.
- Round 22 (Gottfried, Oats, Gates, McCollum, Bennett):
  - The SAME fabricated Stats template can be copy-pasted across different
    coaches: McCollum 2012-2016 and Bennett 2070-2074 BOTH carried
    "St. John's ... Stats{PPTS:6.5, PGR:2.4, APGS:4.2} ... 4 years at St.
    Johns". Identical stat values + the same wrong school under different
    (name, year) entries = one fabrication template; each entry is still
    fixed individually from ITS OWN cited article.
  - The entry's OWN Education graduation year is an impossibility check
    alongside `birth_date` (round 10): McCollum's "St. John's 2012-2016"
    is impossible after his own Education's Northwest Missouri State 2003
    graduation.
  - School/Year can be CORRECT while `Playing` is fabricated: Bennett's
    infobox confirms the entry (current_team Arizona State, 2026-present;
    Saint Mary's 2001-2026) — only the Playing field was fake. Verify the
    whole entry; never assume the CSV-derived School/Year is wrong just
    because Playing is.
  - A dead cited wiki title whose REAL title is already in Sources → drop
    the dead one, do not add a duplicate (Oats: "Nate_Oats_(basketball)"
    dead; "Nate_Oats" already listed).
  - `Sources` can carry a DIFFERENT coach's page (Gates: a gophersports.com
    "Armon Gates" roster page), a wedding-inspiration blog (blackbride.com),
    and bare-domain annotation strings — trim to ≤5 real URLs (Gates went
    10 → 5). A same-surname different-person page is the round-7 Ingelsby
    class.
  - A composite row fix (Gottfried): one "Oral Roberts 1983-1987" row vs
    the infobox's two stints (Oral Roberts 1983-84, Alabama 1984-87) — one
    row per school (round 18) — plus a COACHING honor ("3x NCAA Sweet
    Sixteen") mislabeled inside a Playing block.
- Round 23 (Pastner, Dambrot, Shrewsberry, Simpkins, Monson):
  - A `Playing` block can be a DIFFERENT SPORT, not basketball: Dambrot's
    article states he played BASEBALL (third base) at Akron, and Monson's
    infobox editor comment states "Did not play college basketball; played
    football instead" (the body: football receiver at Idaho) — neither has
    a basketball `Playing` → `[]` + a ReviewNote (not a fillable stint). A
    verified-empty is a result, not a miss (round 13).
  - The entry's OWN Education school corroborates the infobox `player_team`
    against a fabricated block (Pastner's Education Arizona vs "Creighton";
    Shrewsberry's Education Hanover vs "St. John's") — cross-check the
    Education against the infobox before fixing.
  - A bare-domain annotation Source duplicating a real URL already listed
    ("unlvrebels.com (Pastner UNLV bio, 4019)" vs the real unlvrebels.com
    URL) → drop the annotation in the SAME commit as the Playing fix (the
    round-22 dedupe rule).
  - Name, don't force: Dambrot's Sources are 6 real URLs (one over the ≤5
    cap) — all real, so NOT trimmed on an unverifiable "which to drop"
    assumption; named for Ryan (the round-22 rule).
