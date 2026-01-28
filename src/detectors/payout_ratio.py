"""
Payout Ratio Breach Detector

Detects operators with Return to Player (RTP) ratios outside approved regulatory ranges.

Detection Rule: If RTP outside approved range → Flag
"""

import pandas as pd
import numpy as np
from typing import List, Dict

from ..config import PAYOUT_RATIO_MIN, PAYOUT_RATIO_MAX


class PayoutRatioDetector:
    """
    Detects payout ratio (RTP) breaches.
    
    Methodology:
    1. Calculate RTP = (Total Payouts / Total Bets) for each operator-day
    2. Compare against approved regulatory range [MIN, MAX]
    3. Flag any RTP values outside the approved range
    
    This ensures compliance with regulatory RTP requirements.
    """
    
    def __init__(
        self,
        min_rtp: float = PAYOUT_RATIO_MIN,
        max_rtp: float = PAYOUT_RATIO_MAX
    ):
        """
        Initialize the detector.
        
        Args:
            min_rtp: Minimum approved RTP (default: 0.85)
            max_rtp: Maximum approved RTP (default: 0.95)
        """
        self.min_rtp = min_rtp
        self.max_rtp = max_rtp
    
    def detect(self, daily_summary_df: pd.DataFrame) -> List[Dict]:
        """
        Detect payout ratio breaches in daily summary data.
        
        Args:
            daily_summary_df: DataFrame with columns: operator_id, date, total_bets, total_payouts
            
        Returns:
            List of alert dictionaries with detection results
        """
        alerts = []
        
        # Ensure date is datetime
        daily_summary_df = daily_summary_df.copy()
        daily_summary_df['date'] = pd.to_datetime(daily_summary_df['date'])
        
        # Calculate RTP (Return to Player) ratio
        daily_summary_df['rtp'] = (
            daily_summary_df['total_payouts'] / daily_summary_df['total_bets']
        ).replace([np.inf, -np.inf], np.nan)
        
        # Flag RTP values outside approved range
        for _, row in daily_summary_df.iterrows():
            if pd.isna(row['rtp']):
                continue
            
            rtp = row['rtp']
            operator_id = row['operator_id']
            date = row['date']
            
            # Check if RTP is outside approved range
            if rtp < self.min_rtp or rtp > self.max_rtp:
                # Determine severity
                if rtp < self.min_rtp * 0.9 or rtp > self.max_rtp * 1.1:
                    severity = "high"
                elif rtp < self.min_rtp * 0.95 or rtp > self.max_rtp * 1.05:
                    severity = "medium"
                else:
                    severity = "low"
                
                # Determine breach type
                if rtp < self.min_rtp:
                    breach_type = "below minimum"
                    breach_amount = self.min_rtp - rtp
                    breach_pct = (breach_amount / self.min_rtp) * 100
                else:
                    breach_type = "above maximum"
                    breach_amount = rtp - self.max_rtp
                    breach_pct = (breach_amount / self.max_rtp) * 100
                
                explanation = (
                    f"Payout Ratio Breach Detected: Operator {operator_id} reported an RTP of "
                    f"{rtp:.4f} ({rtp*100:.2f}%) on {date.strftime('%Y-%m-%d')}, which is "
                    f"{breach_type} the approved regulatory range of "
                    f"{self.min_rtp:.4f}-{self.max_rtp:.4f} ({self.min_rtp*100:.1f}%-{self.max_rtp*100:.1f}%). "
                    f"The breach is {breach_amount:.4f} ({breach_pct:.2f}%) outside the "
                    f"{'minimum' if breach_type == 'below minimum' else 'maximum'} threshold. "
                    f"Calculation: RTP = Total Payouts (${row['total_payouts']:,.2f}) / "
                    f"Total Bets (${row['total_bets']:,.2f}). "
                    f"Regulatory Compliance: Operators must maintain RTP within approved range."
                )
                
                alerts.append({
                    'operator_id': operator_id,
                    'alert_type': 'payout_ratio_breach',
                    'severity': severity,
                    'explanation': explanation,
                    'date': date.strftime('%Y-%m-%d'),
                    'rtp': rtp,
                    'min_approved': self.min_rtp,
                    'max_approved': self.max_rtp,
                    'breach_type': breach_type,
                })
        
        return alerts

