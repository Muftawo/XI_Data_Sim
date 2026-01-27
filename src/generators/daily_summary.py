"""
Generate daily operator summary data.
"""

import pandas as pd
from datetime import timedelta

from ..config import (
    OPERATOR_IDS,
    START_DATE,
    DAYS_BACK,
    TAX_RATE,
)


def generate_daily_summary(transactions_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate daily operator summary from transactions.
    
    Args:
        transactions_df: DataFrame containing transaction data
        
    Returns:
        DataFrame with daily operator summaries
    """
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
                    tax_paid = prev_tax_due * 0.925  # Usually paid (85-100% range, using average)
            
            daily_summaries.append({
                "operator_id": operator_id,
                "date": date_str,
                "total_bets": round(total_bets, 2),
                "total_payouts": round(total_payouts, 2),
                "GGR": round(ggr, 2),
                "tax_due": round(tax_due, 2),
                "tax_paid": round(tax_paid, 2)
            })

    return pd.DataFrame(daily_summaries)

