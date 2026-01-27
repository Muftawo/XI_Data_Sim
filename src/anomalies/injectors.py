"""
Inject intentional anomalies into synthetic datasets.
"""

import pandas as pd
import numpy as np
from datetime import timedelta

from ..config import (
    START_DATE,
    STRUCTURING_OPERATOR,
    UNDER_REPORT_OPERATOR_1,
    UNDER_REPORT_OPERATOR_2,
    REVENUE_DROP_OPERATOR,
    ABNORMAL_PAYOUT_OPERATOR,
    MISSING_DATA_OPERATOR,
    MISSING_DATA_DAY_OFFSETS,
    STRUCTURING_BET_RANGE,
    TAX_RATE,
)


def inject_transaction_anomalies(transactions_df: pd.DataFrame) -> pd.DataFrame:
    """
    Inject anomalies into transaction data.
    
    Args:
        transactions_df: DataFrame with transaction data
        
    Returns:
        DataFrame with anomalies injected
    """
    df = transactions_df.copy()
    
    # ANOMALY 1: Structuring - Operator 3 creates many small bets below threshold
    from ..config import DAYS_BACK
    for day_offset in range(DAYS_BACK):
        current_date = START_DATE + timedelta(days=day_offset)
        if day_offset % 7 < 3:  # First 3 days of week
            mask = (df['operator_id'] == STRUCTURING_OPERATOR) & \
                   (pd.to_datetime(df['timestamp']).dt.date == current_date.date())
            
            # Modify existing transactions to have smaller bet amounts
            df.loc[mask, 'bet_amount'] = np.random.uniform(
                STRUCTURING_BET_RANGE[0], 
                STRUCTURING_BET_RANGE[1], 
                size=mask.sum()
            )
            # Adjust payouts proportionally
            df.loc[mask, 'payout_amount'] = df.loc[mask, 'bet_amount'] * \
                (df.loc[mask, 'payout_amount'] / df.loc[mask, 'bet_amount']).fillna(0.8)
            
            # Add additional small transactions (2x more)
            existing_count = mask.sum()
            if existing_count > 0:
                additional_transactions = []
                base_transactions = df[mask].iloc[:existing_count]
                for _, row in base_transactions.iterrows():
                    # Create 2 additional small transactions per existing one
                    for _ in range(2):
                        new_row = row.copy()
                        new_row['bet_amount'] = np.random.uniform(STRUCTURING_BET_RANGE[0], STRUCTURING_BET_RANGE[1])
                        new_row['payout_amount'] = new_row['bet_amount'] * np.random.uniform(0.7, 1.2)
                        new_row['transaction_id'] = f"TXN_{len(df) + len(additional_transactions) + 1:08d}"
                        additional_transactions.append(new_row)
                
                if additional_transactions:
                    df = pd.concat([df, pd.DataFrame(additional_transactions)], ignore_index=True)
    
    # ANOMALY 2: Missing data windows - Remove data for Operator 5 on specific dates
    for day_offset in MISSING_DATA_DAY_OFFSETS:
        missing_date = START_DATE + timedelta(days=day_offset)
        mask = (df['operator_id'] == MISSING_DATA_OPERATOR) & \
               (pd.to_datetime(df['timestamp']).dt.date == missing_date.date())
        df = df[~mask]
    
    # ANOMALY 3: Abnormal payout ratios - Operator 7 has suspiciously high payouts
    mask_op7 = df['operator_id'] == ABNORMAL_PAYOUT_OPERATOR
    df.loc[mask_op7, 'payout_amount'] = df.loc[mask_op7, 'payout_amount'] * np.random.uniform(1.3, 1.8)
    
    return df


def inject_summary_anomalies(daily_summary_df: pd.DataFrame) -> pd.DataFrame:
    """
    Inject anomalies into daily summary data.
    
    Args:
        daily_summary_df: DataFrame with daily summary data
        
    Returns:
        DataFrame with anomalies injected
    """
    df = daily_summary_df.copy()
    
    # ANOMALY 4: Under-reported GGR - Operator 2 under-reports by 20-30%
    mask_op2 = df['operator_id'] == UNDER_REPORT_OPERATOR_1
    df.loc[mask_op2, 'GGR'] *= np.random.uniform(0.70, 0.80)
    df.loc[mask_op2, 'tax_due'] = df.loc[mask_op2, 'GGR'] * TAX_RATE
    
    # ANOMALY 5: Sudden revenue drops before remittance dates
    # Remittance typically due on 15th of each month
    for idx, row in df.iterrows():
        if row['operator_id'] == REVENUE_DROP_OPERATOR:
            current_date = pd.to_datetime(row['date'])
            remittance_date = current_date.replace(day=15)
            days_before_remittance = (remittance_date - current_date).days
            
            if 0 < days_before_remittance <= 3:
                # Sudden drop in reported revenue
                reduction = np.random.uniform(0.40, 0.60)
                df.loc[idx, 'GGR'] *= reduction
                df.loc[idx, 'total_bets'] *= reduction
                df.loc[idx, 'total_payouts'] *= reduction
                df.loc[idx, 'tax_due'] = df.loc[idx, 'GGR'] * TAX_RATE
    
    # ANOMALY 6: Additional under-reporting for Operator 6 (different pattern)
    mask_op6 = df['operator_id'] == UNDER_REPORT_OPERATOR_2
    op6_indices = df[mask_op6].index
    random_selection = np.random.random(len(op6_indices)) < 0.15
    selected_indices = op6_indices[random_selection]
    # Apply under-reporting
    df.loc[selected_indices, 'GGR'] *= np.random.uniform(0.65, 0.75)
    df.loc[selected_indices, 'tax_due'] = df.loc[selected_indices, 'GGR'] * TAX_RATE
    
    return df


def inject_anomalies(transactions_df: pd.DataFrame, daily_summary_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Inject all anomalies into both datasets.
    
    Args:
        transactions_df: DataFrame with transaction data
        daily_summary_df: DataFrame with daily summary data
        
    Returns:
        Tuple of (anomalized_transactions_df, anomalized_daily_summary_df)
    """
    transactions_with_anomalies = inject_transaction_anomalies(transactions_df)
    summary_with_anomalies = inject_summary_anomalies(daily_summary_df)
    
    return transactions_with_anomalies, summary_with_anomalies

