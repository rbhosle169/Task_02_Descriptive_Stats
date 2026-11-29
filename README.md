
# Research Task 2 — Descriptive Statistics and Grouped Analysis

## Project Overview

This project is part of Syracuse University's research activities and extends Research Task 1 by introducing grouped descriptive statistical analysis and a comparison of three analytical approaches:

- Pure Python (standard library)
- Pandas
- Polars

The objective is to produce consistent descriptive statistics across all three implementations while evaluating their usability, statistical consistency, and implementation tradeoffs.

## Current Project Status

**In Progress — Pure Python implementation completed.**

## Dataset

The analysis uses the professor-provided 2024 Facebook political advertising dataset:

`2024_fb_ads_president_scored_anon.csv`

The dataset contains:

- Total records: 246,745
- Total columns: 41
- Unique page groups: 4,475
- Unique page/ad combination groups: 246,745

This dataset differs from the dataset used in Research Task 1.

The original dataset is not included in this public repository.

## Completed Work

- [x] GitHub repository creation
- [x] Local Python development environment setup
- [x] Dataset inspection and schema verification
- [x] Pandas and Polars installation
- [x] Pure Python descriptive statistics
- [x] Grouped analysis by page_id
- [x] Grouped analysis by page_id and ad_id
- [x] Successful execution of the Pure Python script
- [x] Generation of statistical output files
- [ ] Pandas implementation
- [ ] Polars implementation
- [ ] Cross-library statistical validation
- [ ] Comparative analysis and research reflection
- [ ] Final project documentation

## Pure Python Implementation

The `pure_python_stats.py` script uses only Python's standard library to calculate descriptive statistics at three levels:

1. Overall dataset
2. Groups defined by page_id
3. Groups defined by page_id and ad_id

### Numeric Statistics

- Nonmissing count
- Mean
- Minimum
- Maximum
- Median
- Sample standard deviation

### Categorical Statistics

- Nonmissing count
- Unique value count
- Mode and frequency
- Top five values by frequency

### Data Quality Analysis

- Missing-value counts
- Missing-value percentages
- Inferred column types
- Identification of numeric and categorical fields
- Handling of single-record groups

## Preliminary Findings

The Pure Python implementation successfully processed all 246,745 records across 41 columns.

The grouped analysis identified 4,475 distinct page groups and 246,745 page/ad combination groups.

The number of page/ad combination groups equals the total number of records, indicating that each combination corresponds to a single record in this dataset.

Sample standard deviation is reported as undefined for groups containing fewer than two numeric observations.

## Requirements

- Python 3.11
- Pandas 2.3.3
- Polars 2.2.0

The Pure Python implementation does not require third-party libraries. Pandas and Polars are installed in preparation for the subsequent implementations.

## Installation

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## Execution

Place the professor-provided CSV file in the local project directory and execute:

```bash
python pure_python_stats.py 2024_fb_ads_president_scored_anon.csv
```

## Generated Output Files

The Pure Python script generates the following files in the local results directory:

- pure_python_dataset_stats.csv
- pure_python_by_page_id.csv.gz
- pure_python_by_page_id_ad_id.csv.gz
- pure_python_summary.json

Grouped outputs are compressed to reduce storage requirements.

The generated statistical outputs and original dataset are retained locally and are not included in this public repository.

## Repository Structure

- README.md — Project overview and progress documentation
- pure_python_stats.py — Pure Python statistical implementation
- requirements.txt — Project dependencies
- .gitignore — Git exclusion rules

## Next Steps

The next phase of this research will focus on implementing equivalent dataset-level and grouped descriptive statistics using Pandas and Polars.

The outputs from all three implementations will then be compared to evaluate statistical consistency, data-type handling, missing-value treatment, implementation complexity, and reproducibility.

## Research Status

The Pure Python implementation has been successfully executed. Research Task 2 remains in progress, with Pandas, Polars, comparative validation, and final research reflection pending.
