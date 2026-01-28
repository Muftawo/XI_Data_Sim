"""
Export utilities for generated datasets.
"""

import pandas as pd


def export_datasets(
    transactions_df: pd.DataFrame,
    daily_summary_df: pd.DataFrame,
    compliance_flags_df: pd.DataFrame,
    alerts_df: pd.DataFrame = None,
    output_dir: str = "."
) -> None:
    """
    Export datasets to CSV and Parquet formats.
    
    Args:
        transactions_df: DataFrame with transaction data
        daily_summary_df: DataFrame with daily summary data
        compliance_flags_df: DataFrame with compliance flags
        alerts_df: DataFrame with detection alerts (optional)
        output_dir: Directory to export files to
    """
    print("\nExporting datasets...")
    
    # Export to CSV
    transactions_df.to_csv(f"{output_dir}/transactions.csv", index=False)
    daily_summary_df.to_csv(f"{output_dir}/daily_operator_summary.csv", index=False)
    compliance_flags_df.to_csv(f"{output_dir}/compliance_flags.csv", index=False)
    
    print("✓ Exported transactions.csv")
    print("✓ Exported daily_operator_summary.csv")
    print("✓ Exported compliance_flags.csv")
    
    # Export alerts if provided
    if alerts_df is not None and len(alerts_df) > 0:
        alerts_df.to_csv(f"{output_dir}/alerts.csv", index=False)
        alerts_df.to_parquet(f"{output_dir}/alerts.parquet", index=False)
        print("✓ Exported alerts.csv")
        print("✓ Exported alerts.parquet")
    
    # Export to Parquet
    transactions_df.to_parquet(f"{output_dir}/transactions.parquet", index=False)
    daily_summary_df.to_parquet(f"{output_dir}/daily_operator_summary.parquet", index=False)
    compliance_flags_df.to_parquet(f"{output_dir}/compliance_flags.parquet", index=False)
    
    print("✓ Exported transactions.parquet")
    print("✓ Exported daily_operator_summary.parquet")
    print("✓ Exported compliance_flags.parquet")


def print_anomaly_summary(
    transactions_df: pd.DataFrame,
    daily_summary_df: pd.DataFrame,
    compliance_flags_df: pd.DataFrame
) -> None:
    """
    Print summary of intentional anomalies.
    
    Args:
        transactions_df: DataFrame with transaction data
        daily_summary_df: DataFrame with daily summary data
        compliance_flags_df: DataFrame with compliance flags
    """
    print("\n" + "="*70)
    print("INTENTIONAL ANOMALIES SUMMARY")
    print("="*70)
    print("\n1. UNDER-REPORTED GGR (OPR_002, OPR_006):")
    print("   - Operator 2: Consistently under-reports GGR by 20-30%")
    print("   - Operator 6: Sporadically under-reports GGR by 25-35%")
    print("\n2. STRUCTURING (OPR_003):")
    print("   - Creates 3x more transactions with small bet amounts (10-500)")
    print("   - Pattern occurs on first 3 days of each week")
    print("\n3. SUDDEN REVENUE DROPS (OPR_004):")
    print("   - Revenue drops 40-60% in days leading up to remittance dates (15th)")
    print("   - Accompanied by late remittance flags")
    print("\n4. ABNORMAL PAYOUT RATIOS (OPR_007):")
    print("   - Payout amounts are 30-80% higher than expected")
    print("   - Multiple odds_change flags generated")
    print("\n5. MISSING DATA WINDOWS (OPR_005):")
    print("   - Complete data gaps on days 15, 16, and 45")
    print("   - High severity data_gap flags generated")
    print("\n6. ADDITIONAL UNDER-REPORTING (OPR_006):")
    print("   - Random days with 25-35% GGR reduction")
    print("   - Creates inconsistency in reporting patterns")
    print("\n" + "="*70)
    
    print("\nDataset generation complete!")
    print(f"\nFiles created:")
    print(f"  - transactions.csv ({len(transactions_df):,} rows)")
    print(f"  - daily_operator_summary.csv ({len(daily_summary_df):,} rows)")
    print(f"  - compliance_flags.csv ({len(compliance_flags_df):,} rows)")
    print(f"\nParquet versions also created.")

