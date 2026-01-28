"""
Transaction Structuring Detector

Detects patterns of transaction structuring where operators create many small
bets below reporting thresholds within a time window to avoid detection.

Detection Rule: Many small bets below threshold within time window → Flag
"""

import pandas as pd
import numpy as np
from datetime import timedelta
from typing import List, Dict

from ..config import (
    STRUCTURING_THRESHOLD_AMOUNT,
    STRUCTURING_TIME_WINDOW_HOURS,
    STRUCTURING_MIN_TRANSACTIONS,
)


class TransactionStructuringDetector:
    """
    Detects transaction structuring patterns.
    
    Methodology:
    1. Identify transactions below threshold amount
    2. Group by operator and time windows
    3. Flag operators with excessive small transactions in short time periods
    
    This detects potential money laundering or tax evasion patterns.
    """
    
    def __init__(
        self,
        threshold_amount: float = STRUCTURING_THRESHOLD_AMOUNT,
        time_window_hours: int = STRUCTURING_TIME_WINDOW_HOURS,
        min_transactions: int = STRUCTURING_MIN_TRANSACTIONS,
    ):
        """
        Initialize the detector.
        
        Args:
            threshold_amount: Bet amount threshold for structuring detection (default: 500)
            time_window_hours: Time window in hours for grouping (default: 24)
            min_transactions: Minimum transactions to flag (default: 50)
        """
        self.threshold_amount = threshold_amount
        self.time_window_hours = time_window_hours
        self.min_transactions = min_transactions
    
    def detect(self, transactions_df: pd.DataFrame) -> List[Dict]:
        """
        Detect transaction structuring patterns.
        
        Args:
            transactions_df: DataFrame with columns: operator_id, timestamp, bet_amount
            
        Returns:
            List of alert dictionaries with detection results
        """
        alerts = []
        
        # Ensure timestamp is datetime
        transactions_df = transactions_df.copy()
        transactions_df['timestamp'] = pd.to_datetime(transactions_df['timestamp'])
        
        # Filter transactions below threshold
        small_transactions = transactions_df[
            transactions_df['bet_amount'] < self.threshold_amount
        ].copy()
        
        if len(small_transactions) == 0:
            return alerts
        
        # Group by operator and time windows
        for operator_id in small_transactions['operator_id'].unique():
            operator_txns = small_transactions[
                small_transactions['operator_id'] == operator_id
            ].sort_values('timestamp')
            
            # Create time windows
            operator_txns['time_window'] = (
                operator_txns['timestamp'] - operator_txns['timestamp'].min()
            ) // pd.Timedelta(hours=self.time_window_hours)
            
            # Count transactions per window
            window_counts = operator_txns.groupby('time_window').agg({
                'transaction_id': 'count',
                'bet_amount': ['sum', 'mean'],
                'timestamp': ['min', 'max'],
            }).reset_index()
            
            window_counts.columns = [
                'time_window',
                'transaction_count',
                'total_bet_amount',
                'avg_bet_amount',
                'window_start',
                'window_end',
            ]
            
            # Flag windows with excessive small transactions
            flagged_windows = window_counts[
                window_counts['transaction_count'] >= self.min_transactions
            ]
            
            for _, window in flagged_windows.iterrows():
                # Calculate statistics
                window_txns = operator_txns[
                    operator_txns['time_window'] == window['time_window']
                ]
                
                total_bets = window['total_bet_amount']
                avg_bet = window['avg_bet_amount']
                count = window['transaction_count']
                window_start = window['window_start']
                window_end = window['window_end']
                
                # Determine severity based on transaction count and pattern
                if count >= self.min_transactions * 3:
                    severity = "high"
                elif count >= self.min_transactions * 2:
                    severity = "medium"
                else:
                    severity = "low"
                
                # Calculate percentage below threshold
                pct_below_threshold = (count / len(
                    transactions_df[
                        (transactions_df['operator_id'] == operator_id) &
                        (transactions_df['timestamp'] >= window_start) &
                        (transactions_df['timestamp'] <= window_end)
                    ]
                )) * 100 if len(transactions_df[
                    (transactions_df['operator_id'] == operator_id) &
                    (transactions_df['timestamp'] >= window_start) &
                    (transactions_df['timestamp'] <= window_end)
                ]) > 0 else 100
                
                explanation = (
                    f"Transaction Structuring Detected: Operator {operator_id} processed "
                    f"{count} transactions below the ${self.threshold_amount:.2f} threshold "
                    f"within a {self.time_window_hours}-hour window "
                    f"({window_start.strftime('%Y-%m-%d %H:%M')} to "
                    f"{window_end.strftime('%Y-%m-%d %H:%M')}). "
                    f"Total bet amount: ${total_bets:,.2f}, Average bet: ${avg_bet:.2f}. "
                    f"This represents {pct_below_threshold:.1f}% of all transactions in this window. "
                    f"Detection Parameters: Threshold=${self.threshold_amount:.2f}, "
                    f"Time Window={self.time_window_hours} hours, "
                    f"Minimum Transactions={self.min_transactions}. "
                    f"Regulatory Concern: Potential structuring to avoid reporting requirements."
                )
                
                alerts.append({
                    'operator_id': operator_id,
                    'alert_type': 'transaction_structuring',
                    'severity': severity,
                    'explanation': explanation,
                    'date': window_start.strftime('%Y-%m-%d'),
                    'transaction_count': count,
                    'total_bet_amount': total_bets,
                    'avg_bet_amount': avg_bet,
                    'window_start': window_start.isoformat(),
                    'window_end': window_end.isoformat(),
                })
        
        return alerts

