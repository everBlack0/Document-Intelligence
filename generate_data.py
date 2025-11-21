from faker import Faker
import pandas as pd
import random
import numpy as np
from datetime import datetime, timedelta

fake = Faker()
Faker.seed(42)  # Reproducible data

# Configuration
NUM_CUSTOMERS = 1000
NUM_TRANSACTIONS = 5000
NUM_PRODUCTS = 150

print("Generating realistic business dataset...")

# ==========================================
# 1. CUSTOMERS TABLE
# ==========================================
def generate_customers(n):
    customers = []
    
    for i in range(1, n+1):
        # Intentionally add data quality issues
        if random.random() < 0.05:  # 5% missing emails
            email = None
        elif random.random() < 0.03:  # 3% invalid emails
            email = fake.user_name() + "@invalid"
        else:
            email = fake.email()
        
        # 2% duplicate customers (realistic issue)
        if random.random() < 0.02 and i > 50:
            dup_customer = customers[random.randint(0, len(customers)-1)]
            email = dup_customer['email']
            phone = dup_customer['phone']
        else:
            phone = fake.phone_number()
        
        # Varying data completeness
        company = fake.company() if random.random() > 0.1 else None
        
        customer = {
            'customer_id': f'CUST{i:05d}',
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': email,
            'phone': phone,
            'company': company,
            'industry': random.choice([
                'Technology', 'Healthcare', 'Finance', 'Retail', 
                'Manufacturing', 'Education', 'Real Estate', 'Consulting'
            ]),
            'customer_since': fake.date_between(start_date='-5y', end_date='today'),
            'status': random.choices(
                ['Active', 'Inactive', 'Prospect', 'Churned'],
                weights=[60, 15, 20, 5]
            )[0],
            'country': fake.country(),
            'city': fake.city(),
            'postal_code': fake.postcode(),
            'credit_limit': round(random.uniform(5000, 100000), 2),
            'lifetime_value': round(random.uniform(0, 250000), 2),
        }
        customers.append(customer)
    
    return pd.DataFrame(customers)

# ==========================================
# 2. PRODUCTS TABLE
# ==========================================
def generate_products(n):
    products = []
    categories = ['Electronics', 'Software', 'Hardware', 'Services', 'Accessories']
    
    for i in range(1, n+1):
        # Some products missing critical data
        price = round(random.uniform(10, 5000), 2) if random.random() > 0.02 else None
        stock = random.randint(0, 500) if random.random() > 0.03 else None
        
        product = {
            'product_id': f'PROD{i:04d}',
            'product_name': f"{fake.word().title()} {random.choice(['Pro', 'Plus', 'Enterprise', 'Basic', 'Premium'])}",
            'category': random.choice(categories),
            'price': price,
            'cost': round(price * 0.6, 2) if price else None,
            'stock_quantity': stock,
            'supplier': fake.company(),
            'sku': fake.bothify(text='???-####').upper(),
            'weight_kg': round(random.uniform(0.1, 50), 2),
            'discontinued': random.choice([True, False]) if random.random() > 0.9 else False,
        }
        products.append(product)
    
    return pd.DataFrame(products)

# ==========================================
# 3. TRANSACTIONS TABLE
# ==========================================
def generate_transactions(n, customer_ids, product_ids):
    transactions = []
    
    for i in range(1, n+1):
        customer_id = random.choice(customer_ids)
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 20)
        
        # Get product price (with some missing values)
        product_price = round(random.uniform(10, 5000), 2)
        
        # 1% have negative quantities (data error)
        if random.random() < 0.01:
            quantity = -quantity
        
        # 2% have amount mismatches (common data quality issue)
        if random.random() < 0.02:
            total_amount = round(random.uniform(50, 10000), 2)
        else:
            total_amount = round(quantity * product_price, 2)
        
        # Random transaction dates over last 2 years
        trans_date = fake.date_time_between(start_date='-2y', end_date='now')
        
        transaction = {
            'transaction_id': f'TXN{i:06d}',
            'customer_id': customer_id,
            'product_id': product_id,
            'transaction_date': trans_date,
            'quantity': quantity,
            'unit_price': product_price,
            'total_amount': total_amount,
            'payment_method': random.choice(['Credit Card', 'Debit Card', 'PayPal', 'Wire Transfer', 'Cash']),
            'status': random.choices(
                ['Completed', 'Pending', 'Cancelled', 'Refunded'],
                weights=[85, 8, 5, 2]
            )[0],
            'shipping_cost': round(random.uniform(0, 50), 2),
            'discount_applied': round(random.uniform(0, 500), 2) if random.random() > 0.7 else 0,
        }
        transactions.append(transaction)
    
    return pd.DataFrame(transactions)

# ==========================================
# 4. GENERATE ALL DATA
# ==========================================

print("Generating customers...")
customers_df = generate_customers(NUM_CUSTOMERS)

print("Generating products...")
products_df = generate_products(NUM_PRODUCTS)

print("Generating transactions...")
transactions_df = generate_transactions(
    NUM_TRANSACTIONS, 
    customers_df['customer_id'].tolist(),
    products_df['product_id'].tolist()
)

# ==========================================
# 5. SAVE TO FILES
# ==========================================

print("\nSaving data to files...")

# CSV format
customers_df.to_csv('data/customers_raw.csv', index=False)
products_df.to_csv('data/products_raw.csv', index=False)
transactions_df.to_csv('data/transactions_raw.csv', index=False)

# Excel format (multi-sheet workbook)
with pd.ExcelWriter('data/business_data_raw.xlsx', engine='openpyxl') as writer:
    customers_df.to_excel(writer, sheet_name='Customers', index=False)
    products_df.to_excel(writer, sheet_name='Products', index=False)
    transactions_df.to_excel(writer, sheet_name='Transactions', index=False)

# Parquet format (efficient for large data)
customers_df.to_parquet('data/customers_raw.parquet')
products_df.to_parquet('data/products_raw.parquet')
transactions_df.to_parquet('data/transactions_raw.parquet')

print("\n✅ Data generation complete!")
print(f"- Customers: {len(customers_df):,}")
print(f"- Products: {len(products_df):,}")
print(f"- Transactions: {len(transactions_df):,}")

# ==========================================
# 6. DATA QUALITY SUMMARY
# ==========================================

print("\n📊 Data Quality Issues (Intentional):")
print(f"- Missing customer emails: {customers_df['email'].isna().sum()}")
print(f"- Missing product prices: {products_df['price'].isna().sum()}")
print(f"- Negative quantities: {(transactions_df['quantity'] < 0).sum()}")
print(f"- Duplicate customer emails: {customers_df['email'].duplicated().sum()}")
print(f"- Missing company names: {customers_df['company'].isna().sum()}")