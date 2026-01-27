"""
Generate synthetic datasets for NLA operator compliance monitoring.
Includes intentional anomalies for testing detection systems.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_OPERATORS = 10
NUM_PLAYERS = 5000
DAYS_BACK = 90  # Generate 90 days of data
START_DATE = datetime.now() - timedelta(days=DAYS_BACK)

# Operator IDs
OPERATOR_IDS = [f"OPR_{i:03d}" for i in range(1, NUM_OPERATORS + 1)]
PLAYER_IDS = [f"PLR_{i:06d}" for i in range(1, NUM_PLAYERS + 1)]
GAME_TYPES = ["Lotto", "Sports Betting", "Instant Win", "Keno", "Scratch Card", "Virtual Sports"]
CHANNELS = ["web", "mobile", "USSD"]

# Tax rate (example: 15%)
TAX_RATE = 0.15

print("Generating synthetic datasets...")

# ============================================================================
# 1. TRANSACTIONS TABLE
# ============================================================================
print("Generating transactions...")

transactions = []
transaction_id_counter = 1

# Generate transactions for each day
for day_offset in range(DAYS_BACK):
    current_date = START_DATE + timedelta(days=day_offset)
    
    # Normal transaction volume per day (varies by day of week)
    day_of_week = current_date.weekday()
    base_transactions = 2000 if day_of_week < 5 else 3000  # More on weekends
    
    for operator_id in OPERATOR_IDS:
        # Vary transaction volume by operator
        operator_multiplier = np.random.uniform(0.5, 2.0)
        num_transactions = int(base_transactions * operator_multiplier)
        
        # ANOMALY 1: Structuring - Operator 3 creates many small bets below threshold
        if operator_id == "OPR_003" and day_offset % 7 < 3:  # First 3 days of week
            num_transactions = int(num_transactions * 3)  # 3x more transactions
            bet_amount_range = (10, 500)  # Small bets
        else:
            bet_amount_range = (50, 5000)
        
        for _ in range(num_transactions):
            player_id = random.choice(PLAYER_IDS)
            bet_amount = np.random.uniform(bet_amount_range[0], bet_amount_range[1])
            
            # Calculate payout (house edge ~5-10%)
            house_edge = np.random.uniform(0.05, 0.10)
            payout_amount = bet_amount * (1 - house_edge) * np.random.uniform(0, 1.5)  # Some wins, some losses
            
            game_type = random.choice(GAME_TYPES)
            channel = random.choice(CHANNELS)
            
            # Random timestamp within the day
            hour = np.random.randint(0, 24)
            minute = np.random.randint(0, 60)
            second = np.random.randint(0, 60)
            timestamp = current_date.replace(hour=hour, minute=minute, second=second)
            
            transactions.append({
                "transaction_id": f"TXN_{transaction_id_counter:08d}",
                "operator_id": operator_id,
                "player_id": player_id,
                "bet_amount": round(bet_amount, 2),
                "payout_amount": round(payout_amount, 2),
                "game_type": game_type,
                "timestamp": timestamp.isoformat(),
                "channel": channel
            })
            transaction_id_counter += 1

transactions_df = pd.DataFrame(transactions)

# ANOMALY 2: Missing data windows - Remove data for Operator 5 on specific dates
missing_dates = [
    START_DATE + timedelta(days=15),
    START_DATE + timedelta(days=16),
    START_DATE + timedelta(days=45),
]
for missing_date in missing_dates:
    mask = (transactions_df['operator_id'] == 'OPR_005') & \
           (pd.to_datetime(transactions_df['timestamp']).dt.date == missing_date.date())
    transactions_df = transactions_df[~mask]

# ANOMALY 3: Abnormal payout ratios - Operator 7 has suspiciously high payouts
mask_op7 = transactions_df['operator_id'] == 'OPR_007'
transactions_df.loc[mask_op7, 'payout_amount'] = transactions_df.loc[mask_op7, 'payout_amount'] * np.random.uniform(1.3, 1.8)

print(f"Generated {len(transactions_df)} transactions")

# ============================================================================
# 2. DAILY_OPERATOR_SUMMARY TABLE
# ============================================================================
print("Generating daily operator summary...")

daily_summaries = []

for day_offset in range(DAYS_BACK):
    current_date = START_DATE + timedelta(days=day_offset)
    date_str = current_date.strftime("%Y-%m-%d")
    
    for operator_id in OPERATOR_IDS:
        # Get transactions for this operator and date
        operator_transactions = transactions_df[
            (transactions_df['operator_id'] == operator_id) &
            (pd.to_datetime(transactions_df['timestamp']).dt.date == current_date.date())
        ]
        
        if len(operator_transactions) == 0:
            # Missing data window - skip this day
            continue
        
        total_bets = operator_transactions['bet_amount'].sum()
        total_payouts = operator_transactions['payout_amount'].sum()
        ggr = total_bets - total_payouts
        tax_due = ggr * TAX_RATE
        
        # ANOMALY 4: Under-reported GGR - Operator 2 under-reports by 20-30%
        if operator_id == "OPR_002":
            ggr = ggr * np.random.uniform(0.70, 0.80)
            tax_due = ggr * TAX_RATE
        
        # ANOMALY 5: Sudden revenue drops before remittance dates
        # Remittance typically due on 15th of each month
        remittance_date = current_date.replace(day=15)
        days_before_remittance = (remittance_date - current_date).days
        
        if operator_id == "OPR_004" and 0 < days_before_remittance <= 3:
            # Sudden drop in reported revenue
            ggr = ggr * np.random.uniform(0.40, 0.60)
            total_bets = total_bets * np.random.uniform(0.40, 0.60)
            total_payouts = total_payouts * np.random.uniform(0.40, 0.60)
            tax_due = ggr * TAX_RATE
        
        # Tax payment status (usually paid with delay)
        tax_paid = 0.0
        if current_date.day >= 20:  # Tax paid after remittance date
            # Check previous month's tax
            prev_month_date = current_date - timedelta(days=30)
            prev_summaries = [s for s in daily_summaries 
                            if s['operator_id'] == operator_id and 
                            pd.to_datetime(s['date']).month == prev_month_date.month]
            if prev_summaries:
                prev_tax_due = sum(s['tax_due'] for s in prev_summaries)
                tax_paid = prev_tax_due * np.random.uniform(0.85, 1.0)  # Usually paid
        
        daily_summaries.append({
            "operator_id": operator_id,
            "date": date_str,
            "total_bets": round(total_bets, 2),
            "total_payouts": round(total_payouts, 2),
            "GGR": round(ggr, 2),
            "tax_due": round(tax_due, 2),
            "tax_paid": round(tax_paid, 2)
        })

daily_summary_df = pd.DataFrame(daily_summaries)

# ANOMALY 6: Additional under-reporting for Operator 6 (different pattern)
mask_op6 = daily_summary_df['operator_id'] == 'OPR_006'
# Randomly under-report on some days
op6_indices = daily_summary_df[mask_op6].index
random_selection = np.random.random(len(op6_indices)) < 0.15
selected_indices = op6_indices[random_selection]
# Apply under-reporting
daily_summary_df.loc[selected_indices, 'GGR'] *= np.random.uniform(0.65, 0.75)
daily_summary_df.loc[selected_indices, 'tax_due'] = daily_summary_df.loc[selected_indices, 'GGR'] * TAX_RATE

print(f"Generated {len(daily_summary_df)} daily summaries")

# ============================================================================
# 3. COMPLIANCE_FLAGS TABLE
# ============================================================================
print("Generating compliance flags...")

compliance_flags = []

# Generate flags based on anomalies and normal compliance checks

# Flag 1: Late remittance for Operator 4 (related to anomaly 5)
for month_offset in range(3):
    flag_date = START_DATE + timedelta(days=15 + month_offset * 30)
    compliance_flags.append({
        "operator_id": "OPR_004",
        "flag_type": "late_remittance",
        "severity": "high",
        "detected_at": (flag_date + timedelta(days=2)).isoformat()
    })

# Flag 2: Odds change for Operator 7 (abnormal payout ratios)
for i in range(5):
    flag_date = START_DATE + timedelta(days=np.random.randint(10, 80))
    compliance_flags.append({
        "operator_id": "OPR_007",
        "flag_type": "odds_change",
        "severity": "medium",
        "detected_at": flag_date.isoformat()
    })

# Flag 3: Data gaps for Operator 5 (missing data windows)
for missing_date in missing_dates:
    compliance_flags.append({
        "operator_id": "OPR_005",
        "flag_type": "data_gap",
        "severity": "high",
        "detected_at": (missing_date + timedelta(days=1)).isoformat()
    })

# Flag 4: Late remittance for Operator 2 (under-reporting)
for month_offset in range(2):
    flag_date = START_DATE + timedelta(days=18 + month_offset * 30)
    compliance_flags.append({
        "operator_id": "OPR_002",
        "flag_type": "late_remittance",
        "severity": "medium",
        "detected_at": flag_date.isoformat()
    })

# Flag 5: Structuring detection for Operator 3
for i in range(3):
    flag_date = START_DATE + timedelta(days=np.random.randint(5, 85))
    compliance_flags.append({
        "operator_id": "OPR_003",
        "flag_type": "odds_change",  # Using odds_change as proxy for structuring pattern detection
        "severity": "high",
        "detected_at": flag_date.isoformat()
    })

# Flag 6: Data gap for Operator 6 (sporadic under-reporting)
compliance_flags.append({
    "operator_id": "OPR_006",
    "flag_type": "data_gap",
    "severity": "medium",
    "detected_at": (START_DATE + timedelta(days=50)).isoformat()
})

# Flag 7: Additional odds change flags for various operators (normal compliance)
for operator_id in ["OPR_001", "OPR_008", "OPR_009", "OPR_010"]:
    for i in range(2):
        flag_date = START_DATE + timedelta(days=np.random.randint(20, 70))
        compliance_flags.append({
            "operator_id": operator_id,
            "flag_type": "odds_change",
            "severity": "low",
            "detected_at": flag_date.isoformat()
        })

compliance_flags_df = pd.DataFrame(compliance_flags)

print(f"Generated {len(compliance_flags_df)} compliance flags")

# ============================================================================
# EXPORT TO CSV AND PARQUET
# ============================================================================
print("\nExporting datasets...")

# Export to CSV
transactions_df.to_csv("transactions.csv", index=False)
daily_summary_df.to_csv("daily_operator_summary.csv", index=False)
compliance_flags_df.to_csv("compliance_flags.csv", index=False)

print("✓ Exported transactions.csv")
print("✓ Exported daily_operator_summary.csv")
print("✓ Exported compliance_flags.csv")

# Export to Parquet
transactions_df.to_parquet("transactions.parquet", index=False)
daily_summary_df.to_parquet("daily_operator_summary.parquet", index=False)
compliance_flags_df.to_parquet("compliance_flags.parquet", index=False)

print("✓ Exported transactions.parquet")
print("✓ Exported daily_operator_summary.parquet")
print("✓ Exported compliance_flags.parquet")

# ============================================================================
# SUMMARY OF ANOMALIES
# ============================================================================
print("\n" + "="*70)
print("INTENTIONAL ANOMALIES SUMMARY")
print("="*70)
print("\n1. UNDER-REPORTED GGR (OPR_002, OPR_006):")
print("   - Operator 2: Consistently under-reports GGR by 20-30%")
print("   - Operator 6: Sporadically under-reports GGR by 25-35%")
print("\n2. STRUCTURING (OPR_003):")
print("   - Creates 3x more transactions with small bet amounts (10-500)")
print("   - Pattern occurs on first 3 days of each week")
print("\n3. SUDDEN REVENUE DROPS (OPR_004):")
print("   - Revenue drops 40-60% in days leading up to remittance dates (15th)")
print("   - Accompanied by late remittance flags")
print("\n4. ABNORMAL PAYOUT RATIOS (OPR_007):")
print("   - Payout amounts are 30-80% higher than expected")
print("   - Multiple odds_change flags generated")
print("\n5. MISSING DATA WINDOWS (OPR_005):")
print("   - Complete data gaps on days 15, 16, and 45")
print("   - High severity data_gap flags generated")
print("\n6. ADDITIONAL UNDER-REPORTING (OPR_006):")
print("   - Random days with 25-35% GGR reduction")
print("   - Creates inconsistency in reporting patterns")
print("\n" + "="*70)

print("\nDataset generation complete!")
print(f"\nFiles created:")
print(f"  - transactions.csv ({len(transactions_df):,} rows)")
print(f"  - daily_operator_summary.csv ({len(daily_summary_df):,} rows)")
print(f"  - compliance_flags.csv ({len(compliance_flags_df):,} rows)")
print(f"\nParquet versions also created.")

