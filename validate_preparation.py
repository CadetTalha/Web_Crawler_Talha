#!/usr/bin/env python3
"""
Pre-Flight Validation Script v2
================================
Run this BEFORE the full enrichment to preview:
- How many SPVs/Shells will be skipped
- How company names will be cleaned
- Query samples
- Estimated time savings

No external search dependencies required.
"""

import pandas as pd
import re
from collections import Counter
import argparse
from pathlib import Path

# ---------------------------------------------------------------------------
# Inline copies of v2 logic (no heavy dependencies)
# ---------------------------------------------------------------------------

SUFFIXES = [
    r'\s+L\.?L\.?C\.?\s*$', r'\s+LLC\.?\s*$',
    r'\s+LTD\.?\s*$', r'\s+LIMITED\s*$',
    r'\s+INC\.?\s*$', r'\s+CORP\.?\s*$',
    r'\s+PLC\.?\s*$', r'\s+GMBH\s*$',
    r'\s+S\.?A\.?\s*$', r'\s+LLP\.?\s*$',
    r'\s+FZE\s*$', r'\s+FZ-LLC\s*$',
    r'\s+S\.?à\s*r\.?l\.?\s*$', r'\s+SAS\s*$',
    r'\s+BV\s*$', r'\s+PTE\.?\s*$', r'\s+PTY\s*$',
    r'\s+AG\s*$', r'\s+SA\s*$', r'\s+AO\s*$',
    r'\s+CO\.?\s*$', r'\s+DMCC\s*$', r'\s+DIFC\s*$',
    r'\s+FZCO\s*$', r'\s+FZC\s*$', r'\s+SPC\s*$',
    r'\s+SPV\s*$', r'\s+OEIC\s*$', r'\s+CEIC\s*$',
    r'\s+REIT\s*$', r'\s+GP\s*$', r'\s+LP\s*$',
]

def clean_name(name):
    if pd.isna(name) or not str(name).strip():
        return None
    name = str(name).strip()
    for suffix in SUFFIXES:
        name = re.sub(suffix, '', name, flags=re.IGNORECASE)
    name = re.sub(r'\s*\([^)]*(?:DIFC|Dubai|Middle East|ME|UAE|GCC|MENA)[^)]*\)', '', name, flags=re.IGNORECASE)
    name = re.sub(r'\s+', ' ', name).strip()
    name = name.strip('.,;-')
    return name if len(name) >= 2 else None

def is_spv(name):
    upper = str(name).upper()
    if re.search(r'\b(SPC|SPV|ISPV)\b', upper):
        return True, "Special Purpose Vehicle (SPC/SPV)"
    if re.search(r'\b(OEIC|CEIC|REIT)\b', upper):
        return True, "Investment Fund Vehicle (OEIC/CEIC/REIT)"
    if re.search(r'\bSUKUK\b', upper):
        return True, "Sukuk Bond Vehicle"
    if re.search(r'\b(?:SC|DAE|MSN|UASC)\s*\d+', upper):
        return True, "Numbered Shell Entity"
    if re.search(r'\(NO\.\s*\d+\)', upper):
        return True, "Numbered Ship/Vehicle Entity"
    if re.search(r'LEASING\s+.*\d', upper):
        return True, "Leasing Vehicle"
    if re.search(r'\bFUND\b.*\b(?:LP|GP)\b', upper):
        return True, "Fund Partnership Vehicle"
    if re.search(r'\bFUND\b.*\b(?:OEIC|CEIC|PLC)\b', upper):
        return True, "Fund Vehicle"
    if re.search(r'FOUNDATION\s*$', upper):
        return True, "Charitable Foundation"
    return False, None

def build_queries(name):
    cleaned = clean_name(name)
    if not cleaned:
        return []
    queries = [f"{cleaned} Dubai", f"{cleaned} Dubai official website", f"{cleaned} corporate website"]
    parts = [p for p in cleaned.split() if len(p) > 2 and p.lower() not in 
             {'and', 'the', 'for', 'of', 'in', 'on', 'at', 'to', 'by', 'with'}]
    if len(parts) > 2:
        acronym = ''.join(p[0] for p in parts)
        if 3 <= len(acronym) <= 6:
            queries.append(f"{acronym} Dubai official")
    queries.append(f"{cleaned} official")
    return queries

def analyze_file(input_path, company_column='Company Name'):
    df = pd.read_excel(input_path)
    for col in df.columns:
        df = df[df[col].astype(str) != col]
    df = df.reset_index(drop=True)
    
    categories = {'spv_shell': [], 'foundation': [], 'searchable': [], 'empty_name': []}
    query_samples = []
    
    for idx, row in df.iterrows():
        name = row[company_column]
        if pd.isna(name) or not str(name).strip():
            categories['empty_name'].append((idx, name))
            continue
        is_spv_flag, reason = is_spv(name)
        if is_spv_flag:
            if 'Foundation' in reason:
                categories['foundation'].append((idx, name, reason))
            else:
                categories['spv_shell'].append((idx, name, reason))
        else:
            categories['searchable'].append((idx, name))
            if len(query_samples) < 10:
                query_samples.append({'original': name, 'cleaned': clean_name(name), 'queries': build_queries(name)})
    
    print("=" * 70)
    print("📊 PRE-FLIGHT ANALYSIS")
    print("=" * 70)
    print(f"File: {input_path}")
    print(f"Total rows (after header cleanup): {len(df)}")
    print(f"Empty names: {len(categories['empty_name'])}")
    print(f"SPV/Shell/Fund vehicles to SKIP: {len(categories['spv_shell'])}")
    print(f"Charitable Foundations to SKIP: {len(categories['foundation'])}")
    print(f"Companies to SEARCH: {len(categories['searchable'])}")
    print()
    
    reasons = Counter([r for _, _, r in categories['spv_shell']])
    print("Skip reason breakdown:")
    for reason, count in reasons.most_common():
        print(f"  • {reason}: {count}")
    print()
    
    searchable = len(categories['searchable'])
    est_single = searchable * 2.5 / 60
    est_parallel = searchable * 2.5 / 60 / 3
    print(f"⏱️  Estimated processing time:")
    print(f"   Single-threaded: ~{est_single:.1f} minutes")
    print(f"   With 3 workers:  ~{est_parallel:.1f} minutes")
    print(f"   With 20% cache hits: ~{est_parallel * 0.8:.1f} minutes")
    print()
    
    print("=" * 70)
    print("🔍 SAMPLE QUERY GENERATION (first 10 searchable companies)")
    print("=" * 70)
    for sample in query_samples:
        print(f"\nOriginal:  {sample['original']}")
        print(f"Cleaned:   {sample['cleaned']}")
        print(f"Queries:   {sample['queries']}")
    
    print("\n" + "=" * 70)
    print("⚠️  POTENTIALLY TRICKY SEARCHABLE COMPANIES")
    print("=" * 70)
    tricky_keywords = ['Holding', 'Investment', 'Consulting', 'Services', 'Management', 'Trading']
    tricky = [name for _, name in categories['searchable'] if any(kw in name for kw in tricky_keywords)]
    for name in tricky[:15]:
        print(f"  • {name}")
    if len(tricky) > 15:
        print(f"  ... and {len(tricky)-15} more")
    
    print("\n✅ Pre-flight complete. Review the above before running enrichment.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Pre-flight validation for v2')
    parser.add_argument('input', help='Excel file to analyze')
    parser.add_argument('-c', '--company-column', default='Company Name')
    args = parser.parse_args()
    analyze_file(args.input, args.company_column)