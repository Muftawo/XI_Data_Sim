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
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       └── export.py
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

## Generated Datasets

The script generates three datasets in both CSV and Parquet formats:

1. **transactions.csv/parquet**
   - `transaction_id`, `operator_id`, `player_id`
   - `bet_amount`, `payout_amount`, `game_type`
   - `timestamp`, `channel`

2. **daily_operator_summary.csv/parquet**
   - `operator_id`, `date`
   - `total_bets`, `total_payouts`, `GGR`
   - `tax_due`, `tax_paid`

3. **compliance_flags.csv/parquet**
   - `operator_id`, `flag_type`, `severity`, `detected_at`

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

## Configuration

Modify `src/config.py` to adjust:
- Number of operators and players
- Date range (DAYS_BACK)
- Tax rate
- Bet amount ranges
- Anomaly operators

## License

Internal use only.

