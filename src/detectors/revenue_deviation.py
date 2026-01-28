"""
Revenue Deviation Detector

Detects operators with GGR (Gross Gaming Revenue) that deviates significantly
from expected values using statistical analysis.

Detection Rule: |Actual GGR – Expected GGR| > Xσ → Flag
"""

import pandas as pd
import numpy as np
from typing import List, Dict

from ..config import REVENUE_DEVIATION_SIGMA_THRESHOLD


class RevenueDeviationDetector:
    """
    Detects revenue deviations using statistical analysis.
    
    Methodology:
    1. Calculate expected GGR for each operator based on historical mean
    2. Calculate standard deviation of GGR
    3. Flag days where |Actual GGR - Expected GGR| > threshold * σ
    
    This approach is explainable and auditable for regulatory purposes.
    """
    
    def __init__(self, sigma_threshold: float = REVENUE_DEVIATION_SIGMA_THRESHOLD):
        """
        Initialize the detector.
        
        Args:
            sigma_threshold: Number of standard deviations for flagging (default: 3.0)
        """
        self.sigma_threshold = sigma_threshold
    
    def detect(self, daily_summary_df: pd.DataFrame) -> List[Dict]:
        """
        Detect revenue deviations in daily summary data.
        
        Args:
            daily_summary_df: DataFrame with columns: operator_id, date, GGR
            
        Returns:
            List of alert dictionaries with detection results
        """
        alerts = []
        
        # Ensure date is datetime
        daily_summary_df = daily_summary_df.copy()
        daily_summary_df['date'] = pd.to_datetime(daily_summary_df['date'])
        
        # Calculate statistics for each operator
        for operator_id in daily_summary_df['operator_id'].unique():
            operator_data = daily_summary_df[
                daily_summary_df['operator_id'] == operator_id
            ].sort_values('date')
            
            if len(operator_data) < 7:  # Need at least a week of data
                continue
            
            # Calculate expected GGR (rolling mean of previous 30 days, or all if less)
            operator_data['expected_ggr'] = operator_data['GGR'].rolling(
                window=min(30, len(operator_data)),
                min_periods=7
            ).mean().shift(1)  # Use previous days to predict current
            
            # Calculate standard deviation
            operator_data['ggr_std'] = operator_data['GGR'].rolling(
                window=min(30, len(operator_data)),
                min_periods=7
            ).std().shift(1)
            
            # Calculate deviation in standard deviations
            operator_data['deviation_sigma'] = np.abs(
                (operator_data['GGR'] - operator_data['expected_ggr']) / 
                operator_data['ggr_std']
            ).replace([np.inf, -np.inf], np.nan)
            
            # Flag deviations exceeding threshold
            flagged = operator_data[
                (operator_data['deviation_sigma'] > self.sigma_threshold) &
                (operator_data['deviation_sigma'].notna())
            ]
            
            for _, row in flagged.iterrows():
                actual_ggr = row['GGR']
                expected_ggr = row['expected_ggr']
                deviation = actual_ggr - expected_ggr
                deviation_pct = (deviation / expected_ggr * 100) if expected_ggr > 0 else 0
                sigma_value = row['deviation_sigma']
                
                # Determine severity based on deviation magnitude
                if sigma_value > 4.0:
                    severity = "high"
                elif sigma_value > 3.5:
                    severity = "medium"
                else:
                    severity = "low"
                
                explanation = (
                    f"Revenue Deviation Detected: Operator {operator_id} reported GGR of "
                    f"${actual_ggr:,.2f} on {row['date'].strftime('%Y-%m-%d')}, which deviates "
                    f"by {sigma_value:.2f} standard deviations from the expected value of "
                    f"${expected_ggr:,.2f}. "
                    f"The deviation is ${abs(deviation):,.2f} ({abs(deviation_pct):.1f}% "
                    f"{'above' if deviation > 0 else 'below'} expected). "
                    f"Threshold: {self.sigma_threshold}σ. "
                    f"Statistical Method: Rolling 30-day mean and standard deviation."
                )
                
                alerts.append({
                    'operator_id': operator_id,
                    'alert_type': 'revenue_deviation',
                    'severity': severity,
                    'explanation': explanation,
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'actual_ggr': actual_ggr,
                    'expected_ggr': expected_ggr,
                    'deviation_sigma': sigma_value,
                })
        
        return alerts

