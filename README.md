# 💰 Spend Smart – Personalized Saving Suggestion Engine

A personal finance analytics application built with **Streamlit** that analyzes your spending data and provides actionable saving recommendations.

## Features

- **CSV Upload & Validation** – Upload transaction data with automatic format validation
- **Expense Categorization** – Auto-categorize and compute spending totals
- **Pattern Detection** – Detect overspending, weekend spikes, outliers, and subscription habits
- **Smart Recommendations** – Rule-based engine generates personalized saving tips
- **Interactive Dashboard** – Pie charts, bar charts, trend lines with Plotly
- **Savings Simulator** – Adjust sliders to project savings before & after
- **PDF Export** – Download a complete summary report

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the App

```bash
streamlit run app.py
```

### 3. Upload Data

Use the included `sample_data.csv` or your own CSV with these columns:

| Column   | Type   | Example        |
|----------|--------|----------------|
| Date     | Date   | 2026-01-12     |
| Merchant | String | Zomato         |
| Amount   | Number | 380            |
| Category | String | Food           |

## Project Structure

```
spend-smart/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── sample_data.csv         # 30 days of sample transactions
├── README.md
└── utils/
    ├── __init__.py
    ├── validator.py        # CSV parsing & validation
    ├── analyzer.py         # Expense analysis & pattern detection
    ├── recommender.py      # Rule-based recommendation engine
    ├── charts.py           # Plotly chart generators
    └── pdf_export.py       # PDF report generation
```

## Tech Stack

| Component        | Technology          |
|------------------|---------------------|
| Frontend         | Streamlit           |
| Data Processing  | Pandas, NumPy       |
| Visualization    | Plotly              |
| PDF Export       | fpdf2               |
| Language         | Python 3.10+        |

## Scoring Alignment

| Criteria          | Weight | Coverage                                       |
|-------------------|--------|------------------------------------------------|
| Insight Quality   | 40%    | Pattern detection, rule-based recommendations  |
| Visualization     | 30%    | Pie, bar, line, comparison charts              |
| Logic             | 20%    | Validation, categorization, savings estimation |
| Code Quality      | 10%    | Modular architecture, clean separation         |

## Author

Ram – MIT ADT University
