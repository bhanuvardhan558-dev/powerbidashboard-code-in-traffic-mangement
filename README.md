# Smart Traffic Management System — Data Analysis

> End-to-end SQL + Python analysis of a Smart Traffic Management dataset covering 100 sensor records across 10 Hyderabad junctions.

## 📁 Project Structure

```
smart_traffic_analysis/
├── README.md
├── requirements.txt
├── data/
│   └── traffic_management_dashboard_ready_100_records_one_datetime.xlsx
├── notebooks/
│   └── smart_traffic_analysis.ipynb
├── src/
│   ├── data_loader.py        # Load & transform dataset
│   ├── sql_analysis.py       # All 24 SQL queries
│   ├── eda.py                # EDA & statistical analysis
│   └── visualizations.py     # All 10 charts
├── outputs/
│   └── Smart_Traffic_Management_Report.html
└── main.py                   # Run full pipeline
```

## 📊 Dataset

| Property | Value |
|---|---|
| Records | 100 |
| Columns | 11 |
| Locations | 10 Hyderabad junctions |
| Sensors | 13 (SEN-001 to SEN-013) |
| Period | May – October 2025 |

## 🚀 Quick Start

```bash
git clone https://github.com/<your-username>/smart-traffic-analysis.git
cd smart-traffic-analysis
pip install -r requirements.txt

# Place your dataset in data/
# Run full analysis (EDA + SQL + charts)
python main.py

# Generate 9-page PDF report with dashboard
python generate_pdf_report.py
# Output: outputs/Smart_Traffic_Management_Report.pdf

# Custom data path
python generate_pdf_report.py --data path/to/your_file.xlsx --output outputs/my_report.pdf
```

## 📦 Requirements

- Python 3.8+
- pandas, numpy, matplotlib, seaborn, scipy, openpyxl

## 📌 Key Findings

- **Total vehicles recorded:** 22,995
- **Busiest junction:** Koti Crossroads (1,765 vehicles)
- **Most congested:** Charminar Junction (45.5% High congestion rate)
- **Ambulance risk zone:** Lakdikapul Junction (3 detections, 2 during High congestion)
- **Sensor needing maintenance:** SEN-013 (37.5% offline rate)
- **Speed ↔ Travel Time correlation:** r = -0.374 (p < 0.001)

## 📄 License

MIT License
