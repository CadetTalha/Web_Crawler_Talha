#!/usr/bin/env python3
"""
Result Analyzer & Review Helper
================================
Post-process the enriched Excel to categorize results and generate reports.
"""

import pandas as pd
import argparse
from pathlib import Path


def analyze_results(input_path):
    """Analyze enriched Excel and print summary statistics."""
    df = pd.read_excel(input_path)

    total = len(df)
    found = df['Website'].notna().sum()
    not_found = total - found
    auto_approved = df[(df['Confidence_Score'] >= 70) & (df['Needs_Review'] == False)].shape[0]
    needs_review = df[df['Needs_Review'] == True].shape[0]
    accessible = df[df['Verification_Status'] == 'accessible'].shape[0]
    unreachable = df[df['Verification_Status'] == 'unreachable'].shape[0]

    print("\n" + "=" * 60)
    print("📊 ENRICHMENT RESULTS ANALYSIS")
    print("=" * 60)
    print(f"Total Records:        {total}")
    print(f"Websites Found:       {found} ({found/total*100:.1f}%)")
    print(f"Not Found:            {not_found} ({not_found/total*100:.1f}%)")
    print(f"Auto-Approved (≥70):  {auto_approved} ({auto_approved/total*100:.1f}%)")
    print(f"Needs Manual Review:  {needs_review} ({needs_review/total*100:.1f}%)")
    print(f"Verified Accessible:  {accessible}")
    print(f"Unreachable:          {unreachable}")
    print("=" * 60)

    # Confidence distribution
    print("\n📈 Confidence Score Distribution:")
    bins = [0, 30, 50, 70, 85, 100]
    labels = ['0-30 (Poor)', '31-50 (Low)', '51-70 (Medium)', '71-85 (Good)', '86-100 (Excellent)']
    df['Confidence_Bucket'] = pd.cut(df['Confidence_Score'].fillna(0), bins=bins, labels=labels, include_lowest=True)
    print(df['Confidence_Bucket'].value_counts().sort_index().to_string())

    # Top errors
    if df['Search_Error'].notna().sum() > 0:
        print("\n⚠️  Common Errors:")
        errors = df[df['Search_Error'].notna()]['Search_Error'].value_counts().head(5)
        print(errors.to_string())

    # Save review queue as separate file
    review_df = df[df['Needs_Review'] == True][['Company Name', 'Website', 'Confidence_Score', 'Page_Title', 'Search_Error']]
    if not review_df.empty:
        review_path = Path(input_path).parent / f"{Path(input_path).stem}_REVIEW_QUEUE.xlsx"
        review_df.to_excel(review_path, index=False)
        print(f"\n📝 Review queue saved to: {review_path}")

    # Save failed searches
    failed_df = df[df['Website'].isna()][['Company Name', 'Search_Error']]
    if not failed_df.empty:
        failed_path = Path(input_path).parent / f"{Path(input_path).stem}_FAILED.xlsx"
        failed_df.to_excel(failed_path, index=False)
        print(f"❌ Failed searches saved to: {failed_path}")


def main():
    parser = argparse.ArgumentParser(description='Analyze Website Finder results')
    parser.add_argument('input', help='Enriched Excel file path')
    args = parser.parse_args()
    analyze_results(args.input)


if __name__ == '__main__':
    main()
