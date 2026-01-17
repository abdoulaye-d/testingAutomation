# CSV Field Comparison Tool v2 - With Consistency Testing

A Streamlit application for comparing GOLD CSV data against multiple TEST runs, providing both **accuracy** and **consistency** metrics.

## What's New in V2

### Consistency Testing
- Upload **up to 10 TEST runs** to compare against a single GOLD dataset
- **Accuracy**: Measures how well each TEST run matches GOLD data
- **Consistency**: Measures how similar TEST runs are to *each other* (independent of GOLD)

### Key Features
- All original validation logic preserved (row counts, job names)
- Accuracy calculated per TEST run
- Consistency calculated across all TEST runs
- Enhanced Excel export with detailed breakdowns

## Features

- **Multiple Comparison Modes:**
  - Exact matching for standard fields
  - Array field comparison (e.g., `field[0]`, `field[1]`)
  - Similarity-based matching for fuzzy fields (addresses, names)

- **Interactive UI:**
  - Upload 1 GOLD CSV file
  - Upload 1-10 TEST CSV files
  - Select specific fields or all fields for comparison
  - Real-time validation and feedback

- **Comprehensive Results:**
  - Field-level accuracy metrics (per TEST run)
  - Field-level consistency metrics (across all TEST runs)
  - Overall summary statistics
  - Downloadable Excel report with multiple sheets

## Quick Start

### Installation

1. **Navigate to project folder:**
   ```bash
   cd /Users/pavilyor/Code/testingAutomation
   ```

2. **Create virtual environment (if not already created):**
   ```bash
   python3 -m venv venv
   ```

3. **Activate virtual environment:**
   ```bash
   # Mac/Linux
   source venv/bin/activate

   # Windows
   venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Run Application

```bash
streamlit run src/app_v2.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

### 1. Prepare Your CSV Files

**GOLD File:**
- Authenticated baseline data
- Must have `job_id` and `job_name` columns
- Contains all fields to compare

**TEST Files (1-10):**
- Test run data to validate
- Must have same `job_id` and `job_name` columns as GOLD
- Should have matching row counts and job names (validated automatically)

**Example CSV structure:**
```csv
job_id,job_name,field_name,address[0],address[1]
123,ClaimA,Value1,123 Main St,Apt 4
124,ClaimB,Value2,456 Oak Ave,Suite 200
```

### 2. Upload Files

- Click "Upload GOLD CSV file" and select your baseline data
- Click "Upload TEST CSV file(s)" and select 1-10 test runs
- Files are validated immediately upon upload

### 3. Pre-Analysis Validation

The tool automatically validates:
- **Row Count:** Each TEST file must have same number of rows as GOLD
- **Job Names:** Each TEST file must have same job names as GOLD
- **Warnings:** Issues are flagged but analysis can still proceed

### 4. Select Fields

- Use filter box to search for specific fields
- Check individual fields or "Select All"
- Only selected fields will be analyzed

### 5. Run Analysis

- Click "Run Analysis" button
- Wait for processing (may take 30s-2min for large datasets)
- View results on screen

### 6. Review Results

**Summary Metrics:**
- Average accuracy for each TEST run
- Average consistency across all runs

**Detailed Table:**
- Field name
- Accuracy for Run 1, Run 2, ..., Run N (%)
- Consistency across all runs (%)

**Excel Export:**
- "Accuracy & Consistency" sheet: Summary table
- "Run 1 Details", "Run 2 Details", etc.: Row-by-row comparisons
- "Consistency Breakdown": Field-level consistency details

## Understanding Metrics

### Accuracy
**Definition:** How well a TEST run matches the GOLD data

**Calculation:**
- For each field in each TEST run, compare to GOLD value
- Count valid matches vs total comparisons
- Accuracy % = (valid matches / total) × 100

**Example:**
- Field "address" in Run 1: 95% accuracy
- Field "address" in Run 2: 92% accuracy
- Means Run 1 matches GOLD better than Run 2

### Consistency
**Definition:** How similar TEST runs are to *each other* (ignores GOLD)

