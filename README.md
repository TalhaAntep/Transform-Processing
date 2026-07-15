# DataPrep Studio

A Streamlit-based data preparation workspace that automates the most time-consuming parts of exploratory data analysis and ETL preprocessing. Upload a raw dataset, inspect its quality, clean it automatically or manually, and export a warehouse-ready CSV.

## Overview

DataPrep Studio implements the **Transform** stage of an ETL pipeline. It profiles uploaded data, identifies missing values and duplicate rows, detects outliers, infers likely column roles, and provides reproducible preprocessing operations through a browser interface.

The project is designed for data science and data warehouse workflows where raw CSV, Excel, or JSON files must be inspected and standardized before analysis or loading.

## Key Features

- Upload CSV, XLSX, XLS, and JSON datasets.
- Preview data and inspect row count, column count, file size, and quality statistics.
- Generate per-column profiles including data type, uniqueness, missing values, minimum, maximum, mean, and standard deviation.
- Infer likely column roles such as binary, continuous, categorical, identifier-like, and high-cardinality text.
- Visualize distributions, category frequencies, correlations, missing values, and IQR-based outliers with Plotly.
- Run an automatic five-step cleaning pipeline:
  1. Remove columns with excessive missingness.
  2. Remove duplicate rows.
  3. Fill numeric missing values with the median.
  4. Fill categorical missing values with the mode.
  5. Cap outliers at IQR boundaries.
- Apply manual operations for missing values, duplicate removal, outlier handling, categorical encoding, and feature scaling.
- Use label encoding or one-hot encoding for categorical features.
- Apply Min-Max or Z-score scaling to numeric columns.
- Compare original and processed dataset dimensions before export.
- Download the processed dataset as CSV.
- Store upload history and preprocessing logs in SQLite.

## Tech Stack

- Python 3.10+
- Streamlit
- Pandas and NumPy
- Scikit-learn
- Plotly
- SQLite
- openpyxl and xlrd

## Project Structure

```text
DataPrep-Studio/
|-- app.py                    # Streamlit application and page navigation
|-- modules/
|   |-- analyzer.py           # Profiling, statistics, and role inference
|   |-- preprocessor.py       # Cleaning and transformation operations
|   `-- database.py           # SQLite upload history and operation logs
|-- sample_data/
|   `-- titanic.csv           # Demonstration dataset
|-- requirements.txt
|-- paper.md
`-- README.md
```

## Application Workflow

### 1. Upload

Upload a supported file. The application validates the input, loads it into a DataFrame, records upload metadata, and displays an initial preview.

### 2. Analyze

Review column profiles, inferred roles, distributions, correlations, missing-value patterns, and outlier statistics before modifying the data.

### 3. Process

Choose automatic mode for a complete baseline cleaning pipeline or manual mode for fine-grained control over each transformation.

### 4. Export

Compare the original and processed datasets, review the applied operation log, and download the cleaned data as CSV.

## Installation

### Prerequisites

- Python 3.10 or newer
- pip

### Setup

```bash
git clone https://github.com/TalhaAntep/DataPrep-Studio.git
cd DataPrep-Studio
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` if Streamlit does not open the browser automatically.

## Quick Demo

Use `sample_data/titanic.csv` to explore the full workflow. The sample contains missing values, categorical fields, and numeric outliers that demonstrate profiling and preprocessing features.

## Data Flow

```text
Raw CSV / Excel / JSON
          |
          v
       Upload
       Extract
          |
          v
       Analyze
 Missing values, duplicates,
 distributions, and outliers
          |
          v
      Transform
 Automatic or manual cleaning
          |
          v
        Export
 Warehouse-ready CSV + logs
```

## Persistence

The application creates a local SQLite database for:

- Upload history: filename, upload time, dimensions, size, missing-value count, and duplicate count.
- Preprocessing logs: operation name, details, related upload, and execution time.

Generated exports and local database files are excluded from version control where appropriate.

## Possible Extensions

- Direct PostgreSQL, Snowflake, or other warehouse connections.
- Schema validation and data contracts.
- Batch processing for multiple files.
- Machine-learning-assisted quality checks.
- Reusable preprocessing pipelines.

## License

This project is intended for educational and portfolio use.