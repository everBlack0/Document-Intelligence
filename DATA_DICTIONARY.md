# Data Dictionary

## Customers Table
| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| customer_id | STRING | Unique customer identifier | PRIMARY KEY, Format: CUST00001 |
| first_name | STRING | Customer first name | NOT NULL |
| last_name | STRING | Customer last name | NOT NULL |
| email | STRING | Email address | UNIQUE, Valid email format |
| phone | STRING | Phone number | Format varies |
| company | STRING | Company name | NULLABLE |
| industry | STRING | Business industry | Predefined list |
| customer_since | DATE | Registration date | NOT NULL |
| status | STRING | Account status | Active/Inactive/Prospect/Churned |
| country | STRING | Country of residence | NOT NULL |
| city | STRING | City | NOT NULL |
| postal_code | STRING | Postal/ZIP code | Format varies by country |
| credit_limit | DECIMAL | Maximum credit | >= 0 |
| lifetime_value | DECIMAL | Total customer value | >= 0 |

## Products Table
| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| product_id | STRING | Unique product identifier | PRIMARY KEY, Format: PROD0001 |
| product_name | STRING | Product name | NOT NULL |
| category | STRING | Product category | Predefined list |
| price | DECIMAL | Selling price | > 0 |
| cost | DECIMAL | Cost price | > 0, < price |
| stock_quantity | INTEGER | Available stock | >= 0 |
| supplier | STRING | Supplier name | NOT NULL |
| sku | STRING | Stock keeping unit | UNIQUE |
| weight_kg | DECIMAL | Product weight | > 0 |
| discontinued | BOOLEAN | Is discontinued | TRUE/FALSE |

## Transactions Table
| Column | Type | Description | Constraints |
|--------|------|-------------|-------------|
| transaction_id | STRING | Unique transaction ID | PRIMARY KEY, Format: TXN000001 |
| customer_id | STRING | Customer reference | FOREIGN KEY |
| product_id | STRING | Product reference | FOREIGN KEY |
| transaction_date | DATETIME | Transaction timestamp | NOT NULL |
| quantity | INTEGER | Quantity purchased | > 0 |
| unit_price | DECIMAL | Price per unit | > 0 |
| total_amount | DECIMAL | Total transaction value | = quantity × unit_price |
| payment_method | STRING | Payment type | Predefined list |
| status | STRING | Transaction status | Completed/Pending/Cancelled/Refunded |
| shipping_cost | DECIMAL | Shipping fee | >= 0 |
| discount_applied | DECIMAL | Discount amount | >= 0 |

## Known Data Quality Issues
- ~5% missing customer emails
- ~3% invalid email formats
- ~2% duplicate customers
- ~10% missing company names
- ~2% missing product prices
- ~1% negative transaction quantities
- ~2% amount calculation mismatches