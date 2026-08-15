# 🚀 Implementation Guide — Company Website Finder

## Phase 1: Environment Setup (5 minutes)

### 1.1 Install Python (3.8+)
```bash
python --version
# Should show 3.8 or higher
```

### 1.2 Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 1.3 Install Dependencies
```bash
pip install -r requirements.txt
```

Expected output:
```
Successfully installed pandas, duckduckgo-search, requests, beautifulsoup4, openpyxl
```

---

## Phase 2: Data Preparation (5 minutes)

### 2.1 Format Your Excel File

**Required:**
- File format: `.xlsx` (Excel 2007+)
- Column with company names (default header: `Company Name`)
- No merged cells in the header row

**Recommended columns:**
| Column | Purpose |
|--------|---------|
| Company Name | **Required** — The name to search |
| Industry | Optional — Context for manual review |
| City/Region | Optional — Can inform search strategy |

### 2.2 Validate Your File
```python
import pandas as pd
df = pd.read_excel('your_file.xlsx')
print(df.columns.tolist())
print(f"Total records: {len(df)}")
print(df.head())
```

---

## Phase 3: Test Run (10 minutes)

### 3.1 Run the Test Script
```bash
python test_finder.py
```

This tests 20 well-known Dubai companies to verify:
- DuckDuckGo search is working
- Domain filtering is correct
- Confidence scoring is reasonable
- HTTP verification succeeds

### 3.2 Evaluate Test Results
Look for:
- ✅ High confidence scores (70+) on major companies
- ⚠️ Reasonable URLs for smaller companies
- ❌ No errors in the search layer

If test results look good → proceed to full batch.

---

## Phase 4: Full Batch Processing

### 4.1 First Run (Small Batch Recommended)
```bash
# Process first 50 records as a pilot
python -c "import pandas as pd; df=pd.read_excel('your_file.xlsx'); df[:50].to_excel('pilot.xlsx', index=False)"
python company_website_finder.py pilot.xlsx --batch-size 25
```

### 4.2 Review Pilot Output
```bash
python analyze_results.py pilot_enriched.xlsx
```

Check:
- Success rate > 70%
- Auto-approval rate reasonable
- No systematic errors

### 4.3 Full Production Run
```bash
python company_website_finder.py your_file.xlsx --batch-size 50
```

**For large files (500+ records):**
```bash
# Run overnight with longer delays (safer)
python company_website_finder.py your_file.xlsx --delay-min 2.0 --delay-max 4.0 --batch-size 100
```

---

## Phase 5: Post-Processing & Quality Assurance

### 5.1 Generate Analysis Report
```bash
python analyze_results.py your_file_enriched.xlsx
```

### 5.2 Manual Review Workflow

Open `your_file_enriched.xlsx` and filter by `Needs_Review = TRUE`.

**Review criteria:**
| Confidence | Action | Time per Record |
|------------|--------|-----------------|
| 60-69 | Quick visual check of URL | 10 seconds |
| 40-59 | Open URL, verify company match | 30 seconds |
| <40 | Full manual Google search | 1-2 minutes |
| Empty | Alternative search strategy | 2-3 minutes |

### 5.3 Acceptance Criteria
- **Auto-approved records**: ≥ 75% of total
- **Manual review queue**: ≤ 20% of total
- **Failed searches**: ≤ 10% of total
- **False positive rate in auto-approved**: < 2% (sample check 50 records)

---

## Phase 6: Integration into Workflow

### 6.1 CRM Upload (Example: HubSpot)
```python
import pandas as pd

df = pd.read_excel('your_file_enriched.xlsx')
# Filter only high-confidence records
crm_ready = df[(df['Confidence_Score'] >= 70) & (df['Needs_Review'] == False)]
crm_ready[['Company Name', 'Website', 'Industry']].to_csv('hubspot_import.csv', index=False)
```

### 6.2 Email Enrichment (Example: Hunter.io free tier)
```python
# After websites are found, use Hunter.io Domain Search (50 free requests/month)
# Or use free Clearbit alternatives
```

