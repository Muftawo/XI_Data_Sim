"""
Configuration constants for synthetic data generation.
"""

from datetime import datetime, timedelta

# Random seed for reproducibility
RANDOM_SEED = 42

# Data generation parameters
NUM_OPERATORS = 10
NUM_PLAYERS = 5000
DAYS_BACK = 90  # Generate 90 days of data
START_DATE = datetime.now() - timedelta(days=DAYS_BACK)

# Operator and player IDs
OPERATOR_IDS = [f"OPR_{i:03d}" for i in range(1, NUM_OPERATORS + 1)]
PLAYER_IDS = [f"PLR_{i:06d}" for i in range(1, NUM_PLAYERS + 1)]

# Game types and channels
GAME_TYPES = ["Lotto", "Sports Betting", "Instant Win", "Keno", "Scratch Card", "Virtual Sports"]
CHANNELS = ["web", "mobile", "USSD"]

# Financial parameters
TAX_RATE = 0.15  # 15% tax rate
HOUSE_EDGE_MIN = 0.05
HOUSE_EDGE_MAX = 0.10

# Transaction parameters
BASE_TRANSACTIONS_WEEKDAY = 2000
BASE_TRANSACTIONS_WEEKEND = 3000
NORMAL_BET_RANGE = (50, 5000)
STRUCTURING_BET_RANGE = (10, 500)

# Anomaly configuration
STRUCTURING_OPERATOR = "OPR_003"
UNDER_REPORT_OPERATOR_1 = "OPR_002"
UNDER_REPORT_OPERATOR_2 = "OPR_006"
REVENUE_DROP_OPERATOR = "OPR_004"
ABNORMAL_PAYOUT_OPERATOR = "OPR_007"
MISSING_DATA_OPERATOR = "OPR_005"

# Missing data dates (relative to START_DATE)
MISSING_DATA_DAY_OFFSETS = [15, 16, 45]

# Detection parameters
REVENUE_DEVIATION_SIGMA_THRESHOLD = 3.0  # Flag if deviation > 3 standard deviations
PAYOUT_RATIO_MIN = 0.85  # Minimum approved RTP (Return to Player)
PAYOUT_RATIO_MAX = 0.95  # Maximum approved RTP
STRUCTURING_THRESHOLD_AMOUNT = 500  # Bet amount threshold for structuring detection
STRUCTURING_TIME_WINDOW_HOURS = 24  # Time window for structuring detection
STRUCTURING_MIN_TRANSACTIONS = 50  # Minimum transactions to flag structuring
REPORTING_DELAY_HOURS = 48  # Maximum allowed delay for daily summary reporting