**Calculation:**
- For each field position, collect values from all TEST runs
- Count how many runs agree (have the same value)
- Consistency % = (agreeing runs / total runs) × 100

**Examples:**
- 3 runs with values [A, A, A] = 100% consistent (all match)
- 3 runs with values [A, A, B] = 67% consistent (2 out of 3 match)
- 3 runs with values [A, B, C] = 33% consistent (each different)

**Important:**
- Consistency is **independent** of accuracy
- A field can have 0% accuracy but 100% consistency
- This happens when all TEST runs produce the same *wrong* value

## Configuration

Edit `src/config.py` to customize:

```python
# Fields requiring fuzzy matching (similarity-based)
COMPARE_FIELDS = [
    'loss_details.loss_location_address',
    'contact_details.contact_address',
    'insured_details.insured_address'
]

# Similarity threshold (0.0-1.0)
THRESHOLD = 0.8  # 80% similarity required
```

## Comparison Logic

### 1. Exact Match Fields
Standard fields not in `COMPARE_FIELDS` require exact matches.

### 2. Array Fields
Fields with brackets (e.g., `field[0]`, `field[1]`):
- Compared across all indices
- Accuracy calculated at base field level (without indices)

### 3. Similarity Match Fields
Fields in `COMPARE_FIELDS` use fuzzy matching:
- Similarity ratio ≥ threshold (default: 0.8)
- Useful for addresses, names with minor variations

## Output

### Accuracy & Consistency Table
- **Field:** Base field name
- **Accuracy Run 1 (%):** How well Run 1 matches GOLD
- **Accuracy Run 2 (%):** How well Run 2 matches GOLD
- **...**: Additional runs
- **Consistency (%):** How similar all runs are to each other

### Excel Export Sheets
1. **Accuracy & Consistency:** Summary table
2. **Run 1 Details:** Row-by-row comparison for Run 1
3. **Run 2 Details:** Row-by-row comparison for Run 2
4. **...**: Additional run details
5. **Consistency Breakdown:** Detailed consistency calculations

## Project Structure

```
testingAutomation/
├── src/
│   ├── app.py          # Original v1 (accuracy only)
│   ├── app_v2.py       # New v2 (accuracy + consistency)
│   ├── config.py       # Configuration settings
│   └── utils.py        # Utility functions (includes consistency logic)
├── .gitignore
├── README.md           # Original v1 documentation
├── README_V2.md        # This file - v2 documentation
├── HOW_TO_RUN.txt
└── requirements.txt
```

## Requirements

- Python 3.8+
- streamlit 1.29.0
- pandas 2.1.4
- openpyxl 3.1.2
- xlsxwriter 3.1.9

## Troubleshooting

**Issue:** "Maximum 10 TEST files allowed"
- Remove some files before uploading

**Issue:** "Row count mismatch" or "Job name mismatch"
- Review warnings in Pre-Analysis Validation section
- Edit CSV files to align rows and job names
- Analysis can still proceed, but metrics may be unreliable

**Issue:** "No fields available"
- Verify CSV has columns beyond `job_id` and `job_name`

**Issue:** Large file performance
- Select specific fields instead of all fields
- Process datasets with fewer rows first

## Migration from V1

**To use the new v2 tool:**
```bash
streamlit run src/app_v2.py
```

**To continue using v1 (accuracy only):**
```bash
streamlit run src/app.py
```

Both versions are maintained and can be used independently.

## Use Cases

### Use Case 1: Prompt Engineering Validation
- Run same prompt 5 times (5 TEST files)
- Check accuracy: Does it match GOLD?
- Check consistency: Do all runs produce the same output?
- Goal: 95%+ accuracy AND 95%+ consistency

### Use Case 2: Model Comparison
- Run 3 different models on same task (3 TEST files)
- Which model has highest accuracy vs GOLD?
- Which model has highest consistency (reliability)?

### Use Case 3: A/B Testing
- Test 2 different approaches (2 TEST files)
- Compare accuracy scores
- If both have high consistency, the approach is stable

## License

MIT License - See LICENSE file for details
