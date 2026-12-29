
# Research Task 2 — Descriptive Statistics and Grouped Analysis

## Project Overview

This project is part of Syracuse University's research activities and extends Research Task 1 by introducing grouped descriptive statistical analysis and a comparison of three analytical approaches:

- Pure Python (standard library)
- Pandas
- Polars

The objective is to produce consistent descriptive statistics across all three implementations while evaluating their usability, statistical consistency, computational efficiency, and implementation tradeoffs.

## Current Project Status

**In Progress — Pure Python, Pandas, and Polars implementations completed. Dataset-level cross-library statistical validation passed.**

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
- [x] Pure Python grouped analysis by page_id
- [x] Pure Python grouped analysis by page_id and ad_id
- [x] Successful execution of the Pure Python script
- [x] Generation of Pure Python statistical output files
- [x] Pandas implementation
- [x] Pandas data cleaning and missing-value handling
- [x] Pandas dataset-level descriptive statistics
- [x] Pandas grouped analysis by page_id
- [x] Pandas grouped analysis by page_id and ad_id
- [x] Optimization for single-record groups
- [x] Successful execution of the Pandas script
- [x] Generation of Pandas statistical output files
- [x] Preliminary validation of dataset dimensions and group counts
- [ ] Polars implementation
- [ ] Detailed cross-library statistical validation
- [ ] Comparative performance analysis
- [ ] Research findings and reflection
- [ ] Final project documentation

## Pure Python Implementation

The `pure_python_stats.py` script uses only Python's standard library to calculate descriptive statistics at three levels:

1. Overall dataset
2. Groups defined by page_id
3. Groups defined by page_id and ad_id

The implementation uses standard Python libraries, including csv, collections, math, json, gzip, and pathlib, to perform data processing, statistical calculations, grouped aggregation, and output generation.

## Pandas Implementation

The `pandas_stats.py` script uses Pandas to perform equivalent descriptive statistics and grouped analysis at the same three levels:

1. Overall dataset
2. Groups defined by page_id
3. Groups defined by page_id and ad_id

The implementation includes:

- CSV loading and DataFrame inspection
- Data cleaning and missing-value normalization
- Column type inference
- Numeric and categorical descriptive statistics
- Grouped analysis using Pandas groupby()
- Frequency analysis using value_counts()
- Unique value analysis using nunique()
- Numeric summaries using describe()
- Optimization for single-record groups
- Compressed statistical output generation
- Execution time measurement

The Pandas implementation follows comparable statistical definitions and missing-value rules to support subsequent validation against the Pure Python implementation.

## Statistical Methodology

Both completed implementations calculate the following statistics.

### Numeric Statistics

- Nonmissing count
- Mean
- Minimum
- Maximum
- Median
- Sample standard deviation

Sample standard deviation uses ddof=1 and is reported as undefined when fewer than two numeric observations are available.

### Categorical Statistics

- Nonmissing count
- Unique value count
- Mode and frequency
- Top five values by frequency

A deterministic alphabetical tie-breaking rule is used when categorical values have equal frequencies.

### Data Quality Analysis

- Missing-value counts
- Missing-value percentages
- Inferred column types
- Identification of numeric and categorical fields
- Preservation of identifiers as categorical values
- Handling of single-record groups
- Consistent missing-value normalization

Structured range fields, including spending, impressions, and estimated audience size, are treated as categorical values rather than exact numeric measurements.

## Preliminary Findings

Both the Pure Python and Pandas implementations successfully processed all 246,745 records across 41 columns.

The grouped analysis identified 4,475 distinct page groups and 246,745 page/ad combination groups.

The number of page/ad combination groups equals the total number of records, indicating that each combination corresponds to a single record in this dataset.

### Preliminary Cross-Library Comparison

| Metric | Pure Python | Pandas |
|---|---:|---:|
| Total records | 246,745 | 246,745 |
| Total columns | 41 | 41 |
| Page groups | 4,475 | 4,475 |
| Page/ad combination groups | 246,745 | 246,745 |
| Execution status | Successful | Successful |
| Output files generated | 4 | 4 |

The preliminary comparison confirms that both implementations agree on dataset dimensions and group counts.

Detailed statistical equivalence across individual columns and grouped outputs will be evaluated after the Polars implementation is completed.

## Pandas Execution Performance

The Pandas implementation was successfully executed using Pandas version 2.3.3.

- Execution time: 271.50 seconds
- Approximate execution duration: 4 minutes and 31.5 seconds
- Total records processed: 246,745
- Total columns analyzed: 41
- Page groups processed: 4,475
- Page/ad combination groups processed: 246,745

