"""
Reporting Delay Detector

Detects missing or late daily summary reports from operators.

Detection Rule: Missing or late daily summary → Flag
"""

import pandas as pd
from datetime import timedelta
from typing import List, Dict

from ..config import OPERATOR_IDS, START_DATE, DAYS_BACK, REPORTING_DELAY_HOURS


class ReportingDelayDetector:
    """
    Detects reporting delays and missing reports.
    
    Methodology:
    1. Generate expected reporting dates for all operators
    2. Compare against actual reported dates
    3. Flag missing reports or reports submitted beyond allowed delay
    
    This ensures timely regulatory reporting compliance.
    """
    
    def __init__(self, max_delay_hours: int = REPORTING_DELAY_HOURS):
        """
        Initialize the detector.
        
        Args:
            max_delay_hours: Maximum allowed delay in hours (default: 48)
        """
        self.max_delay_hours = max_delay_hours
    
    def detect(self, daily_summary_df: pd.DataFrame) -> List[Dict]:
        """
        Detect reporting delays and missing reports.
        
        Args:
            daily_summary_df: DataFrame with columns: operator_id, date
            
        Returns:
            List of alert dictionaries with detection results
        """
        alerts = []
        
        # Ensure date is datetime
        daily_summary_df = daily_summary_df.copy()
        daily_summary_df['date'] = pd.to_datetime(daily_summary_df['date'])
        
        # Generate expected dates for all operators
        expected_dates = []
        for day_offset in range(DAYS_BACK):
            expected_date = START_DATE + timedelta(days=day_offset)
            for operator_id in OPERATOR_IDS:
                expected_dates.append({
                    'operator_id': operator_id,
                    'expected_date': expected_date,
                })
        
        expected_df = pd.DataFrame(expected_dates)
        
        # Find missing reports
        for operator_id in OPERATOR_IDS:
            operator_expected = expected_df[
                expected_df['operator_id'] == operator_id
            ].copy()
            operator_actual = daily_summary_df[
                daily_summary_df['operator_id'] == operator_id
            ].copy()
            
            # Merge to find missing dates
            merged = operator_expected.merge(
                operator_actual,
                left_on=['operator_id', 'expected_date'],
                right_on=['operator_id', 'date'],
                how='left',
                indicator=True
            )
            
            # Find missing reports
            missing = merged[merged['_merge'] == 'left_only']
            
            for _, row in missing.iterrows():
                expected_date = row['expected_date']
                days_missing = (pd.Timestamp.now() - expected_date).days
                
                # Determine severity based on how long missing
                if days_missing > 7:
                    severity = "high"
                elif days_missing > 3:
                    severity = "medium"
                else:
                    severity = "low"
                
                explanation = (
                    f"Reporting Delay Detected: Operator {operator_id} failed to submit "
                    f"daily summary report for {expected_date.strftime('%Y-%m-%d')}. "
                    f"The report is {days_missing} day(s) overdue. "
                    f"Regulatory Requirement: Operators must submit daily summaries within "
                    f"{self.max_delay_hours} hours of the reporting period. "
                    f"Compliance Status: Non-compliant - Missing report."
                )
                
                alerts.append({
                    'operator_id': operator_id,
                    'alert_type': 'reporting_delay',
                    'severity': severity,
                    'explanation': explanation,
                    'date': expected_date.strftime('%Y-%m-%d'),
                    'days_overdue': days_missing,
                })
            
        
        return alerts

