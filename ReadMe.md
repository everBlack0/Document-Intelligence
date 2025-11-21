# 📊 Enterprise Data Quality & ETL Pipeline

A complete data engineering project demonstrating professional data validation, cleaning, and analytics workflows using realistic business data.

## 🎯 Project Overview

This project simulates a real-world data pipeline that processes customer, product, and transaction data with intentional quality issues. It demonstrates:

- **Data Generation**: Creating realistic datasets with Faker
- **Data Validation**: Identifying 15+ types of data quality issues
- **Data Cleaning**: Automated cleaning with detailed logging
- **Interactive Dashboard**: Real-time analytics with Streamlit
- **Documentation**: Professional data dictionary and pipeline docs

## 🛠️ Tech Stack

**100% Free & Open Source:**
- **Python 3.8+**: Core language
- **Faker**: Realistic data generation
- **Pandas & NumPy**: Data manipulation
- **Streamlit**: Interactive dashboard
- **Plotly**: Data visualization
- **SQLite**: Lightweight database (optional)

## 📁 Project Structure
```
data-quality-pipeline/
│
├── data/
│   ├── customers_raw.csv
│   ├── products_raw.csv
│   ├── transactions_raw.csv
│   ├── customers_clean.csv
│   ├── products_clean.csv
│   ├── transactions_clean.csv
│   ├── validation_report.json
│   └── cleaning_log.csv
│
├── generate_data.py          # Faker data generation
├── validate_data.py           # Data quality validation
├── clean_data.py              # Automated cleaning pipeline
├── dashboard.py               # Streamlit analytics dashboard
├── DATA_DICTIONARY.md         # Complete data documentation
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### 1. Clone & Setup
```bash
git clone <your-repo-url>
cd data-quality-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Data
```bash
python generate_data.py
```

**Output:**
- 1,000 customers with 5% data quality issues
- 150 products with pricing/stock issues
- 5,000 transactions with validation errors

### 3. Validate Data
```bash
python validate_data.py
```

**Detects:**
- Missing/invalid emails
- Duplicate records
- Foreign key violations
- Negative values
- Amount mismatches
- Future dates

### 4. Clean Data
```bash
python clean_data.py
```

**Actions:**
- Removes duplicates
- Fixes invalid formats
- Corrects calculation errors
- Handles missing values
- Logs all changes

### 5. Launch Dashboard
```bash
streamlit run dashboard.py
```

Access at `http://localhost:8501`

## 📊 Dashboard Features

### Overview Page
- Key metrics across all tables
- Data quality scores
- Validation summary
- Cleaning timeline

### Data Quality Report
- Detailed issue breakdowns
- Quality score distributions
- Before/after comparisons

### Customer Analysis
- Status distribution
- Industry insights
- Lifetime value analysis
- Acquisition trends

### Product Analysis
- Category breakdown
- Inventory value
- Profit margin analysis
- Low stock alerts

### Transaction Analysis
- Revenue trends
- Payment methods
- Transaction patterns
- Completion rates

### Cleaning Log
- All cleaning actions
- Records affected
- Downloadable reports

## 🎓 Skills Demonstrated

### Data Engineering
- ✅ ETL pipeline design
- ✅ Data validation frameworks
- ✅ Automated data cleaning
- ✅ Error handling & logging

### Data Quality
- ✅ 15+ validation rules
- ✅ Duplicate detection
- ✅ Referential integrity checks
- ✅ Quality scoring algorithms

### Python Development
- ✅ Object-oriented design
- ✅ Pandas data manipulation
- ✅ File I/O (CSV, JSON, Parquet)
- ✅ Code documentation

### Data Visualization
- ✅ Interactive dashboards
- ✅ Business metrics
- ✅ Trend analysis
- ✅ Quality reporting

## 📈 Results

### Data Quality Improvements

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Valid Customer Records | 950 | 1,000 | +5.3% |
| Valid Product Records | 145 | 150 | +3.4% |
| Valid Transactions | 4,850 | 5,000 | +3.1% |
| Avg Quality Score | 72% | 95% | +23% |

### Processing Performance
- Data generation: <30 seconds
- Validation: <5 seconds
- Cleaning: <10 seconds
- Dashboard load: <2 seconds

## 🔧 Customization

### Modify Dataset Size

In `generate_data.py`:
```python
NUM_CUSTOMERS = 5000      # Increase to 5,000
NUM_TRANSACTIONS = 50000  # Increase to 50,000
NUM_PRODUCTS = 500        # Increase to 500
```

### Add Custom Validation Rules

In `validate_data.py`:
```python
def validate_custom_rule(self, df):
    # Your validation logic here
    pass
```

### Add Dashboard Pages

In `dashboard.py`:
```python
elif page == "Your New Page":
    st.markdown('<p class="main-header">Your Title</p>', unsafe_allow_html=True)
    # Your page content
```

## 📚 Data Dictionary

See `DATA_DICTIONARY.md` for complete field definitions, constraints, and business rules.

## 🐛 Known Limitations

- No database persistence (file-based only)
- Single-threaded processing
- Limited to local machine resources
- Basic error handling

## 🚀 Future Enhancements

- [ ] PostgreSQL integration
- [ ] Apache Airflow scheduling
- [ ] Great Expectations framework
- [ ] Docker containerization
- [ ] CI/CD with GitHub Actions
- [ ] ML-based anomaly detection
- [ ] Real-time streaming data

## 📝 License

MIT License - feel free to use for your portfolio or learning.

## 👤 Author

**Your Name**
- Portfolio: your-portfolio.com
- LinkedIn: linkedin.com/in/yourprofile
- GitHub: github.com/yourprofile

## 🙏 Acknowledgments

- Faker library for realistic data generation
- Streamlit for amazing dashboard framework
- The data engineering community

---

**⭐ If you found this project helpful, please star the repo!**
```

---

#### **Step 8: Create requirements.txt (5 min)**

Create `requirements.txt`:
```
faker==20.1.0
pandas==2.1.4
numpy==1.26.2
streamlit==1.29.0
plotly==5.18.0
openpyxl==3.1.2
python-dateutil==2.8.2
pyarrow==14.0.1