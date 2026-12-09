#!/usr/bin/env python3
"""
Head Coach Contracts JSON Extractor

Extracts coach contract details from FOIL response PDFs and creates:
- Individual JSON files per coach
- Master coach_contracts.json
- Raw text for each contract

Usage:
    python3 extract_coach_contracts_json.py
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Paths
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "coach_contracts"
COACH_DIR = OUTPUT_DIR / "coaches"
FOIL_DIR = SCRIPT_DIR / "contracts"


def get_pdf_text(pdf_path):
    """Extract text from a PDF using pdftotext."""
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(pdf_path), "-"],
            capture_output=True, text=True, timeout=30
        )
        return result.stdout
    except Exception as e:
        print(f"Error: {e}")
        return None


def parse_coach_data(section):
    """Parse coach contract data from FOIL response section."""
    coach = {
        "name": "",
        "title": "",
        "school": "",
        "term_start": "",
        "term_end": "",
        "annual_salary": "",
        "vehicle_allowance": "",
        "bonus_terms": []
    }
    
    # Extract school
    if "Binghamton University" in section:
        coach["school"] = "Binghamton University"
    elif "UMBC" in section:
        coach["school"] = "UMBC"
    elif "Bryant" in section:
        coach["school"] = "Bryant"
    
    # Extract title
    title_match = re.search(r'Head\s+(?:Men\'s|Women\'s|D\.?\.)?\s*(?:Basketball|Basketball|Softball|Volleyball|Baseball|Soccer|Football|Rugby)', section)
    if title_match:
        coach["title"] = title_match.group(0)
    else:
        # Try alternative patterns
        title_match = re.search(r'Head\s+Coach', section)
        if title_match:
            coach["title"] = title_match.group(0)
    
    # Extract term dates
    term_match = re.search(r'period\s+from\s+(.*?)\s+to\s+(.*?)\b', section)
    if term_match:
        coach["term_start"] = term_match.group(1).strip()
        coach["term_end"] = term_match.group(2).strip()
    
    # Extract annual salary
    salary_match = re.search(r'Annualized\s+Salary\s*[=:]\s*\$([\d,]+)', section, re.IGNORECASE)
    if salary_match:
        coach["annual_salary"] = "$" + salary_match.group(1)
    
    # Extract vehicle allowance
    vehicle_match = re.search(r'Vehicle\s+Allowance\s*[=:]\s*\$([\d,]+)', section, re.IGNORECASE)
    if vehicle_match:
        coach["vehicle_allowance"] = "$" + vehicle_match.group(1)
    
    # Extract bonus/incentive terms
    # Look for salary/bonus lines
    comp_lines = re.findall(r'($[\d,]+)', section)
    # Look for specific bonus terms
    bonus_patterns = [
        r'NCAA\s+Eligibility\s*[(]?\s*([\d]+)%\s*[\(]\?[\)]:?\s*$([\d]+)',
        r'Retention\s*[\d]+%:\s*$([\d]+)',
        r'four-year\s+APR\s+([\d]+)\s*:\s*$([\d]+)',
        r'Team\s+grade\s+point\s+average\s+of\s+([\d.]+)\s*:\s*$([\d]+)',
        r'20-win\s+season:\s*$([\d]+)',
        r'Conference\s+Coach\s+of\s+the\s+Year\s*:\s*$([\d]+)',
        r'Regular\s+season\s+conference\s+champs:\s*$([\d]+)',
        r'Conference\s+Tourney\s+Champs\s*[:/]\s*NCAA\s+Automatic\s+Qualification\s*:\s*$([\d]+)',
        r'Each\s+win\s+in\s+NCAA\s+tourney\s*[:]\s*$([\d]+)',
        r'NIT\s+post-season\s+appearance:\s*$([\d]+)',
        r'Each\s+NIT\s+post-season\s+win:\s*$([\d]+)',
        r'Each\s+win\s+over\s+an\s+opponent\s+with\s+a\s+top\s+25\s+ranking\s*:\s*$([\d]+)',
    ]
    
    for pattern in bonus_patterns:
        match = re.search(pattern, section, re.IGNORECASE | re.DOTALL)
        if match:
            term = match.group(0).strip()
            if term not in coach["bonus_terms"]:
                coach["bonus_terms"].append(term)
    
    return coach


def extract_coaches_from_foil(foil_file, text):
    """Extract all coaches from a FOIL response file."""
    coaches = []
    
    # Split text into sections based on coach names
    # Look for patterns like:
    #   "Dear [Name]:" or "Dear [Name]\n\nI am pleased to offer"
    sections = re.split(r'(?=Binghamton\s+University|Division\s+of\s+Athletics)', text)
    
    for section in sections:
        # Skip empty sections
        if not section.strip():
            continue
        
        # Skip FOIL response header
        if "Dear Ryan" in section and len(section.strip()) < 500:
            continue
        
        # Check for coach name
        name_match = re.search(r'(?:Dear|I am pleased to offer).*?\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)', section)
        if name_match:
            coach_name = name_match.group(1)
            
            # Check if this is a coach contract (has salary)
            if "Salary" in section or "Annualized" in section:
                coach_data = parse_coach_data(section)
                if coach_data["name"]:
                    coach_data["name"] = coach_name
                    coaches.append(coach_data)
    
    return coaches


def main():
    print("=" * 70)
    print("Head Coach Contracts JSON Extractor")
    print("=" * 70)
    
    # Create output directories
    COACH_DIR.mkdir(parents=True, exist_ok=True)
    
    if not FOIL_DIR.exists():
        print(f"Error: FOIL directory not found: {FOIL_DIR}")
        return 1
    
    all_coaches = []
    processed = 0
    
    # Process FOIL files
    foil_files = sorted(FOIL_DIR.glob("*.pdf"))
    print(f"\nFound {len(foil_files)} FOIL PDFs")
    
    for foil_file in foil_files:
        print(f"\n{'='*70}")
        print(f"Processing: {foil_file.name}")
        
        text = get_pdf_text(foil_file)
        if not text:
            print(f"  ERROR: Could not extract text")
            continue
        
        coaches = extract_coaches_from_foil(foil_file, text)
        if coaches:
            print(f"  Extracted {len(coaches)} coach(s)")
        else:
            print(f"  WARNING: No coaches extracted")
        
        processed += len(coaches)
        all_coaches.extend(coaches)
    
    print(f"\n{'='*70}")
    print("Extracted coaches summary:")
    print(f"{'='*70}")
    for coach in all_coaches:
        print(f"  {coach['name']} ({coach['school']}): {coach['annual_salary']}")
    
    # Save individual JSON files
    print(f"\n{'='*70}")
    print("Saving individual coach JSON files")
    print(f"{'='*70}")
    
    for coach in all_coaches:
        filename = f"{coach['name'].lower().replace(' ', '_').replace('-', '')}.json"
        filepath = COACH_DIR / filename
        with open(filepath, 'w') as f:
            json.dump(coach, f, indent=2, ensure_ascii=False)
        print(f"  -> {filename}")
    
    # Save master JSON
    master = {
        "generated_date": datetime.now().strftime("%Y-%m-%d"),
        "total_coaches": len(all_coaches),
        "source": "FOIL responses in contracts/ directory",
        "coaches": all_coaches
    }
    with open(OUTPUT_DIR / "coach_contracts.json", 'w') as f:
        json.dump(master, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"Master JSON: {OUTPUT_DIR / 'coach_contracts.json'}")
    print(f"Coaches extracted: {len(all_coaches)}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()