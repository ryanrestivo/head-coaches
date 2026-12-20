#!/usr/bin/env python3
"""
Head Coach Contracts JSON Extractor

Extracts coach contract details from FOIL response PDFs and direct contracts, and creates:
- Individual JSON files per coach
- Master coach_contracts.json

Usage:
    python3 extract_coach_contracts.py
"""

import json
import re
from datetime import datetime
from pathlib import Path

# Paths
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "coach_contracts"
COACH_DIR = OUTPUT_DIR / "coaches"
FOIL_DIR = SCRIPT_DIR / "contracts"

# Use PyMuPDF for PDF extraction
import fitz


def get_pdf_text(pdf_path):
    """Extract text from a PDF file using PyMuPDF."""
    try:
        doc = fitz.open(str(pdf_path))
        text_parts = []
        for page in doc:
            text = page.get_text()
            if text:
                text_parts.append(f"[Page {page.number}] {text}")
        doc.close()
        return "\n\n".join(text_parts)
    except Exception as e:
        print(f"Warning: PyMuPDF failed for {pdf_path}: {e}")
        return None


def parse_coach_data(text, coach_name=""):
    """Parse coach contract data from any type of contract document."""
    coach = {
        "name": coach_name,
        "title": "",
        "school": "",
        "term_start": "",
        "term_end": "",
        "annual_salary": "",
        "vehicle_allowance": "",
        "bonus_terms": []
    }
    
    # Extract school
    if "Binghamton University" in text:
        coach["school"] = "Binghamton University"
    elif "UMBC" in text:
        coach["school"] = "UMBC"
    elif "University of Maine" in text:
        coach["school"] = "University of Maine"
    
    # Extract title
    title_match = re.search(r'Head\s+(?:Men\'s|Women\'s)\s+(?:Basketball|Softball|Volleyball)', text)
    if title_match:
        coach["title"] = title_match.group(0)
    else:
        if "Head Coach" in text:
            coach["title"] = "Head Coach"
    
    # Extract term dates
    term_match = re.search(r'period\s+from\s+(.*?)\s+to\s+(.*?)\b', text)
    if term_match:
        coach["term_start"] = term_match.group(1).strip()
        coach["term_end"] = term_match.group(2).strip()
    
    # Extract annual salary - try multiple patterns
    salary_patterns = [
        r'annualized\s+salary\s+will\s+be\s*\$([\d,]+)',
        r'annualized\s+salary\s*[=:]\s*\$([\d,]+)',
        r'Annual Base Salary[\s:]*\$(\d+,?\d+)',
    ]
    
    for pattern in salary_patterns:
        salary_match = re.search(pattern, text, re.IGNORECASE)
        if salary_match:
            val = salary_match.group(1).strip()
            if not val.startswith('$'):
                val = '$' + val
            coach["annual_salary"] = val
            break
    
    # Extract vehicle allowance
    vehicle_match = re.search(r'Vehicle\s+Allowance[\s:=]+\$(\d+,?\d+)', text, re.IGNORECASE)
    if vehicle_match:
        coach["vehicle_allowance"] = "$" + vehicle_match.group(1)
    
    # Extract bonus/incentive terms
    bonus_matches = re.findall(r'([A-Za-z\s]+?):?\s*[\$]([\d,]+)', text)
    for term, amount in bonus_matches:
        term = term.strip()
        if len(term) < 3 or len(term) > 80:
            continue
        if "$" not in term:
            coach["bonus_terms"].append(f"{term}: ${amount}")
    
    return coach


def extract_coaches_from_foil(foil_file, text):
    """Extract coaches from a FOIL response PDF file."""
    coaches = []
    
    # Find all sections with "I am pleased to offer"
    for match in re.finditer(r'I am pleased to offer', text, re.IGNORECASE):
        start = match.start()
        # Get the full contract section up to the next offer or end
        end = len(text)
        next_match = text.find("I am pleased to offer", start + len("I am pleased to offer"))
        if next_match >= 0:
            end = next_match
        
        contract_text = text[start:end]
        
        # Look for the coach name BEFORE the "pleased to offer" text
        header_end = match.start()
        if header_end > 200:
            header = text[max(0, header_end-200):header_end]
        else:
            header = text[:header_end]
        
        # Look for coach name - format is "Name\nDepartment" or "Dear Name:"
        name_match = re.search(r'([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:Head\s+Men\'s|Head\s+Women\'s|Men\'s|Women\'s)', text[:header_end+200])
        if not name_match:
            name_match = re.search(r'Dear\s+([A-Z][a-z]+\s+[A-Z][a-z]+)', text)
        
        if name_match:
            coach_name = name_match.group(1)
            print(f"    Name: {coach_name}")
            
            # Parse contract
            coach_data = parse_coach_data(contract_text, coach_name)
            
            if coach_data["annual_salary"]:
                print(f"    Salary: {coach_data['annual_salary']}")
                print(f"    School: {coach_data['school']}")
                print(f"    Term: {coach_data['term_start']} to {coach_data['term_end']}")
                print(f"    Bonus terms: {len(coach_data['bonus_terms'])} terms")
                coaches.append(coach_data)
            else:
                print(f"    Warning: No salary found")
    
    return coaches


