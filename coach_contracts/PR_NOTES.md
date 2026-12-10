# HEAD COACH CONTRACTS — PR #3 Documentation

## What This PR Contains

This PR adds parsed head coach contract data for **6 coaches** to a single unified JSON file:

| # | Coach | Institution | Sport | Key Highlights |
|---|-------|-------------|-------|----------------|
| 1 | Levell Sanders | Binghamton University (SUNY) | Men's BC | $361,691 salary, 16 bonus terms |
| 2 | Chris Markwood | University of Maine | Men's BC | $200K→$275K salary, 15 bonus terms, 6-year contract |
| 3 | Jim Ferry | UMBC | Men's BC | $435K→$450K salary, 13 bonus terms, 5-year contract |
| 4 | Jim Ferry | UMBC | Women's BC | $118,960 salary, 5+ year term |
| 5 | Dwayne Killings | University at Albany | Men's BC | $415,383 salary, 11 bonuses + 50% revenue share |
| 6 | John Becker | University of Vermont | Men's BC | $50,500 salary, 10 bonuses, 8-year contract + 2024 amendment |

**Files committed:**
- `coach_contracts/master.json` — unified JSON with all 6 coaches (43 KB)
- `coach_contracts/coach_contracts.json` — legacy format (3 coaches: Sanders, Ferry men's, Markwood)
- `coach_contracts/schema_rules.txt` — schema rules reference

**PR:** https://github.com/ryanrestivo/head-coaches/pull/3

---

## How to Extract Coach Contracts from PDFs

### Prerequisites

1. **Extract text from PDFs** — you need plain-text versions of the contracts.
   - Use PyMuPDF (fitz) or `pdftotext` as the extraction method.
   - If the PDF is redacted or image-heavy, extraction may fail; handle separately.

2. **Source files** are in `contracts/` (PDFs + extracted `.txt` files).
   - `260416 UMBC MBB James Ferry 041626.pdf` + `_extracted.txt`
   - `Ferry, Jim 041521 (1).pdf` + `_extracted.txt`
   - `BECKER_ 2019-2023 Mens BBall_Head Coach_Redacted.pdf` + `_extracted.txt`
   - `BECKER_2024 Contract Amendment final_2024.07.01.pdf` + `_extracted.txt`
   - `Markwood, C. - Coaching Agreement (2025-2030).pdf` + `_extracted.txt`
   - `ORIGINAL Killings 2026-2027.pdf` + `_extracted.txt`
   - FOIL response files for Binghamton

---

## The Uniform Schema

**Every coach must follow this exact structure.** Key rules:

1. **All monetary values have BOTH `integer` AND `string` representations** — never just one.
2. **Every incentive line has a `citation` field** pointing to the exact section in the contract.
3. **All coaches have the same top-level keys.** Use `null` for fields that don't apply.

### Required Top-Level Keys (25 minimum):

```json
{
  "coach_name": "Full name (string)",
  "institution": "Full university name (string)",
  "institution_abbrev": "Abbreviation (e.g. UMB, UAlbany, UVM)",
  "state": "State (string)",
  "sport": "Sport (e.g. Men's Basketball)",
  "position": "Full job title from contract",
  "contract_start_date": "YYYY-MM-DD (string)",
  "contract_end_date": "YYYY-MM-DD (string) or null",
  "contract_duration": "Human-readable (e.g. '6 years', '22 months')",
  "contract_type": "Contract type description (string)",
  "reporting_to": "Who the coach reports to",
  "approving_officer": "Who approved (President, Board of Trustees, etc.)",
  "base_salary": {
    "integer": 435000,          // ← required
    "string": "$435,000",       // ← required (human-readable)
    "currency": "$",
    "citation": "Contract Section X.Y (required for all)"
  },
  "salary_schedule": [         // ← required, can be empty array
    {
      "period": "2021-2022",
      "amount_integer": 435000,  // ← required
      "amount_string": "$435,000", // ← required
      "source_text": "Contract section referencing this salary"
    }
  ],
  "car_allowance": null,        // or { amount_integer, amount_string, period, taxable, citation }
  "tickets": null,              // or object with game counts
  "performance_incentives": [  // ← required, can be empty array
    {
      "type": "America East Regular Season Championship",
      "amount_integer": 10000,   // ← required
      "amount_string": "$10,000", // ← required
      "recipients": ["Head Coach"],
      "conditions": "Team wins conference championship",
      "citation": "Section 3.1 - Incentive Compensation (required)"
    }
  ],
  "revenue_bonus": null,        // or { type, threshold, percentage, cap, cap_string, citation }
  "contest_guarantee_revenue": null,  // or { threshold, program_share, coach_share, allowed_use, restricted, citation }
  "academic_incentives": [],    // → { type, threshold, amount_integer, amount_string, citation }
  "benefits": null,             // → { standard_benefits, travel_reimbursement, public_appearances, summer_camps }
  "compliance": null,          // → { ncaa_violations, cooperation_obligations[], outside_activities, booster_gratuities }
  "termination": null,          // → { for_cause, by_university_without_cause, nonrenewal }
  "contract_amendments": [],    // → { date, type, detail, effective_from }
  "early_termination_penalty": null,  // → { amount_integer, amount_string, period, citation }
  "retention_bonus": null,      // → { amount_integer, amount_string, condition, date }
  "new_institution_requirements": null,  // → { home_and_home_series, alternative_payment, citation }
  "additional_terms": null,     // → { summer_campsclinics, outside_compensation, contract_source }
  "data_source": null          // → { file, extraction_date, parsed_by } (REQUIRED)
}
```

---

## How to Add a New Coach (Step-by-Step)

### Step 1: Read the contract text
Open the contract PDF or extracted text file. Identify all data points.

### Step 2: Extract data into the unified schema
Create a JSON object following the schema above.

**Example — extract these specific fields:**
- Name, institution, state, sport, position (from first paragraph/where clause)
- Start/end dates, duration (from employment clause)
- Contract type (e.g. "Term appointment", "Non-represented faculty")
- Base salary (convert to `{integer, string, currency}`)
- Salary schedule (if multi-year increases exist)
- Car allowance (if mentioned)
- Tickets/perquisites (if listed)
- Performance incentives (list EACH bonus as a separate object with citation)
- Revenue bonuses (if applicable, with threshold, percentage, cap)
- Academic incentives (APR, GPA, GSR requirements)
- Benefits, compliance, termination provisions
- Contract amendments (if multiple versions exist)
- Data source (filename and extraction date)

### Step 3: Validate against the schema
Check every coach has:
- [ ] `base_salary` is a dict with `integer` AND `string` keys
- [ ] `performance_incentives` is an array, each item has `citation`
- [ ] `coach_name`, `institution`, `state`, `sport`, `position` all populated
- [ ] `data_source` has `file`, `extraction_date`, `parsed_by`

### Step 4: Add to `coach_contracts/master.json`
```python
import json

# Load existing master
with open("/path/to/master.json") as f:
    master = json.load(f)

# Add new coach
master["coaches"]["new_coach_name"] = {
    # ... fill in all required fields per schema
}

# Save
with open("/path/to/master.json", 'w') as f:
    json.dump(master, f, indent=2)
```

### Step 5: Commit and push
```bash
git add coach_contracts/
git commit -m "Add <Coach Name> contract from <filename>"
git push origin <branch-name>
```

---

## Salary Format Rules

| WRONG | CORRECT |
|-------|---------|
| `"base_salary": 435000` | `"base_salary": {"integer": 435000, "string": "$435,000", "currency": "$"}` |
| `"base_salary": "$435,000"` | `"base_salary": {"integer": 435000, "string": "$435,000", "currency": "$"}` |
| `"base_salary": {"integer": 435000}` | `{"integer": 435000, "string": "$435,000", "currency": "$"}` |

### Salary Schedule Items

```json
"salary_schedule": [
  {
    "period": "2021-2022",
    "amount_integer": 435000,
    "amount_string": "$435,000",
    "source_text": "Contract clause 2.1: Base salary of $435,000 for 2021-2022"
  }
]
```

### Incentive Items (MUST have citation)

```json
{
  "type": "Conference Regular Season Championship",
  "amount_integer": 10000,
  "amount_string": "$10,000",
  "recipients": ["Head Coach"],
  "conditions": "Team wins the conference championship",
  "citation": "Section 3.2, paragraph 1: $10,000 for Conference Regular Season Championship"
}
```

---

## Example: Dwayne Killings (UAlbany)

Full extracted contract (all fields):

```json
{
  "coach_name": "Dwayne Killings",
  "institution": "University at Albany",
  "institution_abbrev": "UAlbany",
  "state": "New York",
  "sport": "Men's Basketball",
  "position": "Head Men's Basketball Coach",
  "contract_start_date": "2026-01-29",
  "contract_end_date": "2027-04-30",
  "contract_duration": "22 months",
  "contract_type": "Term appointment",
  "reporting_to": "Athletics Director",
  "approving_officer": "President",
  "base_salary": {"integer": 415383, "string": "$415,383", "currency": "$"},
  "salary_schedule": [],
  "car_allowance": {"amount_integer": 500, "amount_string": "$500/month ($6,000/year)", "period": "monthly", "taxable": true},
  "tickets": {"men_basketball_home": 12, "men_basketball_playoff": 6, "ncaa_games": 6, "nit_games": 6, "football_home": 4, "womens_basketball": 4, "mens_lacrosse": 4},
  "performance_incentives": [
    {"type": "Conference Regular Season Champion", "amount_integer": 5000, "amount_string": "$5,000", "recipients": ["Head Coach"], "conditions": "Sole or co-champion of the conference", "citation": "Incentive Compensation Section — Conference Regular Season Champion"},
    {"type": "America East Post Season Tournament Championship", "amount_integer": 10000, "amount_string": "$10,000", "recipients": ["Head Coach"], "conditions": "Team wins America East Tournament", "citation": "Incentive Compensation Section — America East Post Season Tournament Championship"},
    {"type": "NCAA Tournament Win (1st game)", "amount_integer": 10000, "amount_string": "$10,000", "recipients": ["Head Coach"], "conditions": "First win in NCAA Tournament", "citation": "Incentive Compensation Section — NCAA Tournament Win"},
    {"type": "NCAA Tournament Win (each subsequent)", "amount_integer": 25000, "amount_string": "$25,000", "recipients": ["Head Coach"], "conditions": "Each additional game won", "citation": "Incentive Compensation Section — NCAA Tournament Win (subsequent)"},
    {"type": "NIT Tournament Win (each game)", "amount_integer": 5000, "amount_string": "$5,000", "recipients": ["Head Coach"], "conditions": "Each NIT game won", "citation": "Incentive Compensation Section — NIT Tournament Win"},
    {"type": "Victory Over Top 25 Opponent", "amount_integer": 1000, "amount_string": "$1,000", "recipients": ["Head Coach"], "conditions": "Opponent ranked on date of contest (USA Today/AP)", "citation": "Incentive Compensation Section — Victory Over Top 25 Opponent"},
    {"type": "Conference Coach of the Year", "amount_integer": 5000, "amount_string": "$5,000", "recipients": ["Head Coach"], "conditions": "Named by AP/Naismith Trophy/NBA/SN/Jim Phelan/Hugh Durham/USBA", "citation": "Incentive Compensation Section — Conference Coach of the Year"},
    {"type": "Academic Year - Team GPA 3.0+", "amount_integer": 2500, "amount_string": "$2,500", "recipients": ["Head Coach"], "conditions": "Team average GPA ≥ 3.0", "citation": "Incentive Compensation Section — Team GPA ≥ 3.0"},
    {"type": "Academic Year - APR 985+", "amount_integer": 1000, "amount_string": "$1,000", "recipients": ["Head Coach"], "conditions": "AD APR 985+ AND men's basketball APR 985+", "citation": "Incentive Compensation Section — APR ≥ 985"},
    {"type": "Academic Year - APR 1000", "amount_integer": 1500, "amount_string": "$1,500", "recipients": ["Head Coach"], "conditions": "1,000 single-year APR score", "citation": "Incentive Compensation Section — APR 1000"},
    {"type": "Properly Documented Travel Expenses", "amount_integer": 0, "amount_string": "Reimbursed as documented", "recipients": ["Head Coach"], "conditions": "Includes spouse/children travel to NCAA Tournament + 1 multi-team event every 2 years", "citation": "Incentive Compensation Section — Travel Expenses"}
  ],
  "revenue_bonus": null,
  "contest_guarantee_revenue": {"threshold": 175000, "program_share": "50%", "coach_share": "50%", "allowed_use": ["Assistant coach supplementary compensation", "Support staff supplementary compensation", "Program operations"], "restricted": "Cannot enhance employee's own compensation", "citation": "Incentive Compensation Section — Contest Guarantee Revenue"},
  "academic_incentives": [
    {"type": "Team GPA 3.0+", "threshold": "3.0", "amount_integer": 2500, "amount_string": "$2,500", "citation": "Incentive Compensation Section — Academic Achievement"},
    {"type": "APR 985+", "threshold": "985", "amount_integer": 1000, "amount_string": "$1,000", "citation": "Incentive Compensation Section — Academic Achievement"},
    {"type": "APR 1000", "threshold": "1000", "amount_integer": 1500, "amount_string": "$1,500", "citation": "Incentive Compensation Section — Academic Achievement"}
  ],
  "benefits": null,
  "compliance": {"ncaa_violations": "Disciplinary action up to suspension without pay or termination", "cooperation_obligations": ["Affirmatively report instances of noncompliance to NCAA national office", "Preserve relevant materials/documentation", "Assist in investigating alleged violations", "Timely participation in interviews", "Full disclosure of relevant information"], "outside_activities": "Must comply with NCAA legislation and NY State ethics laws", "booster_gratuities": "No accepting/receiving from boosters/alumni associations if violates NCAA legislation"},
  "termination": {"for_cause": "Governs per SUNY Board of Trustees policies and UUP Agreement", "by_university_without_cause": "See early_termination_penalty below", "nonrenewal": "22-month term; not renewable"},
  "contract_amendments": [],
  "early_termination_penalty": {"amount_integer": 300000, "amount_string": "$300,000", "period": "Jan 29, 2026 - Apr 30, 2026", "citation": "Contract clause — Early Termination Penalty (first period)"},
  "new_institution_requirements": {"home_and_home_series": "Two games total at UAlbany home venue within 3 years", "alternative_payment": 200000, "citation": "Contract clause — New Institution Requirements"},
  "additional_terms": {"summer_campsclinics": "Opportunity to conduct per UAlbany policies", "outside_compensation": "Not specified in excerpt; UUP CBA likely applies", "contract_source": "FOIL Release 08242026 and 07242026"},
  "data_source": {"file": "ORIGINAL Killings 2026-2027.pdf", "extraction_date": "2026-12-09", "parsed_by": "manual_pdf_text_extraction"}
}
```

---

## Where Every Data Point Came From (Citations)

| Coach | Source File(s) | Pages/Sections |
|-------|----------------|----------------|
| Levell Sanders | Binghamton FOIL Releases (07242026, 08242026) + contract PDF | Section 1 (compensation), Section 3 (bonuses), Appendix |
| Chris Markwood | `Markwood, C. - Coaching Agreement (2025-2030)_extracted.txt` | Section 3.1 (salary), 3.5 (bonuses), 3.5.d (academics) |
| Jim Ferry (men) | `Ferry, Jim 041521 (1)_extracted.txt` | Section 1 (employment), Section 3 (duties), Section 4 (bonus terms) |
| Jim Ferry (women) | `Ferry, Jim 041521 (1)_extracted.txt` | Section 2 (compensation) |
| Dwayne Killings | `ORIGINAL Killings 2026-2027.pdf` | Employment clause, Incentive Compensation Section |
| John Becker | `BECKER_ 2019-2023 Mens BBall_Head Coach_Redacted_extracted.txt` | Section 1 (employment), Section 2 (term), Section 3 (compensation) |
| Becker Amendment | `BECKER_2024 Contract Amendment final_2024.07.01_extracted.txt` | Entire document (revolves salary bonus from 50%→100%) |

---

## Key Notes for Future Work

1. **Jim Ferry** — Both men's and women's contracts from the same UMBC agreement. Men's contract runs Apr 15 2026–Apr 14 2030. Women's contract runs Jun 17 2021 with TBD extension.

2. **John Becker** — Two contracts: the 2019-2027 employment agreement PLUS a 2024 amendment that changed the revenue bonus from 50% above $200K (max $82.5K) to 100% of guarantee game revenue (max $120K), effective 2023-24 season. This must be noted in `contract_amendments`.

3. **Dwayne Killings** — The contest guarantee revenue structure is unique: program generates $175K in guarantee games; 50% stays with UAlbany Athletics Department, 50% goes to coach's discretion (for staff/operations only, NOT coach bonus).

4. **John Becker** — If terminated without cause, gets liquidated damages of the full remaining balance on contract, paid monthly for up to 12 months. Also has a 30-day notice termination clause.

5. **All contracts must be read in full** — don't skip any clauses. Especially: termination clauses, bonus structures, compliance obligations, and outside activity restrictions.

6. **Never include PII** — coach names on contracts are fine; personal identifiers, addresses, phone numbers, etc. are NOT extracted.

---

## Questions the Next Agent Should Answer Before Starting

1. Are there more contracts to extract? If so, which ones?
2. What is the source PDF/text for each contract?
3. Has the contract been amended? If so, what's the amendment date/section?
4. Are there any redacted portions that can't be read?
5. Are there specific bonus caps that need special handling?

---

## Tool Setup for Future

1. Install `PyMuPDF` (fitz) if needed: `pip install PyMuPDF`
2. PDF text extraction: use `fitz.open("file.pdf").get_text()` or `pdftotext`
3. If PDF extraction fails (redacted/image-heavy), fall back to manual copy-paste from the PDF viewer