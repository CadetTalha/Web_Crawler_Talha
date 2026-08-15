#!/usr/bin/env python3
"""
Regenerate Report Files from Enriched Excel (Corrected v2.1)
=============================================================
Properly separates:
- Real websites found vs SPV skips vs truly failed
- Unreachable URLs (dead links) from accessible review items
"""

import pandas as pd
from pathlib import Path
import sys

def regenerate(input_path):
    df = pd.read_excel(input_path)
    base = Path(input_path).parent / Path(input_path).stem
    base = str(base).replace('_enriched', '') + '_enriched'
    base = Path(base)
    
    AUTO_APPROVE_MIN_SCORE = 70
    
    # Define categories properly
    is_spv = df['Source'] == 'pre_filter'
    is_real_url = df['Website'].notna() & (~df['Website'].astype(str).str.startswith('N/A'))
    is_truly_failed = df['Website'].isna()
    is_unreachable = (df['Verification_Status'] == 'unreachable') & is_real_url
    is_review = (df['Needs_Review'] == True) & is_real_url & (~is_unreachable)
    
    total = len(df)
    real_found = is_real_url.sum()
    truly_failed = is_truly_failed.sum()
    spv_count = is_spv.sum()
    unreachable_count = is_unreachable.sum()
    review_count = is_review.sum()
    auto_approved = ((df['Confidence_Score'] >= AUTO_APPROVE_MIN_SCORE) & 
                     (df['Needs_Review'] == False) & is_real_url).sum()
    accessible = (df['Verification_Status'] == 'accessible').sum()
    
    # 1. REVIEW QUEUE: Real URLs, needs review, and accessible
    review_df = df[is_review][[
        'Company Name', 'Website', 'Confidence_Score', 
        'Page_Title', 'Verification_Status', 'Search_Error'
    ]].sort_values('Confidence_Score', ascending=False)
    
    if not review_df.empty:
        review_path = f"{base}_REVIEW_QUEUE.xlsx"
        review_df.to_excel(review_path, index=False)
        print(f"📝 Review queue: {review_path} ({len(review_df)} records)")
    else:
        print("📝 Review queue: 0 records")
    
    # 2. UNREACHABLE URLs: Have a URL but site is dead — separate from review
    unreachable_df = df[is_unreachable][[
        'Company Name', 'Website', 'Confidence_Score', 
        'Page_Title', 'Search_Error'
    ]].sort_values('Confidence_Score', ascending=False)
    
    if not unreachable_df.empty:
        unreachable_path = f"{base}_UNREACHABLE.xlsx"
        unreachable_df.to_excel(unreachable_path, index=False)
        print(f"⚠️  Unreachable URLs: {unreachable_path} ({len(unreachable_df)} records)")
    else:
        print("⚠️  Unreachable URLs: 0 records")
    
    # 3. TRULY FAILED: No URL at all
    failed_df = df[is_truly_failed][[
        'Company Name', 'Search_Error', 'Source'
    ]]
    if not failed_df.empty:
        failed_path = f"{base}_FAILED.xlsx"
        failed_df.to_excel(failed_path, index=False)
        print(f"❌ Failed searches: {failed_path} ({len(failed_df)} records)")
    else:
        print("❌ Failed searches: 0 records")
    
    # 4. SPV SKIPPED
    spv_df = df[is_spv][['Company Name', 'Website', 'Confidence_Score']]
    if not spv_df.empty:
        spv_path = f"{base}_SPV_SKIPPED.xlsx"
        spv_df.to_excel(spv_path, index=False)
        print(f"⏭️  SPV/Shell skipped: {spv_path} ({len(spv_df)} records)")
    
    # 5. TEXT REPORT (UTF-8 safe)
    report_path = f"{base}_REPORT.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 65 + "\n")
        f.write("ENRICHMENT ANALYSIS REPORT (Corrected)\n")
        f.write("=" * 65 + "\n\n")
        
        f.write(f"Total Records:           {total}\n")
        f.write(f"Real Websites Found:     {real_found} ({real_found/total*100:.1f}%)\n")
        f.write(f"Auto-Approved (>={AUTO_APPROVE_MIN_SCORE}):   {auto_approved} ({auto_approved/total*100:.1f}%)\n")
        f.write(f"Needs Manual Review:     {review_count} ({review_count/total*100:.1f}%)\n")
        f.write(f"Unreachable URLs:        {unreachable_count} ({unreachable_count/total*100:.1f}%)\n")
        f.write(f"Truly Failed:            {truly_failed} ({truly_failed/total*100:.1f}%)\n")
        f.write(f"Skipped (SPV/Shell):     {spv_count} ({spv_count/total*100:.1f}%)\n")
        f.write(f"Verified Accessible:     {accessible}\n")
        f.write("=" * 65 + "\n\n")
        
        # Confidence distribution (EXCLUDING SPV records)
        f.write("Confidence Distribution (Searchable Companies Only):\n")
        searchable_df = df[~is_spv]
        bins = [0, 30, 50, 70, 85, 100]
        labels = ['0-30 (Poor)', '31-50 (Low)', '51-70 (Medium)', '71-85 (Good)', '86-100 (Excellent)']
        searchable_df['Confidence_Bucket'] = pd.cut(
            searchable_df['Confidence_Score'].fillna(0), 
            bins=bins, labels=labels, include_lowest=True
        )
        f.write(searchable_df['Confidence_Bucket'].value_counts().sort_index().to_string())
        f.write("\n\n")
        
        # Error breakdown
        real_errors = df[is_real_url & df['Search_Error'].notna()]['Search_Error']
        if not real_errors.empty:
            f.write("Common Errors (among real searches):\n")
            f.write(real_errors.value_counts().head(10).to_string())
            f.write("\n")
        
        # Unreachable breakdown
        if unreachable_count > 0:
            f.write(f"\nUnreachable URL Breakdown:\n")
            f.write(unreachable_df['Search_Error'].value_counts().head(5).to_string())
            f.write("\n")
    
    print(f"📊 Analysis report: {report_path}")
    print("\n✅ All reports regenerated correctly.")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python regenerate_reports.py UAE_Registered_Companies_enriched.xlsx")
        sys.exit(1)
    regenerate(sys.argv[1])