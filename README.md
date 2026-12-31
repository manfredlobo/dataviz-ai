# DataViz AI – Python Data Visualization App

Homework objective: extract tabular data from a file and generate visualizations.

## Features
- CSV and XLSX file upload, including Excel worksheet selection
- Data preview and column-level quality checks
- Row, column, missing value and duplicate counts
- Seven interactive chart types with selectable columns
- Optional duplicate and missing-row removal; CSV download

## Run in VS Code (Windows)
1. Extract the ZIP and open the DataViz_AI folder in VS Code.
2. Open Terminal > New Terminal. Execute:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
3. Open http://localhost:8501 if the browser does not open automatically.
4. Choose "Sample sales data" or upload your own CSV/XLSX.
5. Click Visualizations, select a chart type and choose axes.

## Files
- app.py: Streamlit interface and visualization logic
- ai_engine.py: file extraction, profiling and cleaning (no AI API calls)
- config.py: app settings
- requirements.txt: Python dependencies
- .gitignore: prevent committing environment files
- sample_sales.csv: fictional example data
- README.md: instructions

No .env or OpenAI API key is necessary. Python 3.11 is recommended.
To deploy: push project files to GitHub (not .venv), create an app in Streamlit Community Cloud with app.py as the entry point. Keep requirements.txt lowercase.

## Suggested homework demonstration
Open sample sales data, check the 24 rows and six columns, display a revenue-by-region bar chart, then a monthly revenue line chart. Upload another CSV or XLSX to show that the visualization adapts to a new dataset.
