import pandas as pd
import numpy as np
import re
from datetime import datetime

class DataCleaner:
    def __init__(self):
        self.cleaning_log = []
    
    def log_action(self, table, action, count):
        self.cleaning_log.append({
            'timestamp': datetime.now(),
            'table': table,
            'action': action,
            'records_affected': count
        })
    
    def clean_customers(self, df):
        """Clean customer data"""
        print("\n🧹 Cleaning Customers...")
        original_count = len(df)
        
        # Remove duplicates (keep first occurrence)
        before_dup = len(df)
        df = df.drop_duplicates(subset=['email'], keep='first')
        dup_removed = before_dup - len(df)
        if dup_removed > 0:
            self.log_action('customers', 'Removed duplicate emails', dup_removed)
            print(f"   Removed {dup_removed} duplicate emails")
        
        # Fix invalid emails - set to None
        invalid_email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        invalid_emails = df['email'].notna() & ~df['email'].str.match(invalid_email_pattern, na=False)
        invalid_count = invalid_emails.sum()
        df.loc[invalid_emails, 'email'] = None
        if invalid_count > 0:
            self.log_action('customers', 'Nullified invalid emails', invalid_count)
            print(f"   Nullified {invalid_count} invalid emails")
        
        # Fill missing company with "Individual"
        missing_company = df['company'].isna().sum()
        df['company'] = df['company'].fillna('Individual')
        if missing_company > 0:
            self.log_action('customers', 'Filled missing companies', missing_company)
            print(f"   Filled {missing_company} missing companies")
        
        # Remove records with negative credit_limit
        negative_credit = (df['credit_limit'] < 0).sum()
        df = df[df['credit_limit'] >= 0]
        if negative_credit > 0:
            self.log_action('customers', 'Removed negative credit limits', negative_credit)
            print(f"   Removed {negative_credit} negative credit limits")
        
        # Add data quality score
        df['data_quality_score'] = self.calculate_customer_quality_score(df)
        
        print(f"   Cleaned: {original_count} → {len(df)} records")
        return df
    
    def calculate_customer_quality_score(self, df):
        """Calculate quality score (0-100)"""
        score = pd.Series(0, index=df.index)
        
        # Each field worth points
        score += df['first_name'].notna() * 10
        score += df['last_name'].notna() * 10
        score += df['email'].notna() * 25
        score += df['phone'].notna() * 15
        score += df['company'].notna() * 10
        score += df['industry'].notna() * 10
        score += df['city'].notna() * 10
        score += df['country'].notna() * 10
        
        return score
    
    def clean_products(self, df):
        """Clean product data"""
        print("\n🧹 Cleaning Products...")
        original_count = len(df)
        
        # Remove products with missing price
        missing_price = df['price'].isna().sum()
        df = df[df['price'].notna()]
        if missing_price > 0:
            self.log_action('products', 'Removed missing prices', missing_price)
            print(f"   Removed {missing_price} records with missing prices")
        
        # Remove products with price <= 0
        invalid_price = (df['price'] <= 0).sum()
        df = df[df['price'] > 0]
        if invalid_price > 0:
            self.log_action('products', 'Removed invalid prices', invalid_price)
            print(f"   Removed {invalid_price} invalid prices")
        
        # Fix cost > price (set cost = price * 0.6)
        cost_issues = df['cost'] > df['price']
        cost_fixed = cost_issues.sum()
        df.loc[cost_issues, 'cost'] = df.loc[cost_issues, 'price'] * 0.6
        if cost_fixed > 0:
            self.log_action('products', 'Fixed cost > price', cost_fixed)
            print(f"   Fixed {cost_fixed} cost > price issues")
        
        # Fill missing stock with 0
        missing_stock = df['stock_quantity'].isna().sum()
        df['stock_quantity'] = df['stock_quantity'].fillna(0)
        if missing_stock > 0:
            self.log_action('products', 'Filled missing stock', missing_stock)
            print(f"   Filled {missing_stock} missing stock quantities")
        
        # Remove negative stock
        negative_stock = (df['stock_quantity'] < 0).sum()
        df = df[df['stock_quantity'] >= 0]
        if negative_stock > 0:
            self.log_action('products', 'Removed negative stock', negative_stock)
            print(f"   Removed {negative_stock} negative stock")
        
        print(f"   Cleaned: {original_count} → {len(df)} records")
        return df
    
    def clean_transactions(self, df, valid_customers, valid_products):
        """Clean transaction data"""
        print("\n🧹 Cleaning Transactions...")
        original_count = len(df)
        
        # Remove invalid foreign keys
        invalid_fk = (~df['customer_id'].isin(valid_customers)) | (~df['product_id'].isin(valid_products))
        invalid_fk_count = invalid_fk.sum()
        df = df[~invalid_fk]
        if invalid_fk_count > 0:
            self.log_action('transactions', 'Removed invalid foreign keys', invalid_fk_count)
            print(f"   Removed {invalid_fk_count} invalid foreign keys")
        
        # Remove negative quantities
        negative_qty = (df['quantity'] < 0).sum()
        df = df[df['quantity'] > 0]
        if negative_qty > 0:
            self.log_action('transactions', 'Removed negative quantities', negative_qty)
            print(f"   Removed {negative_qty} negative quantities")
        
        # Fix amount mismatches
        expected_amount = df['quantity'] * df['unit_price']
        amount_mismatch = (abs(df['total_amount'] - expected_amount) > 0.01)
        mismatch_count = amount_mismatch.sum()
        df.loc[amount_mismatch, 'total_amount'] = expected_amount[amount_mismatch]
        if mismatch_count > 0:
            self.log_action('transactions', 'Fixed amount mismatches', mismatch_count)
            print(f"   Fixed {mismatch_count} amount mismatches")
        
        # Remove future transactions
        future_trans = (df['transaction_date'] > datetime.now()).sum()
        df = df[df['transaction_date'] <= datetime.now()]
        if future_trans > 0:
            self.log_action('transactions', 'Removed future transactions', future_trans)
            print(f"   Removed {future_trans} future transactions")
        
        print(f"   Cleaned: {original_count} → {len(df)} records")
        return df
    
    def save_cleaning_log(self):
        """Save cleaning log to CSV"""
        log_df = pd.DataFrame(self.cleaning_log)
        log_df.to_csv('data/cleaning_log.csv', index=False)
        print(f"\n✅ Cleaning log saved to: data/cleaning_log.csv")