An optimization was implemented for single-record groups to avoid unnecessary repeated statistical operations while preserving the intended statistical definitions.

The recorded execution time includes data loading, cleaning, statistical calculations, grouped analysis, and output generation.

A comparative performance conclusion will be developed after equivalent execution measurements are available for all three implementations.

## Requirements

- Python 3.11
- Pandas 2.3.3
- Polars 2.2.0

The Pure Python implementation does not require third-party libraries.

Pandas is used for the second implementation, while Polars has been installed in preparation for the next phase of the research.

## Installation

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## Execution

Place the professor-provided CSV file in the local project directory.

### Run the Pure Python implementation

```bash
python pure_python_stats.py 2024_fb_ads_president_scored_anon.csv
```

### Run the Pandas implementation

```bash
python pandas_stats.py 2024_fb_ads_president_scored_anon.csv
```

For real-time terminal progress, the scripts can also be executed using Python's unbuffered output option:

```bash
python -u pure_python_stats.py 2024_fb_ads_president_scored_anon.csv
python -u pandas_stats.py 2024_fb_ads_president_scored_anon.csv
```

## Generated Output Files

Both implementations save their statistical outputs in the local `results` directory.

### Pure Python Output Files

- `pure_python_dataset_stats.csv`
- `pure_python_by_page_id.csv.gz`
- `pure_python_by_page_id_ad_id.csv.gz`
- `pure_python_summary.json`

### Pandas Output Files

- `pandas_dataset_stats.csv`
- `pandas_by_page_id.csv.gz`
- `pandas_by_page_id_ad_id.csv.gz`
- `pandas_summary.json`

A total of eight statistical output files have been successfully generated.

Grouped outputs are compressed to reduce storage requirements.

The generated statistical outputs and original dataset are retained locally and are not included in this public repository.

## Repository Structure

- `README.md` — Project overview and progress documentation
- `pure_python_stats.py` — Pure Python statistical implementation
- `pandas_stats.py` — Pandas statistical implementation
- `requirements.txt` — Project dependencies
- `.gitignore` — Git exclusion rules

## Research Skills Developed

This research project supports the development and refinement of the following STEM-related skills:

- Python programming
- Data cleaning and preprocessing
- Descriptive statistical analysis
- Large-scale data processing
- Data type inference
- Missing-value analysis
- Grouped data aggregation
- Pandas DataFrame operations
- Algorithm optimization
- Computational performance measurement
- Statistical validation
- Reproducible research practices
- GitHub version control
- Technical documentation

## Research Limitations

The current comparison establishes agreement in dataset dimensions and group counts but does not yet establish complete statistical equivalence across all generated outputs.

Execution time may be influenced by hardware, software versions, implementation choices, compression, and file-writing operations.

Reported advertising ranges are not interpreted as exact spending or impression values.

The analysis is descriptive and does not establish causal relationships or advertising effectiveness.

## Next Steps

The next phase of this research will focus on:

1. Implementing equivalent dataset-level descriptive statistics using Polars.
2. Performing grouped analysis using page_id.
3. Performing grouped analysis using page_id and ad_id.
4. Generating Polars statistical output files.
5. Comparing individual statistical results across Pure Python, Pandas, and Polars.
6. Evaluating execution performance and implementation tradeoffs.
7. Documenting statistical findings, limitations, and research reflections.
8. Completing final project documentation.

## Research Status

The Pure Python and Pandas implementations have been successfully executed.

Preliminary validation confirms matching dataset dimensions and group counts across both implementations.

Research Task 2 remains in progress, with the Polars implementation, detailed statistical validation, comparative performance analysis, and final research reflection planned for the subsequent phase.

## Latest Progress — Polars and Statistical Validation

The Polars implementation successfully processed 246,745 records across 41 columns.

The grouped analysis identified:

- 4,475 unique page groups
- 246,745 unique page/ad combination groups
- Polars execution time: 141.42 seconds

An automated validation script, `validate_results.py`, was developed to compare descriptive statistics across all three implementations.

### Validation Results

| Comparison | Fields Compared | Mismatches |
|---|---:|---:|
| Pure Python vs. Pandas | 574 | 0 |
| Pure Python vs. Polars | 574 | 0 |

All dataset-level statistical comparisons passed within the specified numerical tolerance.

### Remaining Work

- Detailed grouped statistical validation
- Comparative performance and implementation analysis
- Final research findings and reflection
- Final project documentation

Research Task 2 remains in progress.
