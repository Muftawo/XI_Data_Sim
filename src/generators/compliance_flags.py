"""
Generate compliance flags data.
"""

import pandas as pd
import numpy as np
from datetime import timedelta

from ..config import (
    START_DATE,
    OPERATOR_IDS,
    MISSING_DATA_DAY_OFFSETS,
    STRUCTURING_OPERATOR,
    UNDER_REPORT_OPERATOR_1,
    UNDER_REPORT_OPERATOR_2,
    REVENUE_DROP_OPERATOR,
    ABNORMAL_PAYOUT_OPERATOR,
    MISSING_DATA_OPERATOR,
)


def generate_compliance_flags() -> pd.DataFrame:
    """
    Generate compliance flags based on anomalies and normal compliance checks.
    
    Returns:
        DataFrame with compliance flags
    """
    compliance_flags = []

    # Flag 1: Late remittance for Operator 4 (related to revenue drop anomaly)
    for month_offset in range(3):
        flag_date = START_DATE + timedelta(days=15 + month_offset * 30)
        compliance_flags.append({
            "operator_id": REVENUE_DROP_OPERATOR,
            "flag_type": "late_remittance",
            "severity": "high",
            "detected_at": (flag_date + timedelta(days=2)).isoformat()
        })

    # Flag 2: Odds change for Operator 7 (abnormal payout ratios)
    for i in range(5):
        flag_date = START_DATE + timedelta(days=np.random.randint(10, 80))
        compliance_flags.append({
            "operator_id": ABNORMAL_PAYOUT_OPERATOR,
            "flag_type": "odds_change",
            "severity": "medium",
            "detected_at": flag_date.isoformat()
        })

    # Flag 3: Data gaps for Operator 5 (missing data windows)
    for day_offset in MISSING_DATA_DAY_OFFSETS:
        missing_date = START_DATE + timedelta(days=day_offset)
        compliance_flags.append({
            "operator_id": MISSING_DATA_OPERATOR,
            "flag_type": "data_gap",
            "severity": "high",
            "detected_at": (missing_date + timedelta(days=1)).isoformat()
        })

    # Flag 4: Late remittance for Operator 2 (under-reporting)
    for month_offset in range(2):
        flag_date = START_DATE + timedelta(days=18 + month_offset * 30)
        compliance_flags.append({
            "operator_id": UNDER_REPORT_OPERATOR_1,
            "flag_type": "late_remittance",
            "severity": "medium",
            "detected_at": flag_date.isoformat()
        })

    # Flag 5: Structuring detection for Operator 3
    for i in range(3):
        flag_date = START_DATE + timedelta(days=np.random.randint(5, 85))
        compliance_flags.append({
            "operator_id": STRUCTURING_OPERATOR,
            "flag_type": "odds_change",  # Using odds_change as proxy for structuring pattern detection
            "severity": "high",
            "detected_at": flag_date.isoformat()
        })

    # Flag 6: Data gap for Operator 6 (sporadic under-reporting)
    compliance_flags.append({
        "operator_id": UNDER_REPORT_OPERATOR_2,
        "flag_type": "data_gap",
        "severity": "medium",
        "detected_at": (START_DATE + timedelta(days=50)).isoformat()
    })

    # Flag 7: Additional odds change flags for various operators (normal compliance)
    normal_operators = [op for op in OPERATOR_IDS if op not in [
        STRUCTURING_OPERATOR,
        UNDER_REPORT_OPERATOR_1,
        UNDER_REPORT_OPERATOR_2,
        REVENUE_DROP_OPERATOR,
        ABNORMAL_PAYOUT_OPERATOR,
        MISSING_DATA_OPERATOR,
    ]]
    
    for operator_id in normal_operators:
        for i in range(2):
            flag_date = START_DATE + timedelta(days=np.random.randint(20, 70))
            compliance_flags.append({
                "operator_id": operator_id,
                "flag_type": "odds_change",
                "severity": "low",
                "detected_at": flag_date.isoformat()
            })

    return pd.DataFrame(compliance_flags)

