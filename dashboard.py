import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="Data Quality Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .issue-card {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
    }
    </style>
""", unsafe_allow_html=True)

# Load data function with caching
@st.cache_data
def load_data():
    customers_raw = pd.read_csv('data/customers_raw.csv', parse_dates=['customer_since'])
    customers_clean = pd.read_csv('data/customers_clean.csv', parse_dates=['customer_since'])
    products_raw = pd.read_csv('data/products_raw.csv')
    products_clean = pd.read_csv('data/products_clean.csv')
    transactions_raw = pd.read_csv('data/transactions_raw.csv', parse_dates=['transaction_date'])
    transactions_clean = pd.read_csv('data/transactions_clean.csv', parse_dates=['transaction_date'])
    
    with open('data/validation_report.json', 'r') as f:
        validation_report = json.load(f)
    
    cleaning_log = pd.read_csv('data/cleaning_log.csv', parse_dates=['timestamp'])
    
    return {
        'customers_raw': customers_raw,
        'customers_clean': customers_clean,
        'products_raw': products_raw,
        'products_clean': products_clean,
        'transactions_raw': transactions_raw,
        'transactions_clean': transactions_clean,
        'validation_report': validation_report,
        'cleaning_log': cleaning_log
    }

# Load all data
data = load_data()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["Overview", "Data Quality Report", "Customer Analysis", "Product Analysis", "Transaction Analysis", "Cleaning Log"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### About")
st.sidebar.info(
    "**Data Quality & ETL Pipeline**\n\n"
    "A comprehensive data validation and cleaning system "
    "demonstrating real-world data engineering practices.\n\n"
    "**Tech Stack:**\n"
    "- Python, Pandas, Faker\n"
    "- Streamlit, Plotly\n"
    "- Data validation & cleaning"
)

# ==========================================
# PAGE: OVERVIEW
# ==========================================

if page == "Overview":
    st.markdown('<p class="main-header">📊 Data Pipeline Overview</p>', unsafe_allow_html=True)
    st.markdown("Complete ETL pipeline with validation, cleaning, and analytics")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Customers",
            value=f"{len(data['customers_clean']):,}",
            delta=f"{len(data['customers_clean']) - len(data['customers_raw'])} cleaned"
        )
    
    with col2:
        st.metric(
            label="Total Products",
            value=f"{len(data['products_clean']):,}",
            delta=f"{len(data['products_clean']) - len(data['products_raw'])} cleaned"
        )
    
    with col3:
        st.metric(
            label="Total Transactions",
            value=f"{len(data['transactions_clean']):,}",
            delta=f"{len(data['transactions_clean']) - len(data['transactions_raw'])} cleaned"
        )
    
    with col4:
        total_revenue = data['transactions_clean']['total_amount'].sum()
        st.metric(
            label="Total Revenue",
            value=f"${total_revenue:,.2f}"
        )
    
    st.markdown("---")
    
    # Data quality scores
    st.subheader("📈 Data Quality Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        customer_quality = (len(data['customers_clean']) / len(data['customers_raw'])) * 100
        st.metric("Customer Data Quality", f"{customer_quality:.1f}%")
    
    with col2:
        product_quality = (len(data['products_clean']) / len(data['products_raw'])) * 100
        st.metric("Product Data Quality", f"{product_quality:.1f}%")
    
    with col3:
        transaction_quality = (len(data['transactions_clean']) / len(data['transactions_raw'])) * 100
        st.metric("Transaction Data Quality", f"{transaction_quality:.1f}%")
    
    st.markdown("---")
    
    # Validation summary
    st.subheader("🔍 Validation Summary")
    
    validation = data['validation_report']['summary']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Customers**")
        st.write(f"Total Issues: {validation['customers']['total_issues']}")
        for issue, count in validation['customers']['issue_types'].items():
            st.write(f"- {issue}: {count}")
    
    with col2:
        st.markdown("**Products**")
        st.write(f"Total Issues: {validation['products']['total_issues']}")
        for issue, count in validation['products']['issue_types'].items():
            st.write(f"- {issue}: {count}")
    
    with col3:
        st.markdown("**Transactions**")
        st.write(f"Total Issues: {validation['transactions']['total_issues']}")
        for issue, count in validation['transactions']['issue_types'].items():
            st.write(f"- {issue}: {count}")
    
    st.markdown("---")
    
    # Cleaning actions timeline
    st.subheader("🧹 Cleaning Actions Over Time")
    
    cleaning_timeline = data['cleaning_log'].groupby('table')['records_affected'].sum().reset_index()
    
    fig = px.bar(
        cleaning_timeline,
        x='table',
        y='records_affected',
        title='Records Cleaned by Table',
        labels={'records_affected': 'Records Cleaned', 'table': 'Table'},
        color='table'
    )
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PAGE: DATA QUALITY REPORT
# ==========================================

elif page == "Data Quality Report":
    st.markdown('<p class="main-header">🔍 Data Quality Report</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Customers", "Products", "Transactions"])
    
    # CUSTOMERS TAB
    with tab1:
        st.subheader("Customer Data Quality")
        
        validation_issues = data['validation_report']['details']['customers']
        
        if validation_issues:
            st.warning(f"Found {len(validation_issues)} records with issues")
            
            # Convert to DataFrame for display
            issues_list = []
            for record in validation_issues:
                for issue in record['issues']:
                    issues_list.append({
                        'Customer ID': record['customer_id'],
                        'Issue': issue
                    })
            
            issues_df = pd.DataFrame(issues_list)
            st.dataframe(issues_df, use_container_width=True)
            
            # Issue breakdown
            issue_counts = issues_df['Issue'].str.split(':').str[0].value_counts()
            
            fig = px.pie(
                values=issue_counts.values,
                names=issue_counts.index,
                title='Customer Issues Breakdown'
            )
            st.plotly_chart(fig)
        else:
            st.success("No data quality issues found!")
        
        # Quality score distribution
        st.subheader("Quality Score Distribution")
        
        fig = px.histogram(
            data['customers_clean'],
            x='data_quality_score',
            nbins=20,
            title='Customer Data Quality Scores',
            labels={'data_quality_score': 'Quality Score', 'count': 'Number of Customers'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Show sample of cleaned data
        st.subheader("Sample Cleaned Data")
        st.dataframe(data['customers_clean'].head(10), use_container_width=True)
    
    # PRODUCTS TAB
    with tab2:
        st.subheader("Product Data Quality")
        
        validation_issues = data['validation_report']['details']['products']
        
        if validation_issues:
            st.warning(f"Found {len(validation_issues)} records with issues")
            
            issues_list = []
            for record in validation_issues:
                for issue in record['issues']:
                    issues_list.append({
                        'Product ID': record['product_id'],
                        'Issue': issue
                    })
            
            issues_df = pd.DataFrame(issues_list)
            st.dataframe(issues_df, use_container_width=True)
            
            # Issue breakdown
            issue_counts = issues_df['Issue'].str.split(':').str[0].value_counts()
            
            fig = px.pie(
                values=issue_counts.values,
                names=issue_counts.index,
                title='Product Issues Breakdown'
            )
            st.plotly_chart(fig)
        else:
            st.success("No data quality issues found!")
        
        # Price vs Cost analysis
        st.subheader("Price vs Cost Analysis")
        
        fig = px.scatter(
            data['products_clean'],
            x='cost',
            y='price',
            color='category',
            title='Product Pricing Analysis',
            labels={'cost': 'Cost Price', 'price': 'Selling Price'}
        )
        fig.add_trace(go.Scatter(
            x=[0, data['products_clean']['cost'].max()],
            y=[0, data['products_clean']['cost'].max()],
            mode='lines',
            name='Break-even line',
            line=dict(dash='dash', color='red')
        ))
        st.plotly_chart(fig, use_container_width=True)
    
    # TRANSACTIONS TAB
    with tab3:
        st.subheader("Transaction Data Quality")
        
        validation_issues = data['validation_report']['details']['transactions']
        
        if validation_issues:
            st.warning(f"Found {len(validation_issues)} records with issues")
            
            issues_list = []
            for record in validation_issues[:100]:  # Limit display
                for issue in record['issues']:
                    issues_list.append({
                        'Transaction ID': record['transaction_id'],
                        'Issue': issue
                    })
            
            issues_df = pd.DataFrame(issues_list)
            st.dataframe(issues_df, use_container_width=True)
            
            if len(validation_issues) > 100:
                st.info(f"Showing first 100 of {len(validation_issues)} issues")
        else:
            st.success("No data quality issues found!")

# ==========================================
# PAGE: CUSTOMER ANALYSIS
# ==========================================

elif page == "Customer Analysis":
    st.markdown('<p class="main-header">👥 Customer Analysis</p>', unsafe_allow_html=True)
    
    df = data['customers_clean']
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Customers", f"{len(df):,}")
    
    with col2:
        active_customers = len(df[df['status'] == 'Active'])
        st.metric("Active Customers", f"{active_customers:,}")
    
    with col3:
        avg_lifetime_value = df['lifetime_value'].mean()
        st.metric("Avg Lifetime Value", f"${avg_lifetime_value:,.2f}")
    
    with col4:
        avg_quality = df['data_quality_score'].mean()
        st.metric("Avg Quality Score", f"{avg_quality:.1f}")
    
    st.markdown("---")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = df['status'].value_counts()
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title='Customer Status Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Industry distribution
        industry_counts = df['industry'].value_counts().head(10)
        fig = px.bar(
            x=industry_counts.values,
            y=industry_counts.index,
            orientation='h',
            title='Top 10 Industries',
            labels={'x': 'Number of Customers', 'y': 'Industry'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Customer acquisition over time
    st.subheader("Customer Acquisition Over Time")
    
    df_sorted = df.sort_values('customer_since')
    df_sorted['cumulative_customers'] = range(1, len(df_sorted) + 1)
    
    fig = px.line(
        df_sorted,
        x='customer_since',
        y='cumulative_customers',
        title='Cumulative Customer Growth',
        labels={'customer_since': 'Date', 'cumulative_customers': 'Total Customers'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Lifetime value by industry
    st.subheader("Lifetime Value by Industry")
    
    ltv_by_industry = df.groupby('industry')['lifetime_value'].agg(['mean', 'sum', 'count']).reset_index()
    ltv_by_industry.columns = ['Industry', 'Avg LTV', 'Total LTV', 'Customer Count']
    ltv_by_industry = ltv_by_industry.sort_values('Total LTV', ascending=False).head(10)
    
    fig = px.bar(
        ltv_by_industry,
        x='Industry',
        y='Total LTV',
        title='Top 10 Industries by Total Lifetime Value',
        labels={'Total LTV': 'Total Lifetime Value ($)'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Data table
    st.subheader("Customer Data")
    st.dataframe(df, use_container_width=True)

# ==========================================
# PAGE: PRODUCT ANALYSIS
# ==========================================

elif page == "Product Analysis":
    st.markdown('<p class="main-header">📦 Product Analysis</p>', unsafe_allow_html=True)
    
    df = data['products_clean']
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Products", f"{len(df):,}")
    
    with col2:
        total_inventory_value = (df['price'] * df['stock_quantity']).sum()
        st.metric("Inventory Value", f"${total_inventory_value:,.2f}")
    
    with col3:
        avg_price = df['price'].mean()
        st.metric("Avg Price", f"${avg_price:,.2f}")
    
    with col4:
        avg_margin = ((df['price'] - df['cost']) / df['price'] * 100).mean()
        st.metric("Avg Margin", f"{avg_margin:.1f}%")
    
    st.markdown("---")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Category distribution
        category_counts = df['category'].value_counts()
        fig = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title='Product Category Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Stock levels by category
        stock_by_category = df.groupby('category')['stock_quantity'].sum().sort_values(ascending=False)
        fig = px.bar(
            x=stock_by_category.values,
            y=stock_by_category.index,
            orientation='h',
            title='Total Stock by Category',
            labels={'x': 'Total Stock', 'y': 'Category'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Price distribution
    st.subheader("Price Distribution")
    
    fig = px.histogram(
        df,
        x='price',
        nbins=50,
        title='Product Price Distribution',
        labels={'price': 'Price ($)', 'count': 'Number of Products'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Profit margin analysis
    st.subheader("Profit Margin by Category")
    
    df['margin_percent'] = ((df['price'] - df['cost']) / df['price'] * 100)
    margin_by_category = df.groupby('category')['margin_percent'].mean().sort_values(ascending=False)
    
    fig = px.bar(
        x=margin_by_category.values,
        y=margin_by_category.index,
        orientation='h',
        title='Average Profit Margin by Category',
        labels={'x': 'Margin (%)', 'y': 'Category'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Low stock alert
    st.subheader("⚠️ Low Stock Alert")
    
    low_stock = df[df['stock_quantity'] < 50].sort_values('stock_quantity')
    if not low_stock.empty:
        st.warning(f"{len(low_stock)} products with low stock")
        st.dataframe(low_stock[['product_id', 'product_name', 'category', 'stock_quantity', 'price']], use_container_width=True)
    else:
        st.success("All products have adequate stock levels")

# ==========================================
# PAGE: TRANSACTION ANALYSIS
# ==========================================

elif page == "Transaction Analysis":
    st.markdown('<p class="main-header">💳 Transaction Analysis</p>', unsafe_allow_html=True)
    
    df = data['transactions_clean']
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transactions", f"{len(df):,}")
    
    with col2:
        total_revenue = df['total_amount'].sum()
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    
    with col3:
        avg_transaction = df['total_amount'].mean()
        st.metric("Avg Transaction", f"${avg_transaction:,.2f}")
    
    with col4:
        completed_rate = (len(df[df['status'] == 'Completed']) / len(df) * 100)
        st.metric("Completion Rate", f"{completed_rate:.1f}%")
    
    st.markdown("---")
    
    # Revenue over time
    st.subheader("Revenue Over Time")
    
    df['transaction_month'] = df['transaction_date'].dt.to_period('M').astype(str)
    revenue_by_month = df.groupby('transaction_month')['total_amount'].sum().reset_index()
    
    fig = px.line(
        revenue_by_month,
        x='transaction_month',
        y='total_amount',
        title='Monthly Revenue',
        labels={'transaction_month': 'Month', 'total_amount': 'Revenue ($)'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Status distribution
        status_counts = df['status'].value_counts()
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title='Transaction Status Distribution'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Payment methods
        payment_counts = df['payment_method'].value_counts()
        fig = px.bar(
            x=payment_counts.values,
            y=payment_counts.index,
            orientation='h',
            title='Payment Methods',
            labels={'x': 'Count', 'y': 'Payment Method'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Transaction volume by day of week
    st.subheader("Transaction Patterns")
    
    df['day_of_week'] = df['transaction_date'].dt.day_name()
    dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    trans_by_dow = df.groupby('day_of_week').size().reindex(dow_order).reset_index()
    trans_by_dow.columns = ['Day', 'Count']
    
    fig = px.bar(
        trans_by_dow,
        x='Day',
        y='Count',
        title='Transactions by Day of Week',
        labels={'Count': 'Number of Transactions'}
    )
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PAGE: CLEANING LOG
# ==========================================

elif page == "Cleaning Log":
    st.markdown('<p class="main-header">🧹 Data Cleaning Log</p>', unsafe_allow_html=True)
    
    log_df = data['cleaning_log']
    
    st.subheader("Summary of Cleaning Actions")
    
    # Total records affected
    total_affected = log_df['records_affected'].sum()
    st.metric("Total Records Cleaned", f"{total_affected:,}")
    
    # Actions by table
    st.subheader("Cleaning Actions by Table")
    
    actions_by_table = log_df.groupby('table')['records_affected'].sum().sort_values(ascending=False)
    
    fig = px.bar(
        x=actions_by_table.values,
        y=actions_by_table.index,
        orientation='h',
        title='Records Affected by Table',
        labels={'x': 'Records Affected', 'y': 'Table'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed log
    st.subheader("Detailed Cleaning Log")
    st.dataframe(log_df, use_container_width=True)
    
    # Download button
    csv = log_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Cleaning Log as CSV",
        data=csv,
        file_name="cleaning_log.csv",
        mime="text/csv"
    )

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "Data Quality & ETL Pipeline Dashboard | Built with Streamlit & Python"
    "</div>",
    unsafe_allow_html=True
)