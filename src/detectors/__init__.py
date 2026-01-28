"""
Detection logic modules for compliance monitoring.

Each detector implements explainable detection algorithms suitable for regulatory review.
"""

from .revenue_deviation import RevenueDeviationDetector
from .payout_ratio import PayoutRatioDetector
from .transaction_structuring import TransactionStructuringDetector
from .reporting_delay import ReportingDelayDetector
from .alerts_generator import generate_alerts

__all__ = [
    "RevenueDeviationDetector",
    "PayoutRatioDetector",
    "TransactionStructuringDetector",
    "ReportingDelayDetector",
    "generate_alerts",
]

