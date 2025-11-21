import pandas as pd
import numpy as np
import re
from datetime import datetime
import json

class DataValidator:
    def __init__(self):
        self.validation_results = {
            'customers': [],
            'products': [],
            'transactions': []
        }
        
    def validate_email(self, email):
        """Check if email is valid format"""
        if pd.isna(email):
            return False, "Missing email"
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(pattern, email):
            return True, "Valid"
        return False, "Invalid email format"
    
    def validate_customers(self, df):
        """Validate customer data"""
        print("\n🔍 Validating Customers...")
        issues = []
        
        for idx, row in df.iterrows():
            row_issues = {'row': idx, 'customer_id': row['customer_id'], 'issues': []}
            
            # Email validation
            email_valid, email_msg = self.validate_email(row['email'])
            if not email_valid:
                row_issues['issues'].append(f"Email: {email_msg}")
            
            # Missing required fields
            if pd.isna(row['first_name']) or pd.isna(row['last_name']):
                row_issues['issues'].append("Missing name")
            
            # Invalid credit limit
            if pd.notna(row['credit_limit']) and row['credit_limit'] < 0:
                row_issues['issues'].append("Negative credit limit")
            
            # Future customer_since date - FIXED: Convert Timestamp to date for comparison
            if pd.notna(row['customer_since']) and row['customer_since'].date() > datetime.now().date():
                row_issues['issues'].append("Future registration date")
            
            if row_issues['issues']:
                issues.append(row_issues)
        
        # Check duplicates
        duplicate_emails = df[df.duplicated(subset=['email'], keep=False) & df['email'].notna()]
        if not duplicate_emails.empty:
            for email in duplicate_emails['email'].unique():
                dup_ids = df[df['email'] == email]['customer_id'].tolist()
                issues.append({
                    'row': 'multiple',
                    'customer_id': ', '.join(dup_ids),
                    'issues': [f"Duplicate email: {email}"]
                })
        
        self.validation_results['customers'] = issues
        print(f"   Found {len(issues)} customer issues")
        return issues
    
    def validate_products(self, df):
        """Validate product data"""
        print("\n🔍 Validating Products...")
        issues = []
        
        for idx, row in df.iterrows():
            row_issues = {'row': idx, 'product_id': row['product_id'], 'issues': []}
            
            # Missing price
            if pd.isna(row['price']):
                row_issues['issues'].append("Missing price")
            elif row['price'] <= 0:
                row_issues['issues'].append("Invalid price (<= 0)")
            
            # Cost > Price
            if pd.notna(row['cost']) and pd.notna(row['price']):
                if row['cost'] > row['price']:
                    row_issues['issues'].append("Cost exceeds price")
            
            # Negative stock
            if pd.notna(row['stock_quantity']) and row['stock_quantity'] < 0:
                row_issues['issues'].append("Negative stock")
            
            # Missing SKU
            if pd.isna(row['sku']):
                row_issues['issues'].append("Missing SKU")
            
            if row_issues['issues']:
                issues.append(row_issues)
        
        self.validation_results['products'] = issues
        print(f"   Found {len(issues)} product issues")
        return issues
    
    def validate_transactions(self, df, customers_df, products_df):
        """Validate transaction data"""
        print("\n🔍 Validating Transactions...")
        issues = []
        
        valid_customers = set(customers_df['customer_id'])
        valid_products = set(products_df['product_id'])
        
        for idx, row in df.iterrows():
            row_issues = {'row': idx, 'transaction_id': row['transaction_id'], 'issues': []}
            
            # Foreign key validation
            if row['customer_id'] not in valid_customers:
                row_issues['issues'].append("Invalid customer_id")
            
            if row['product_id'] not in valid_products:
                row_issues['issues'].append("Invalid product_id")
            
            # Negative quantity
            if row['quantity'] < 0:
                row_issues['issues'].append(f"Negative quantity: {row['quantity']}")
            
            # Amount mismatch
            expected_amount = row['quantity'] * row['unit_price']
            if abs(row['total_amount'] - expected_amount) > 0.01:
                row_issues['issues'].append(
                    f"Amount mismatch: {row['total_amount']} != {expected_amount}"
                )
            
            # Future transaction date - FIXED: Use pd.Timestamp for comparison
            if pd.notna(row['transaction_date']) and row['transaction_date'] > pd.Timestamp.now():
                row_issues['issues'].append("Future transaction date")
            
            if row_issues['issues']:
                issues.append(row_issues)
        
        self.validation_results['transactions'] = issues
        print(f"   Found {len(issues)} transaction issues")
        return issues
    
    def generate_report(self):
        """Generate validation summary report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'customers': {
                    'total_issues': len(self.validation_results['customers']),
                    'issue_types': {}
                },
                'products': {
                    'total_issues': len(self.validation_results['products']),
                    'issue_types': {}
                },
                'transactions': {
                    'total_issues': len(self.validation_results['transactions']),
                    'issue_types': {}
                }
            },
            'details': self.validation_results
        }
        
        # Count issue types
        for table in ['customers', 'products', 'transactions']:
            for record in self.validation_results[table]:
                for issue in record['issues']:
                    issue_type = issue.split(':')[0]
                    report['summary'][table]['issue_types'][issue_type] = \
                        report['summary'][table]['issue_types'].get(issue_type, 0) + 1
        
        return report

# ==========================================
# MAIN VALIDATION PROCESS
# ==========================================

if __name__ == "__main__":
    print("="*60)
    print("DATA VALIDATION PIPELINE")
    print("="*60)
    
    # Load data
    print("\n📂 Loading datasets...")
    customers_df = pd.read_csv('data/customers_raw.csv', parse_dates=['customer_since'])
    products_df = pd.read_csv('data/products_raw.csv')
    transactions_df = pd.read_csv('data/transactions_raw.csv', parse_dates=['transaction_date'])
    
    print(f"   Customers: {len(customers_df):,} records")
    print(f"   Products: {len(products_df):,} records")
    print(f"   Transactions: {len(transactions_df):,} records")
    
    # Run validation
    validator = DataValidator()
    validator.validate_customers(customers_df)
    validator.validate_products(products_df)
    validator.validate_transactions(transactions_df, customers_df, products_df)
    
    # Generate report
    report = validator.generate_report()
    
    # Save report
    with open('data/validation_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    for table, data in report['summary'].items():
        print(f"\n{table.upper()}:")
        print(f"   Total Issues: {data['total_issues']}")
        for issue_type, count in data['issue_types'].items():
            print(f"   - {issue_type}: {count}")
    
    print(f"\n✅ Validation report saved to: data/validation_report.json")