# ==========================================
# MAIN CLEANING PROCESS
# ==========================================

if __name__ == "__main__":
    print("="*60)
    print("DATA CLEANING PIPELINE")
    print("="*60)
    
    # Load raw data
    print("\n📂 Loading raw datasets...")
    customers_df = pd.read_csv('data/customers_raw.csv', parse_dates=['customer_since'])
    products_df = pd.read_csv('data/products_raw.csv')
    transactions_df = pd.read_csv('data/transactions_raw.csv', parse_dates=['transaction_date'])
    
    print(f"   Customers: {len(customers_df):,} records")
    print(f"   Products: {len(products_df):,} records")
    print(f"   Transactions: {len(transactions_df):,} records")
    
    # Clean data
    cleaner = DataCleaner()
    
    customers_clean = cleaner.clean_customers(customers_df)
    products_clean = cleaner.clean_products(products_df)
    transactions_clean = cleaner.clean_transactions(
        transactions_df,
        customers_clean['customer_id'].tolist(),
        products_clean['product_id'].tolist()
    )
    
    # Save cleaned data
    print("\n💾 Saving cleaned datasets...")
    customers_clean.to_csv('data/customers_clean.csv', index=False)
    products_clean.to_csv('data/products_clean.csv', index=False)
    transactions_clean.to_csv('data/transactions_clean.csv', index=False)
    
    # Combined Excel file
    with pd.ExcelWriter('data/business_data_clean.xlsx', engine='openpyxl') as writer:
        customers_clean.to_excel(writer, sheet_name='Customers', index=False)
        products_clean.to_excel(writer, sheet_name='Products', index=False)
        transactions_clean.to_excel(writer, sheet_name='Transactions', index=False)
    
    cleaner.save_cleaning_log()
    
    print("\n" + "="*60)
    print("CLEANING COMPLETE")
    print("="*60)
    print(f"Customers: {len(customers_df):,} → {len(customers_clean):,}")
    print(f"Products: {len(products_df):,} → {len(products_clean):,}")
    print(f"Transactions: {len(transactions_df):,} → {len(transactions_clean):,}")
    print(f"\n✅ All cleaned data saved to data/ folder")