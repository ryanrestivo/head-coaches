# Game-Contract Extraction Rubric (scanned PDF -> JSON)

Companion to `game_contract_extract.py`. Read this before reading, adding, or
correcting any game contract in `games/`.

## What the source is

- `games/<School>_<School>_<Year>.pdf` — scanned NEC Athletic Contest
  Agreements, **no text layer** (image-only). OCR is the only machine path.
- `data/game_contracts.json` — append-only JSON **list**, one entry per
  contract. Serializer: `json.dumps(doc, indent=2, ensure_ascii=False)` with
  **no trailing newline** (matches `data/coaches.json`; round-trip-detect
  before every append).
- `game_contract_extract.py` — render (PyMuPDF `fitz`) -> `tesseract` OCR
  (binary on PATH, no pytesseract wrapper) -> whitespace-normalized field
  regexes -> one dict.
- Branching: `MMDDYY-feature-slug` off main; never commit/merge to main; PRs
  only. Author on every commit: `Ryan Restivo <ryan.restivo@gmail.com>`.

## The loop (per contract)

1. `python3 game_contract_extract.py games/<Name>.pdf --out /tmp/base.json`
   — machine-read baseline.
2. Fields in `extraction.vision_check` are NOT trusted from OCR. Render the
   page (`fitz`, dpi 200-300) and verify each flagged field with vision. Crop
   regions for money/date/signature small print — whole-page vision misreads
   `$10,000` as `$19,000`.
3. Apply the verified values + record provenance in `extraction`:
   `machine_read` list, `vision_verified` map (`ocr` misread next to
   `verified` value + note), `handwritten_annotations`, `redacted`.
4. Append to `data/game_contracts.json` (dedupe on `source_file`; list;
   indent=2, ensure_ascii=False, no trailing newline).
5. `python3 -m json.tool data/game_contracts.json >/dev/null`.
6. ONE commit per game (data file only, unless the extractor changed), push,
   verify `local HEAD == origin/<branch>`.
7. STOP on any failure; report, do not continue.

## Schema (per entry)

`source_file`, `document_type`, `sport`, `parties` [doc order],
`home_school`, `visitor_school`,
`game` {`date_raw`, `date_iso`, `time`, `venue`, `court`, `officials`,
`complimentary_tickets`},
`rights_holder_home`, `terms` {`cancellation_fee_raw`, `force_majeure_raw`,
`guarantee_raw`},
`signatures` [{`party`, `role`, `name`, `title`, `date_raw`,
`head_coach_name`}],
`extraction` {`method`, `pages`, `machine_read`, `vision_verified`,
`handwritten_annotations`, `redacted`, `vision_check`, `notes`}.

Home/visitor rule: the rights clause ("All Rights Reserved by X for Home
Contest") names HOME; visitor = the other party. Cross-check the signature
blocks and the filename order (first school = home).

## Finding and verifying the guarantee (and every other money figure)

One scanned agreement carries SEVERAL dollar figures per document — the flat
game guarantee, a cancellation fee, liquidated damages, and a
non-performance/breach payment. They look alike on a tight crop. Before
comparing or correcting any stored money field, identify WHICH clause the
figure belongs to; a "verified" value taken from the wrong clause is how
misreads survive review.

- **Crop the clause, not the number.** Group Tesseract TSV words by line
  (`(block,par,line)` key), pick the line carrying the clause anchor
  (`guarantee` preferred, else a `$` figure), and crop a WIDE band (~2 lines
  above/below the anchor) at 400 dpi so vision reads the whole clause
  sentence. A tight crop on the digits alone can land on a damages or
  cancellation figure and read it as the guarantee.
- **Settle a digit conflict (5 vs 9, 3 vs 9)** with a 600-dpi tight crop of
  the clause line and ask vision to read the first digit of the amount.
- **A handwritten mark/scribble** printed or written NEXT to the figure is an
  annotation, not the amount — record it under `handwritten_annotations`,
  never in the field value.
- **Proven OCR invocation.** Ad-hoc `tesseract png -` (stdout) against a /tmp
  path can fail with a Leptonica "failed to open locally with tail …" error.
  Use the extractor's proven shape instead: render into a `TemporaryDirectory`,
  run `tesseract <img> <outbase> --dpi N` (output BASE, not `-`), read
  `<outbase>.txt` with `errors='ignore'`. Word coordinates need an explicit
  format arg: `tesseract <img> <outbase> tsv --dpi N` -> `<outbase>.tsv`.
  When you only need the normalized text, reuse
  `game_contract_extract._ocr_pages(pdf, dpi)`.
- **Editing a value that is not unique in the JSON.** When the string you are
  correcting (e.g. `"50,000"`) appears in more than one entry or field, do NOT
  context-patch it. Load the JSON, mutate the specific entry's fields, and
  re-serialize with the canonical serializer behind a round-trip assert
  (`json.dumps(...) == raw` before editing) so the diff stays minimal and
  formatting never drifts.

## Pitfalls (learned on real contracts)

- **OCR misreads money**: cancellation fee read `$19,000`, page says
  `$10,000`; force-majeure read `($10,080)`, page says `($10,000)`. Never
  commit an OCR money figure without vision.
- **Guarantee money misreads too (3 vs 9, 5 vs 9)**: Syracuse_Binghamton_2025
  was stored `guarantee_raw: "30,000"` but the Financial Considerations clause
  (4.a) reads "The VISITING TEAM will receive a flat guarantee of $90,000 for
  this game."; Syracuse_2026 stored `500,000`, Duquesne_2026 and
  Georgetown_2025 stored `50,000` — all four are `$90,000`. The extractor
  captures `terms.guarantee_raw` (anchor `guarantee of \$([\d,]+)`) and lists
  it in `vision_check`; confirm a guarantee with 300-dpi OCR **and** a 400-dpi
  cropped vision read of the clause before trusting it. A prior "verified, no
  misread" mark is not proof — re-check money against a fresh render.
- **OCR fuses date tokens**: `Thu Dec 03 2026` -> `ThuDeoo3 2026`; the strict
  weekday-date regex returns null — that is correct behavior, fill from vision.
- **Venue spelling**: OCR `Nilend` vs printed `Niland`.
- **Document typos are NOT OCR errors**: `Northeast Confrence` is printed that
  way — keep the raw string, note it in `vision_verified[...].note`.
- **Two-column signature block garbles at 200 dpi** (read across columns).
  Two-column crop at 300 dpi helps partially; vision verification of the
  printed Name/Title/Date lines is the reliable path.
- **OCR variants of the rights clause**: `Alt Rights Reserved` /
  `All Rights Reseserved` — the extractor anchors on
  `All Rights Res\w* by (.+?) for Home Contest`; keep it tolerant.
- **Handwritten marks** next to fields go in `handwritten_annotations`, never
  in the field value. **Redacted blocks** (phone numbers) go in `redacted`.
- **Head-coach names** under `Head Coach Information` matter to this repo —
  capture per party (`head_coach_name`), null when blank.

## Verify before saying done

- `python3 -m json.tool data/game_contracts.json` valid.
- Entry count == commits added; dedupe on `source_file` held.
- `local HEAD == origin/<branch>`; every commit authored by Ryan Restivo.
- PR body names which fields were machine-read vs vision-verified.