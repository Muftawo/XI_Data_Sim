# NLA Synthetic Data Generator

Generate synthetic datasets for NLA (National Lottery Authority) operator compliance monitoring. Includes intentional anomalies for testing detection systems.

## Project Structure

```
NLA_Proj/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration constants
│   ├── main.py                 # Main entry point
│   ├── generators/             # Data generation modules
│   │   ├── __init__.py
│   │   ├── transactions.py
│   │   ├── daily_summary.py
│   │   └── compliance_flags.py
│   ├── anomalies/              # Anomaly injection modules
│   │   ├── __init__.py
│   │   └── injectors.py
│   ├── detectors/              # Compliance detection modules
│   │   ├── __init__.py
│   │   ├── revenue_deviation.py
│   │   ├── payout_ratio.py
│   │   ├── transaction_structuring.py
│   │   ├── reporting_delay.py
│   │   └── alerts_generator.py
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       └── export.py
├── frontend/                   # Streamlit dashboard
│   ├── app.py                  # Main dashboard application
│   ├── requirements.txt        # Frontend-specific dependencies
│   └── README.md               # Frontend documentation
├── images/                      # Screenshots and documentation images
├── .venv/                      # Virtual environment (hidden)
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

1. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the data generation script:

```bash
python -m src.main
```

Or from the project root:
```bash
python3 -m src.main
```

### Run the Streamlit Dashboard

From any terminal:

```bash
cd /Users/muftawoomar/Projects/NLA_Proj
source .venv/bin/activate
streamlit run frontend/app.py
```

The dashboard provides interactive visualizations and analysis tools for exploring the generated data:

![Dashboard Overview](images/Dashboard%20overview.png)

![Dashboard Overview 2](images/Dashboard%20overview%202.png)

### Example Output

When executed, the script will generate datasets and display progress:

```
Generating synthetic datasets...
Generating transactions...
Generated 2,539,603 transactions
Generating daily operator summary...
Generated 900 daily summaries
Generating compliance flags...
Generated 25 compliance flags

Injecting anomalies...

Running compliance detection algorithms...
Running detection algorithms...
  - Revenue Deviation Detector...
  - Payout Ratio Breach Detector...
  - Transaction Structuring Detector...
  - Reporting Delay Detector...
Generated 45 alerts

Exporting datasets...
✓ Exported transactions.csv
✓ Exported daily_operator_summary.csv
✓ Exported compliance_flags.csv
✓ Exported alerts.csv
✓ Exported transactions.parquet
✓ Exported daily_operator_summary.parquet
✓ Exported compliance_flags.parquet
✓ Exported alerts.parquet

======================================================================
INTENTIONAL ANOMALIES SUMMARY
======================================================================

1. UNDER-REPORTED GGR (OPR_002, OPR_006):
   - Operator 2: Consistently under-reports GGR by 20-30%
   - Operator 6: Sporadically under-reports GGR by 25-35%

2. STRUCTURING (OPR_003):
   - Creates 3x more transactions with small bet amounts (10-500)
   - Pattern occurs on first 3 days of each week

3. SUDDEN REVENUE DROPS (OPR_004):
   - Revenue drops 40-60% in days leading up to remittance dates (15th)
   - Accompanied by late remittance flags

4. ABNORMAL PAYOUT RATIOS (OPR_007):
   - Payout amounts are 30-80% higher than expected
   - Multiple odds_change flags generated

5. MISSING DATA WINDOWS (OPR_005):
   - Complete data gaps on days 15, 16, and 45
   - High severity data_gap flags generated

6. ADDITIONAL UNDER-REPORTING (OPR_006):
   - Random days with 25-35% GGR reduction
   - Creates inconsistency in reporting patterns

======================================================================

======================================================================
DETECTION ALERTS SUMMARY
======================================================================

Total Alerts Generated: 45

Alerts by Type:
  - revenue_deviation: 12
  - payout_ratio_breach: 8
  - transaction_structuring: 15
  - reporting_delay: 10

Alerts by Severity:
  - HIGH: 18
  - MEDIUM: 20
  - LOW: 7

======================================================================

Dataset generation complete!

