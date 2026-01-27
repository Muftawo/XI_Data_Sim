"""
Generate synthetic transaction data.
"""

import pandas as pd
import numpy as np
import random
from datetime import timedelta

from ..config import (
    OPERATOR_IDS,
    PLAYER_IDS,
    GAME_TYPES,
    CHANNELS,
    START_DATE,
    DAYS_BACK,
    BASE_TRANSACTIONS_WEEKDAY,
    BASE_TRANSACTIONS_WEEKEND,
    NORMAL_BET_RANGE,
    STRUCTURING_BET_RANGE,
    STRUCTURING_OPERATOR,
    HOUSE_EDGE_MIN,
    HOUSE_EDGE_MAX,
)


def generate_transactions() -> pd.DataFrame:
    """
    Generate synthetic transaction data.
    
    Returns:
        DataFrame with transaction records
    """
    transactions = []
    transaction_id_counter = 1

    # Generate transactions for each day
    for day_offset in range(DAYS_BACK):
        current_date = START_DATE + timedelta(days=day_offset)
        
        # Normal transaction volume per day (varies by day of week)
        day_of_week = current_date.weekday()
        base_transactions = BASE_TRANSACTIONS_WEEKDAY if day_of_week < 5 else BASE_TRANSACTIONS_WEEKEND
        
        for operator_id in OPERATOR_IDS:
            # Vary transaction volume by operator
            operator_multiplier = np.random.uniform(0.5, 2.0)
            num_transactions = int(base_transactions * operator_multiplier)
            
            # Determine bet amount range (structuring anomaly handled in anomalies module)
            bet_amount_range = NORMAL_BET_RANGE
            
            for _ in range(num_transactions):
                player_id = random.choice(PLAYER_IDS)
                bet_amount = np.random.uniform(bet_amount_range[0], bet_amount_range[1])
                
                # Calculate payout (house edge ~5-10%)
                house_edge = np.random.uniform(HOUSE_EDGE_MIN, HOUSE_EDGE_MAX)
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

    return pd.DataFrame(transactions)

