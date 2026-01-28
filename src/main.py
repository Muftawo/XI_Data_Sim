"""
Main entry point for synthetic data generation.
"""

import numpy as np
import random

from .config import RANDOM_SEED
from .generators import (
    generate_transactions,
    generate_daily_summary,
    generate_compliance_flags,
)
from .anomalies import inject_anomalies
from .detectors import generate_alerts
from .utils import export_datasets, print_anomaly_summary


def main():
    """Main function to generate synthetic datasets."""
    # Set random seed for reproducibility
    np.random.seed(RANDOM_SEED)
    random.seed(RANDOM_SEED)
    
    print("Generating synthetic datasets...")
    
    # Generate base datasets
    print("Generating transactions...")
    transactions_df = generate_transactions()
    print(f"Generated {len(transactions_df)} transactions")
    
    print("Generating daily operator summary...")
    daily_summary_df = generate_daily_summary(transactions_df)
    print(f"Generated {len(daily_summary_df)} daily summaries")
    
    print("Generating compliance flags...")
    compliance_flags_df = generate_compliance_flags()
    print(f"Generated {len(compliance_flags_df)} compliance flags")
    
    # Inject anomalies
    print("\nInjecting anomalies...")
    transactions_df, daily_summary_df = inject_anomalies(transactions_df, daily_summary_df)
    
    # Run detection algorithms
    print("\nRunning compliance detection algorithms...")
    alerts_df = generate_alerts(transactions_df, daily_summary_df)
    
    # Export datasets
    export_datasets(transactions_df, daily_summary_df, compliance_flags_df, alerts_df)
    
    # Print summary
    print_anomaly_summary(transactions_df, daily_summary_df, compliance_flags_df)
    
    # Print alerts summary
    if len(alerts_df) > 0:
        print("\n" + "="*70)
        print("DETECTION ALERTS SUMMARY")
        print("="*70)
        print(f"\nTotal Alerts Generated: {len(alerts_df)}")
        
        # Alerts by type
        alerts_by_type = alerts_df['alert_type'].value_counts()
        print("\nAlerts by Type:")
        for alert_type, count in alerts_by_type.items():
            print(f"  - {alert_type}: {count}")
        
        # Alerts by severity
        alerts_by_severity = alerts_df['severity'].value_counts()
        print("\nAlerts by Severity:")
        for severity, count in alerts_by_severity.items():
            print(f"  - {severity.upper()}: {count}")
        
        # Alerts by operator
        alerts_by_operator = alerts_df['operator_id'].value_counts()
        print("\nTop Operators with Alerts:")
        for operator_id, count in alerts_by_operator.head(10).items():
            print(f"  - {operator_id}: {count} alerts")
        
        print("\n" + "="*70)
    else:
        print("\nNo alerts generated - all operators appear compliant.")


if __name__ == "__main__":
    main()