Files created:
  - transactions.csv (2,745,814 rows)
  - daily_operator_summary.csv (900 rows)
  - compliance_flags.csv (25 rows)
  - alerts.csv (45 rows)

Parquet versions also created.
```

**Note:** The exact number of rows may vary slightly due to anomaly injection (e.g., structuring adds additional transactions).

## Generated Datasets

The script generates four datasets in both CSV and Parquet formats:

1. **transactions.csv/parquet**
   - `transaction_id`, `operator_id`, `player_id`
   - `bet_amount`, `payout_amount`, `game_type`
   - `timestamp`, `channel`

   ![Sample Transaction Data](images/sample%20trasaction%20data.png)

2. **daily_operator_summary.csv/parquet**
   - `operator_id`, `date`
   - `total_bets`, `total_payouts`, `GGR`
   - `tax_due`, `tax_paid`

   ![Daily Summary Dashboard](images/Daily%20summary.png)

3. **compliance_flags.csv/parquet**
   - `operator_id`, `flag_type`, `severity`, `detected_at`

4. **alerts.csv/parquet**
   - `alert_id`, `operator_id`, `alert_type`, `severity`, `explanation`, `detected_at`
   - Additional fields vary by alert type (e.g., `deviation_sigma`, `rtp`, `transaction_count`)

## Intentional Anomalies

The datasets include 6 types of intentional anomalies:

1. **Under-reported GGR** (OPR_002, OPR_006)
   - Operator 2: Consistently under-reports by 20-30%
   - Operator 6: Sporadically under-reports by 25-35%

2. **Structuring** (OPR_003)
   - 3x more transactions with small bet amounts (10-500)
   - Pattern occurs on first 3 days of each week

3. **Sudden Revenue Drops** (OPR_004)
   - Revenue drops 40-60% before remittance dates (15th)
   - Accompanied by late remittance flags

4. **Abnormal Payout Ratios** (OPR_007)
   - Payout amounts 30-80% higher than expected
   - Multiple odds_change flags generated

5. **Missing Data Windows** (OPR_005)
   - Complete data gaps on days 15, 16, and 45
   - High severity data_gap flags generated

6. **Additional Under-reporting** (OPR_006)
   - Random days with 25-35% GGR reduction
   - Creates inconsistency in reporting patterns

## Compliance Detection System

The system includes four explainable detection algorithms designed for regulatory compliance monitoring:

### 1. Revenue Deviation Detector
- **Rule**: `|Actual GGR – Expected GGR| > Xσ → Flag`
- **Methodology**: Uses rolling 30-day mean and standard deviation to identify significant revenue deviations
- **Configurable**: `REVENUE_DEVIATION_SIGMA_THRESHOLD` (default: 3.0σ)

### 2. Payout Ratio Breach Detector
- **Rule**: `If RTP outside approved range → Flag`
- **Methodology**: Calculates Return to Player (RTP) = Total Payouts / Total Bets and compares against regulatory limits
- **Configurable**: `PAYOUT_RATIO_MIN` (default: 0.85), `PAYOUT_RATIO_MAX` (default: 0.95)

### 3. Transaction Structuring Detector
- **Rule**: `Many small bets below threshold within time window → Flag`
- **Methodology**: Identifies excessive small transactions (< threshold) within time windows to detect potential money laundering patterns
- **Configurable**: 
  - `STRUCTURING_THRESHOLD_AMOUNT` (default: $500)
  - `STRUCTURING_TIME_WINDOW_HOURS` (default: 24 hours)
  - `STRUCTURING_MIN_TRANSACTIONS` (default: 50)

### 4. Reporting Delay Detector
- **Rule**: `Missing or late daily summary → Flag`
- **Methodology**: Compares expected reporting dates against actual submissions to identify missing or delayed reports
- **Configurable**: `REPORTING_DELAY_HOURS` (default: 48 hours)

### Explainability
All alerts include detailed, regulatory-friendly explanations that provide:
- Exact detection methodology used
- Specific values and calculations
- Regulatory compliance context
- Clear severity assessment

## Configuration

Modify `src/config.py` to adjust:
- Number of operators and players
- Date range (DAYS_BACK)
- Tax rate
- Bet amount ranges
- Anomaly operators
- Detection algorithm parameters (see Compliance Detection System above)

