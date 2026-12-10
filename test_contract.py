#!/usr/bin/env python3
import re
import subprocess

text = subprocess.run(
    ["pdftotext", "-layout", "contracts/07242026 FOIL Response Ryan Restivo.pdf", "-"],
    capture_output=True, text=True, timeout=30
).stdout

# Find contract section
matches = list(re.finditer(r'I am pleased to offer.*?(?=\nI am pleased to offer|$)', text, re.DOTALL | re.IGNORECASE))

for match in matches:
    contract_text = match.group(0)
    print("Contract text (first 300 chars):")
    print(contract_text[:300])
    print("\n" + "="*70 + "\n")
    
    # Test regex patterns
    print("Testing regex patterns:")
    
    # Pattern 1: "Dear [Name]"
    pattern1 = r'Dear\s+([A-Z][a-z]+\s+[A-Z][a-z]+)'
    match1 = re.search(pattern1, contract_text)
    print(f"Pattern 1 (Dear [Name]): {match1}")
    
    # Pattern 2: "[Name] Men's/Women's"
    pattern2 = r'([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:Men\'s|Women\'s)'
    match2 = re.search(pattern2, contract_text)
    print(f"\nPattern 2 ([Name] Men\'s/Women\'s): {match2}")
    
    # Check if "Levell" appears in the text
    if "Levell" in contract_text:
        print("\nFound 'Levell' in text!")
        # Find context around it
        idx = contract_text.find("Levell")
        print(f"Position: {idx}")
        start = max(0, idx-100)
        end = min(len(contract_text), idx+200)
        print(f"Context: {contract_text[start:end]}")
    else:
        print("\nNo 'Levell' found in text")
        # Check for partial matches
        print("Contract text contains:")
        if 'Dear' in contract_text:
            print("  'Dear' found")
        if "men's" in contract_text.lower():
            print("  'men\'s' found")
        if "basketball" in contract_text.lower():
            print("  'basketball' found")