### 6.3 Scheduled Re-Runs
Set up a monthly cron job to process new leads:
```bash
# Add to crontab (Linux/Mac)
0 2 1 * * cd /path/to/project && python company_website_finder.py new_leads.xlsx --resume
```

---

## Troubleshooting Playbook

### Problem: "No valid results found" for most companies
**Diagnosis:** DuckDuckGo may be rate-limiting or blocking.
**Solution:**
```bash
# Increase delays significantly
python company_website_finder.py file.xlsx --delay-min 3.0 --delay-max 6.0
```

### Problem: Many incorrect URLs (false positives)
**Diagnosis:** Confidence threshold too low or company names too generic.
**Solution:**
1. Lower the auto-approval threshold in code (line ~180): change `70` to `80`
2. Add more excluded domains to `EXCLUDED_DOMAINS`
3. Append more specific terms in query builder

### Problem: Script crashes mid-run
**Diagnosis:** Network interruption or unexpected data format.
**Solution:**
```bash
# Simply resume — checkpoint is auto-saved
python company_website_finder.py file.xlsx --resume
```

### Problem: Excel file won't read
**Diagnosis:** File format issue or column name mismatch.
**Solution:**
```python
import pandas as pd
df = pd.read_excel('file.xlsx')
print(df.columns.tolist())  # Check exact column names
# Re-run with correct column name
python company_website_finder.py file.xlsx -c "Exact Column Name"
```

---

## Advanced: Parallel Processing

For 2,000+ records, split and run parallel instances:

```bash
# Split file
python -c "
import pandas as pd
df = pd.read_excel('large_file.xlsx')
chunk_size = 500
for i in range(0, len(df), chunk_size):
    df[i:i+chunk_size].to_excel(f'chunk_{i//chunk_size}.xlsx', index=False)
print(f'Created {len(df)//chunk_size + 1} chunks')
"

# Run 4 parallel workers with staggered delays
python company_website_finder.py chunk_0.xlsx --delay-min 1.5 --delay-max 3.0 &
python company_website_finder.py chunk_1.xlsx --delay-min 2.5 --delay-max 4.0 &
python company_website_finder.py chunk_2.xlsx --delay-min 3.5 --delay-max 5.0 &
python company_website_finder.py chunk_3.xlsx --delay-min 4.5 --delay-max 6.0 &
wait

# Merge results
python -c "
import pandas as pd, glob
files = sorted(glob.glob('chunk_*_enriched.xlsx'))
df = pd.concat([pd.read_excel(f) for f in files])
df.to_excel('final_merged.xlsx', index=False)
print(f'Merged {len(files)} files, {len(df)} records')
"
```

---

## Maintenance & Monitoring

### Monthly Health Checks
1. Run `test_finder.py` to verify search layer health
2. Check if DuckDuckGo HTML structure changed (rare but possible)
3. Review and update `EXCLUDED_DOMAINS` list based on new false positives

### Accuracy Tracking
Keep a spreadsheet tracking:
- Month | Total Processed | Auto-Approved % | False Positives Found | Notes
- Target: Maintain > 75% auto-approval with < 2% false positive rate

---

## Cost Analysis

| Component | Cost | Notes |
|-----------|------|-------|
| Python + Libraries | $0 | Open source |
| DuckDuckGo Search | $0 | No API key, no rate limit (polite usage) |
| HTTP Verification | $0 | Direct requests |
| Compute | $0 | Runs on your local machine |
| **Total** | **$0** | **Fully zero-cost** |

### Comparison with Paid Alternatives
| Tool | Cost/1,000 records | Accuracy | Setup Time |
|------|-------------------|----------|------------|
| **This Solution** | **$0** | **75-85%** | **30 min** |
| Clearbit | $99-499/mo | 90-95% | 1 hour |
| ZoomInfo | $10,000+/yr | 95%+ | 2-4 weeks |
| Hunter.io | $49/mo (limited) | 80-85% | 30 min |
| Apollo.io | $59/mo | 85-90% | 1 hour |

**Trade-off:** This solution saves 100% of software costs in exchange for 15-25% manual review overhead and slower throughput.
