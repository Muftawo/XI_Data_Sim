"""
Alerts Generator

Combines all detection modules to generate a comprehensive alerts table.
"""

import pandas as pd
from typing import Tuple

from .revenue_deviation import RevenueDeviationDetector
from .payout_ratio import PayoutRatioDetector
from .transaction_structuring import TransactionStructuringDetector
from .reporting_delay import ReportingDelayDetector


def generate_alerts(
    transactions_df: pd.DataFrame,
    daily_summary_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Generate alerts table by running all detection modules.
    
    Args:
        transactions_df: DataFrame with transaction data
        daily_summary_df: DataFrame with daily operator summary data
        
    Returns:
        DataFrame with alerts table containing:
        - alert_id: Unique identifier for each alert
        - operator_id: Operator identifier
        - alert_type: Type of alert (revenue_deviation, payout_ratio_breach, etc.)
        - severity: Alert severity (low, medium, high)
        - explanation: Detailed explanation of the alert (regulatory-friendly)
    """
    all_alerts = []
    
    # Initialize detectors
    revenue_detector = RevenueDeviationDetector()
    payout_detector = PayoutRatioDetector()
    structuring_detector = TransactionStructuringDetector()
    delay_detector = ReportingDelayDetector()
    
    # Run all detectors
    print("Running detection algorithms...")
    
    print("  - Revenue Deviation Detector...")
    revenue_alerts = revenue_detector.detect(daily_summary_df)
    all_alerts.extend(revenue_alerts)
    
    print("  - Payout Ratio Breach Detector...")
    payout_alerts = payout_detector.detect(daily_summary_df)
    all_alerts.extend(payout_alerts)
    
    print("  - Transaction Structuring Detector...")
    structuring_alerts = structuring_detector.detect(transactions_df)
    all_alerts.extend(structuring_alerts)
    
    print("  - Reporting Delay Detector...")
    delay_alerts = delay_detector.detect(daily_summary_df)
    all_alerts.extend(delay_alerts)
    
    # Create alerts DataFrame
    if len(all_alerts) == 0:
        # Return empty DataFrame with correct schema
        alerts_df = pd.DataFrame(columns=[
            'alert_id',
            'operator_id',
            'alert_type',
            'severity',
            'explanation',
            'detected_at',
        ])
    else:
        # Add alert_id and detected_at timestamp
        for i, alert in enumerate(all_alerts, start=1):
            alert['alert_id'] = f"ALT_{i:06d}"
            alert['detected_at'] = pd.Timestamp.now().isoformat()
        
        # Convert to DataFrame
        alerts_df = pd.DataFrame(all_alerts)
        
        # Ensure required columns are present
        required_columns = [
            'alert_id',
            'operator_id',
            'alert_type',
            'severity',
            'explanation',
            'detected_at',
        ]
        
        # Reorder columns, putting required ones first
        existing_columns = [col for col in required_columns if col in alerts_df.columns]
        other_columns = [col for col in alerts_df.columns if col not in required_columns]
        alerts_df = alerts_df[existing_columns + other_columns]
    
    print(f"Generated {len(alerts_df)} alerts")
    
    return alerts_df