def extract_coaches_from_contract(foil_file, text):
    """Extract coach from a direct contract PDF file."""
    coaches = []
    
    # Look for coach name patterns in the document
    
    # Pattern 1: Look for agreement section with coach name
    # Handles various formats including smart quotes and angle brackets
    name_match = re.search(r'and\s+(.+?)\s*\([^)]*Coach[^)]*\)', text)
    if name_match:
        name = name_match.group(1).strip()
        if len(name.split()) >= 2 and name not in ["THE UNIVERSITY", "THE BOARD", "THE SYSTEM"]:
            print(f"  Found coach (Pattern 1): {name}")
            coaches.append(parse_coach_data(text, name))
    
    # Pattern 2: Try to find name in "University and (name) (<Coach=)" pattern
    name_match = re.search(r'[Uu]niversity\s+and\s+([A-Z][a-z]+(?:\s+[A-Z][a-z.]*)*)\s+\([^)]*Coach[^)]*\)', text)
    if name_match:
        name = name_match.group(1).strip()
        if len(name.split()) >= 2:
            print(f"  Found coach (Pattern 2): {name}")
            coaches.append(parse_coach_data(text, name))
    
    # Pattern 3: Try to find "and James A. Ferry" or similar patterns
    name_match = re.search(r'and\s+"([^"]+)"\s*$', text, re.IGNORECASE)
    if name_match:
        name = name_match.group(1).strip()
        if len(name.split()) >= 2 and name not in ["THE UNIVERSITY", "THE BOARD", "THE SYSTEM"]:
            print(f"  Found coach (Pattern 3): {name}")
            coaches.append(parse_coach_data(text, name))
    
    return coaches


def extract_coaches_from_file(foil_file, text):
    """Extract coaches from any PDF file (FOIL response or direct contract)."""
    all_coaches = []
    
    # Try FOIL response first
    if "FOIL" in foil_file.stem.upper() or "FOIL" in text.upper():
        coaches = extract_coaches_from_foil(foil_file, text)
        all_coaches.extend(coaches)
    
    # Also try as direct contract
    coaches = extract_coaches_from_contract(foil_file, text)
    # Avoid duplicates
    existing_names = {c['name'].lower() for c in all_coaches}
    for c in coaches:
        if c['name'].lower() not in existing_names:
            all_coaches.append(c)
            existing_names.add(c['name'].lower())
    
    return all_coaches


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
    
    # Process all files
    pdf_files = sorted(FOIL_DIR.glob("*.pdf"))
    print(f"\nFound {len(pdf_files)} PDF files")
    
    for pdf_file in pdf_files:
        print(f"\n{'='*70}")
        print(f"Processing: {pdf_file.name}")
        
        text = get_pdf_text(pdf_file)
        if not text:
            print(f"  ERROR: Could not extract text")
            continue
        
        coaches = extract_coaches_from_file(pdf_file, text)
        if coaches:
            print(f"  Total: {len(coaches)} coach(s)")
            for c in coaches:
                print(f"    - {c['name']} ({c.get('school', 'N/A')}): {c['annual_salary']}")
        else:
            print(f"  WARNING: No coaches extracted")
        
        processed += len(coaches)
        all_coaches.extend(coaches)
    
    # Remove duplicates by coach name
    seen_names = set()
    unique_coaches = []
    for coach in all_coaches:
        name_lower = coach['name'].lower()
        if name_lower not in seen_names:
            seen_names.add(name_lower)
            unique_coaches.append(coach)
    
    all_coaches = unique_coaches
    print(f"\n{'='*70}")
    print(f"Summary: Extracted {len(all_coaches)} coaches from {len(pdf_files)} PDFs")
    print(f"{'='*70}")
    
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
        "source": "PDF contracts in contracts/ directory",
        "coaches": all_coaches
    }
    with open(OUTPUT_DIR / "coach_contracts.json", 'w') as f:
        json.dump(master, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"Master JSON: {OUTPUT_DIR / 'coach_contracts.json'}")
    print(f"Total coaches: {len(all_coaches)}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
