# NLA Data Dashboard - Streamlit Frontend

A Streamlit-based web application for visualizing and analyzing NLA operator compliance data.

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

Or if using a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Application

Make sure you have generated the datasets first by running:
```bash
python -m src.main
```

Then start the Streamlit app:
```bash
streamlit run frontend/app.py
```

The application will open in your default web browser at `http://localhost:8501`

### Auto-Reload Features

The app is configured to automatically reload when:
- **Code changes**: The app will automatically rerun when Python files are modified (configured in `.streamlit/config.toml`)
- **Data refresh**: Use the "🔄 Refresh Data" button in the sidebar to manually reload data files after regenerating datasets
- **Fast development**: Fast reruns are enabled for quicker development cycles

## Features

- **Overview Dashboard**: Key metrics and summary visualizations
- **Transactions Analysis**: Filter and analyze transaction data
- **Daily Summary**: View operator daily summaries and trends
- **Compliance Flags**: Monitor compliance flags by operator and severity
- **Anomaly Analysis**: Identify and visualize intentional anomalies in the data

## Dependencies

- streamlit: Web framework
- pandas: Data manipulation
- numpy: Numerical operations
- pyarrow: Parquet file support
- plotly: Interactive visualizations

