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
    
    # Export datasets
    export_datasets(transactions_df, daily_summary_df, compliance_flags_df)
    
    # Print summary
    print_anomaly_summary(transactions_df, daily_summary_df, compliance_flags_df)


if __name__ == "__main__":
    main()

