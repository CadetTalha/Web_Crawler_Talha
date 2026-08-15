#!/usr/bin/env python3
"""
Quick Test Script
=================
Test the finder on a few sample Dubai companies before running the full batch.
"""

import sys
sys.path.insert(0, '.')
from company_website_finder import WebsiteFinder

# Sample Dubai companies for testing
TEST_COMPANIES = [
    "Emirates Airlines",
    "Emaar Properties",
    "Dubai Holding",
    "DP World",
    "Majid Al Futtaim",
    "Jumeirah Group",
    "Dubai Electricity and Water Authority",
    "Dubai Islamic Bank",
    "Aramex",
    "DAMAC Properties",
]

print("🧪 Running quick validation test...\n")
finder = WebsiteFinder(region_hint="Dubai")

for company in TEST_COMPANIES:
    result = finder.search_website(company)
    status = "✅" if result['website'] and not result['needs_review'] else "⚠️" if result['website'] else "❌"
    print(f"{status} {company}")
    print(f"   URL: {result['website'] or 'NOT FOUND'}")
    print(f"   Confidence: {result['confidence']}/100 | Review: {result['needs_review']}")
    print(f"   Status: {result['verification_status']} | Title: {result['page_title'][:50] if result['page_title'] else 'N/A'}")
    print()

print("\nIf results look good, proceed with full batch processing.")
