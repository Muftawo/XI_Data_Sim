"""
Streamlit frontend application for NLA data visualization and analysis.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import os

# Page configuration
st.set_page_config(
    page_title="NLA Data Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Get the project root directory (parent of frontend folder)
PROJECT_ROOT = Path(__file__).parent.parent

# Data file paths
TRANSACTIONS_PATH = PROJECT_ROOT / "transactions.parquet"
DAILY_SUMMARY_PATH = PROJECT_ROOT / "daily_operator_summary.parquet"
COMPLIANCE_FLAGS_PATH = PROJECT_ROOT / "compliance_flags.parquet"
ALERTS_PATH = PROJECT_ROOT / "alerts.parquet"


def _get_data_version() -> int:
    """
    Compute a version hash based on the modification times of the data files.

    Any time the parquet files on disk change, this hash changes. We use it as a
    cache key so the app automatically reloads fresh data when files are updated.
    """
    mtimes = []
    for path in [TRANSACTIONS_PATH, DAILY_SUMMARY_PATH, COMPLIANCE_FLAGS_PATH, ALERTS_PATH]:
        try:
            mtimes.append(path.stat().st_mtime)
        except FileNotFoundError:
            mtimes.append(0.0)
    return hash(tuple(mtimes))


@st.cache_data(show_spinner="Loading datasets...")
def load_data(_version: int):
    """
    Load all datasets with caching keyed on file modification times.

    When any of the parquet files changes on disk, `_get_data_version()` changes,
    which invalidates this cache and forces a reload.
    """
    try:
        transactions = pd.read_parquet(TRANSACTIONS_PATH)
        daily_summary = pd.read_parquet(DAILY_SUMMARY_PATH)
        compliance_flags = pd.read_parquet(COMPLIANCE_FLAGS_PATH)

        # Alerts file is optional (may not exist if no alerts generated)
        try:
            alerts = pd.read_parquet(ALERTS_PATH)
        except FileNotFoundError:
            alerts = pd.DataFrame()

        return transactions, daily_summary, compliance_flags, alerts
    except FileNotFoundError as e:
        st.error(f"Data file not found: {e}")
        st.info("Please run the data generation script first: `python -m src.main`")
        return None, None, None, None


def main():
    """Main application function."""
    st.title("📊 NLA Operator Compliance Dashboard")
    st.markdown("---")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")

    # Optional manual refresh button (in addition to automatic reload on file change)
    if st.sidebar.button(
        "🔄 Refresh Data",
        help="Force reload of data files (normally not needed, as the app auto-reloads when files change).",
    ):
        load_data.clear()  # Clear cache to force reload
        st.rerun()

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Select Page",
        ["Overview", "Transactions", "Daily Summary", "Compliance Flags", "Detection Alerts", "Anomaly Analysis"],
    )

    # Load data (cache is automatically invalidated when parquet files change)
    data_version = _get_data_version()
    transactions, daily_summary, compliance_flags, alerts = load_data(data_version)
    
    if transactions is None:
        st.stop()
    
    if page == "Overview":
        show_overview(transactions, daily_summary, compliance_flags, alerts)
    elif page == "Transactions":
        show_transactions(transactions)
    elif page == "Daily Summary":
        show_daily_summary(daily_summary)
    elif page == "Compliance Flags":
        show_compliance_flags(compliance_flags)
    elif page == "Detection Alerts":
        show_alerts(alerts)
    elif page == "Anomaly Analysis":
        show_anomaly_analysis(transactions, daily_summary, compliance_flags)


def show_overview(transactions, daily_summary, compliance_flags, alerts):
    """Display overview dashboard."""
    st.header("📈 Overview Dashboard")
    
    # Key metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Transactions", f"{len(transactions):,}")
    
    with col2:
        total_bets = transactions['bet_amount'].sum()
        st.metric("Total Bets", f"${total_bets:,.2f}")
    
    with col3:
        total_ggr = daily_summary['GGR'].sum()
        st.metric("Total GGR", f"${total_ggr:,.2f}")
    
    with col4:
        st.metric("Compliance Flags", len(compliance_flags))
    
    with col5:
        alert_count = len(alerts) if not alerts.empty else 0
        st.metric("Detection Alerts", alert_count)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("GGR by Operator")
        ggr_by_operator = daily_summary.groupby('operator_id')['GGR'].sum().sort_values(ascending=False)
        fig = px.bar(
            x=ggr_by_operator.index,
            y=ggr_by_operator.values,
            labels={'x': 'Operator ID', 'y': 'Total GGR ($)'},
            title="Total GGR by Operator"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if not alerts.empty:
            st.subheader("Detection Alerts by Type")
            alerts_by_type = alerts['alert_type'].value_counts()
            fig = px.pie(
                values=alerts_by_type.values,
                names=alerts_by_type.index,
                title="Detection Alerts Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.subheader("Compliance Flags by Type")
            flags_by_type = compliance_flags['flag_type'].value_counts()
            fig = px.pie(
                values=flags_by_type.values,
                names=flags_by_type.index,
                title="Compliance Flags Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Alerts summary if available
    if not alerts.empty:
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Alerts by Severity")
            alerts_by_severity = alerts['severity'].value_counts()
            fig = px.bar(
                x=alerts_by_severity.index,
                y=alerts_by_severity.values,
                labels={'x': 'Severity', 'y': 'Number of Alerts'},
                title="Alerts by Severity Level",
                color=alerts_by_severity.index,
                color_discrete_map={'high': 'red', 'medium': 'orange', 'low': 'yellow'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Alerts by Operator")
            alerts_by_operator = alerts['operator_id'].value_counts().head(10)
            fig = px.bar(
                x=alerts_by_operator.index,
                y=alerts_by_operator.values,
                labels={'x': 'Operator ID', 'y': 'Number of Alerts'},
                title="Top 10 Operators with Alerts"
            )
            st.plotly_chart(fig, use_container_width=True)


def show_transactions(transactions):
    """Display transactions analysis."""
    st.header("💳 Transactions Analysis")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        operators = st.multiselect(
            "Select Operators",
            options=sorted(transactions['operator_id'].unique()),
            default=sorted(transactions['operator_id'].unique())
        )
    
    with col2:
        game_types = st.multiselect(
            "Select Game Types",
            options=sorted(transactions['game_type'].unique()),
            default=sorted(transactions['game_type'].unique())
        )
    
    with col3:
        channels = st.multiselect(
            "Select Channels",
            options=sorted(transactions['channel'].unique()),
            default=sorted(transactions['channel'].unique())
        )
    
    # Filter data
    filtered = transactions[
        (transactions['operator_id'].isin(operators)) &
        (transactions['game_type'].isin(game_types)) &
        (transactions['channel'].isin(channels))
    ]
    
    st.metric("Filtered Transactions", len(filtered))
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Transactions Over Time")
        filtered['date'] = pd.to_datetime(filtered['timestamp']).dt.date
        daily_transactions = filtered.groupby('date').size()
        fig = px.line(
            x=daily_transactions.index,
            y=daily_transactions.values,
            labels={'x': 'Date', 'y': 'Number of Transactions'},
            title="Daily Transaction Volume"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Bet Amount Distribution")
        fig = px.histogram(
            filtered,
            x='bet_amount',
            nbins=50,
            labels={'bet_amount': 'Bet Amount ($)', 'count': 'Frequency'},
            title="Bet Amount Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Data table
    st.subheader("Transaction Data")
    st.dataframe(filtered.head(1000), use_container_width=True)


def show_daily_summary(daily_summary):
    """Display daily summary analysis."""
    st.header("📅 Daily Operator Summary")
    
    # Filters
    col1, col2 = st.columns(2)
    
    with col1:
        operators = st.multiselect(
            "Select Operators",
            options=sorted(daily_summary['operator_id'].unique()),
            default=sorted(daily_summary['operator_id'].unique()),
            key="daily_ops"
        )
    
    with col2:
        date_range = st.date_input(
            "Date Range",
            value=(
                pd.to_datetime(daily_summary['date']).min(),
                pd.to_datetime(daily_summary['date']).max()
            ),
            min_value=pd.to_datetime(daily_summary['date']).min(),
            max_value=pd.to_datetime(daily_summary['date']).max()
        )
    
    # Filter data
    filtered = daily_summary[
        (daily_summary['operator_id'].isin(operators)) &
        (pd.to_datetime(daily_summary['date']) >= pd.to_datetime(date_range[0])) &
        (pd.to_datetime(daily_summary['date']) <= pd.to_datetime(date_range[1]))
    ]
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("GGR Trend Over Time")
        filtered_sorted = filtered.sort_values('date')
        fig = px.line(
            filtered_sorted,
            x='date',
            y='GGR',
            color='operator_id',
            labels={'GGR': 'Gross Gaming Revenue ($)', 'date': 'Date'},
            title="GGR Trend by Operator"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Tax Due vs Tax Paid")
        fig = px.scatter(
            filtered,
            x='tax_due',
            y='tax_paid',
            color='operator_id',
            labels={'tax_due': 'Tax Due ($)', 'tax_paid': 'Tax Paid ($)'},
            title="Tax Compliance"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total GGR", f"${filtered['GGR'].sum():,.2f}")
    
    with col2:
        st.metric("Total Tax Due", f"${filtered['tax_due'].sum():,.2f}")
    
    with col3:
        st.metric("Total Tax Paid", f"${filtered['tax_paid'].sum():,.2f}")
    
    # Data table
    st.subheader("Daily Summary Data")
    st.dataframe(filtered, use_container_width=True)


def show_compliance_flags(compliance_flags):
    """Display compliance flags analysis."""
    st.header("🚩 Compliance Flags")
    
    # Filters
    col1, col2 = st.columns(2)
    
    with col1:
        operators = st.multiselect(
            "Select Operators",
            options=sorted(compliance_flags['operator_id'].unique()),
            default=sorted(compliance_flags['operator_id'].unique()),
            key="flags_ops"
        )
    
    with col2:
        severities = st.multiselect(
            "Select Severity",
            options=sorted(compliance_flags['severity'].unique()),
            default=sorted(compliance_flags['severity'].unique())
        )
    
    # Filter data
    filtered = compliance_flags[
        (compliance_flags['operator_id'].isin(operators)) &
        (compliance_flags['severity'].isin(severities))
    ]
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Flags by Operator")
        flags_by_operator = filtered['operator_id'].value_counts()
        fig = px.bar(
            x=flags_by_operator.index,
            y=flags_by_operator.values,
            labels={'x': 'Operator ID', 'y': 'Number of Flags'},
            title="Compliance Flags by Operator"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Flags by Severity")
        flags_by_severity = filtered['severity'].value_counts()
        fig = px.pie(
            values=flags_by_severity.values,
            names=flags_by_severity.index,
            title="Flags by Severity Level"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Data table
    st.subheader("Compliance Flags Data")
    st.dataframe(filtered, use_container_width=True)


def show_alerts(alerts):
    """Display detection alerts analysis."""
    st.header("🚨 Detection Alerts")
    
    if alerts.empty:
        st.info("No alerts generated. All operators appear compliant.")
        return
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        operators = st.multiselect(
            "Select Operators",
            options=sorted(alerts['operator_id'].unique()),
            default=sorted(alerts['operator_id'].unique()),
            key="alerts_ops"
        )
    
    with col2:
        alert_types = st.multiselect(
            "Select Alert Types",
            options=sorted(alerts['alert_type'].unique()),
            default=sorted(alerts['alert_type'].unique()),
            key="alerts_types"
        )
    
    with col3:
        severities = st.multiselect(
            "Select Severity",
            options=sorted(alerts['severity'].unique()),
            default=sorted(alerts['severity'].unique()),
            key="alerts_severity"
        )
    
    # Filter data
    filtered = alerts[
        (alerts['operator_id'].isin(operators)) &
        (alerts['alert_type'].isin(alert_types)) &
        (alerts['severity'].isin(severities))
    ]
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Alerts", len(filtered))
    
    with col2:
        high_severity = len(filtered[filtered['severity'] == 'high'])
        st.metric("High Severity", high_severity, delta=None)
    
    with col3:
        medium_severity = len(filtered[filtered['severity'] == 'medium'])
        st.metric("Medium Severity", medium_severity, delta=None)
    
    with col4:
        low_severity = len(filtered[filtered['severity'] == 'low'])
        st.metric("Low Severity", low_severity, delta=None)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Alerts by Type")
        alerts_by_type = filtered['alert_type'].value_counts()
        fig = px.bar(
            x=alerts_by_type.index,
            y=alerts_by_type.values,
            labels={'x': 'Alert Type', 'y': 'Number of Alerts'},
            title="Alerts Distribution by Type"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Alerts by Operator")
        alerts_by_operator = filtered['operator_id'].value_counts()
        fig = px.bar(
            x=alerts_by_operator.index,
            y=alerts_by_operator.values,
            labels={'x': 'Operator ID', 'y': 'Number of Alerts'},
            title="Alerts by Operator"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Severity breakdown
    st.subheader("Severity Breakdown")
    col1, col2 = st.columns(2)
    
    with col1:
        severity_by_type = pd.crosstab(filtered['alert_type'], filtered['severity'])
        fig = px.bar(
            severity_by_type,
            barmode='group',
            labels={'value': 'Number of Alerts', 'alert_type': 'Alert Type'},
            title="Severity Distribution by Alert Type"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        severity_pie = filtered['severity'].value_counts()
        fig = px.pie(
            values=severity_pie.values,
            names=severity_pie.index,
            title="Overall Severity Distribution",
            color=severity_pie.index,
            color_discrete_map={'high': 'red', 'medium': 'orange', 'low': 'yellow'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Detailed alerts table with explanations
    st.markdown("---")
    st.subheader("Detailed Alerts")
    
    # Expandable explanation view
    for idx, alert in filtered.iterrows():
        with st.expander(f"🔔 {alert['alert_id']} - {alert['operator_id']} - {alert['alert_type']} ({alert['severity'].upper()})"):
            st.write("**Explanation:**")
            st.write(alert['explanation'])
            
            # Show additional fields if available
            additional_fields = {k: v for k, v in alert.items() 
                               if k not in ['alert_id', 'operator_id', 'alert_type', 'severity', 'explanation', 'detected_at']}
            if additional_fields:
                st.write("**Additional Details:**")
                for key, value in additional_fields.items():
                    if pd.notna(value):
                        st.write(f"- **{key.replace('_', ' ').title()}**: {value}")
    
    # Full data table
    st.subheader("All Alerts Data")
    st.dataframe(filtered, use_container_width=True)


def show_anomaly_analysis(transactions, daily_summary, compliance_flags):
    """Display anomaly analysis."""
    st.header("🔍 Anomaly Analysis")
    
    st.subheader("Anomaly Operators")
    st.info("""
    The following operators have intentional anomalies injected:
    - **OPR_002**: Consistently under-reports GGR by 20-30%
    - **OPR_003**: Structuring - 3x more small transactions on first 3 days of week
    - **OPR_004**: Sudden revenue drops before remittance dates
    - **OPR_005**: Missing data windows on specific dates
    - **OPR_006**: Sporadically under-reports GGR by 25-35%
    - **OPR_007**: Abnormal payout ratios (30-80% higher than expected)
    """)
    
    # Anomaly detection visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("GGR Reporting Anomalies")
        # Compare reported GGR vs expected
        anomaly_ops = ['OPR_002', 'OPR_006']
        anomaly_data = daily_summary[daily_summary['operator_id'].isin(anomaly_ops)]
        
        if not anomaly_data.empty:
            fig = px.line(
                anomaly_data,
                x='date',
                y='GGR',
                color='operator_id',
                labels={'GGR': 'Reported GGR ($)', 'date': 'Date'},
                title="Under-reporting Anomalies (OPR_002, OPR_006)"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Transaction Volume Anomalies")
        # Structuring pattern for OPR_003
        op3_transactions = transactions[transactions['operator_id'] == 'OPR_003']
        if not op3_transactions.empty:
            op3_transactions['date'] = pd.to_datetime(op3_transactions['timestamp']).dt.date
            op3_transactions['day_of_week'] = pd.to_datetime(op3_transactions['timestamp']).dt.dayofweek
            daily_volume = op3_transactions.groupby(['date', 'day_of_week']).size().reset_index(name='count')
            
            fig = px.bar(
                daily_volume,
                x='date',
                y='count',
                color='day_of_week',
                labels={'count': 'Transaction Count', 'date': 'Date'},
                title="Structuring Pattern - OPR_003 (Higher volume on days 0-2)"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Compliance flags for anomaly operators
    st.subheader("Compliance Flags for Anomaly Operators")
    anomaly_operator_flags = compliance_flags[
        compliance_flags['operator_id'].isin(['OPR_002', 'OPR_003', 'OPR_004', 'OPR_005', 'OPR_006', 'OPR_007'])
    ]
    st.dataframe(anomaly_operator_flags, use_container_width=True)


if __name__ == "__main__":
    main()

