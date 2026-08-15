# 🚀 Migration Guide: v1 → v2

## What Changed

### 1. Architecture
| Feature | v1 | v2 |
|---------|-----|-----|
| Concurrency | Single-threaded | 3-worker ThreadPool + global rate limiter |
| Caching | None | SQLite persistent cache |
| Checkpoint | JSON every 50 rows | JSON + SQLite dual checkpoint every 25 rows |
| SPV Filtering | None | Auto-skips 266 entities (13% of your dataset) |
| Domain Validation | Naive string split | `tldextract` suffix matching |
| Auto-Approval | **BROKEN** (hardcoded True) | **FIXED** (≥70 = False) |
| 403 Handling | Treated as accessible | Treated as unreachable |
| Name Cleaning | 12 suffixes | 31 suffixes + parenthetical removal |
| Excel Headers | Manual fix required | Auto-detects & strips duplicate headers |

### 2. File Structure
project/
├── company_website_finder_v2.py   # NEW — main engine
├── validate_preparation.py        # NEW — dry-run analyzer
├── requirements_v2.txt            # NEW — updated deps
├── website_finder_cache.db        # AUTO-GENERATED — SQLite cache
├── finder_checkpoint.json         # AUTO-GENERATED — resume state
└── (your old v1 files can stay)

### 3. Output Files (Auto-Generated)
For `UAE_Registered_Companies.xlsx`, v2 produces:
- `UAE_Registered_Companies_enriched.xlsx` — Main output with all columns
- `*_REVIEW_QUEUE.xlsx` — Medium-confidence results for human check
- `*_FAILED.xlsx` — Records with no website or errors
- `*_SPV_SKIPPED.xlsx` — Entities intentionally skipped
- `*_REPORT.txt` — Text summary with confidence distribution

## Installation

```bash
# 1. Install updated dependencies
pip install -r requirements_v2.txt

# 2. (Optional but recommended) Preview what v2 will do
python validate_preparation.py UAE_Registered_Companies.xlsx

# 3. Run enrichment
python company_website_finder_v2.py UAE_Registered_Companies.xlsx

# 4. If interrupted, resume exactly where it stopped
python company_website_finder_v2.py UAE_Registered_Companies.xlsx --resume

python company_website_finder_v2.py input.xlsx [OPTIONS]

Options:
  -o, --output PATH          Output file path
  -c, --company-column TEXT  Column name (default: "Company Name")
  -w, --website-column TEXT  Output column (default: "Website")
  --region TEXT              Region hint (default: "Dubai")
  --workers INT              Concurrent workers 1-5 (default: 3)
  --resume                   Resume from checkpoint
  --delay-min FLOAT          Min seconds between requests (default: 1.8)
  --delay-max FLOAT          Max seconds between requests (default: 3.2)
  --cache-db PATH            SQLite cache path
  --checkpoint PATH          JSON checkpoint path