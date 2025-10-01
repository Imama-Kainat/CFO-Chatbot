# create_sample_data.py - Generate sample data.xlsx for testing
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_data():
    """Create sample financial data for testing the CFO Copilot"""
    
    print("🏗️ Creating sample financial data...")
    
    # Create sample data for specific months including June 2025
    months = [
        datetime(2025, 1, 1),  # January 2025
        datetime(2025, 3, 1),  # March 2025
        datetime(2025, 4, 1),  # April 2025
        datetime(2025, 5, 1),  # May 2025
        datetime(2025, 6, 1),  # June 2025 (required for tests)
    ]
    
    # Sample entities
    entities = ['US', 'EU', 'APAC']
    
    # Sample account categories
    account_categories = [
        'Revenue',
        'COGS', 
        'Opex: Sales & Marketing',
        'Opex: Research & Development',
        'Opex: General & Administrative',
        'Opex: Operations'
    ]
    
    currencies = ['USD', 'EUR', 'JPY']
    
    # Create actuals data
    actuals_data = []
    for month in months:
        for entity in entities:
            for account in account_categories:
                # Generate realistic amounts
                if account == 'Revenue':
                    amount = np.random.normal(1000000, 100000)  # ~$1M revenue
                elif account == 'COGS':
                    amount = np.random.normal(400000, 40000)    # ~$400K COGS
                elif account.startswith('Opex:'):
                    amount = np.random.normal(100000, 10000)   # ~$100K per opex category
                else:
                    amount = np.random.normal(50000, 5000)
                
                # Add some currency variation
                currency = np.random.choice(currencies)
                
                actuals_data.append({
                    'month': month,
                    'entity': entity,
                    'account_category': account,
                    'amount': abs(amount),
                    'currency': currency
                })
    
    actuals_df = pd.DataFrame(actuals_data)
    
    # Create budget data (similar structure, slightly different amounts)
    budget_data = []
    for month in months:
        for entity in entities:
            for account in account_categories:
                if account == 'Revenue':
                    amount = np.random.normal(950000, 50000)   # Slightly lower budget
                elif account == 'COGS':
                    amount = np.random.normal(380000, 20000)
                elif account.startswith('Opex:'):
                    amount = np.random.normal(95000, 5000)
                else:
                    amount = np.random.normal(45000, 2500)
                
                currency = np.random.choice(currencies)
                
                budget_data.append({
                    'month': month,
                    'entity': entity,
                    'account_category': account,
                    'amount': abs(amount),
                    'currency': currency
                })
    
    budget_df = pd.DataFrame(budget_data)
    
    # Create FX rates data
    fx_data = []
    for month in months:
        fx_data.append({
            'month': month,
            'currency': 'USD',
            'rate_to_usd': 1.0
        })
        fx_data.append({
            'month': month,
            'currency': 'EUR',
            'rate_to_usd': np.random.normal(1.1, 0.05)  # EUR to USD
        })
        fx_data.append({
            'month': month,
            'currency': 'JPY',
            'rate_to_usd': np.random.normal(0.007, 0.0005)  # JPY to USD
        })
    
    fx_df = pd.DataFrame(fx_data)
    
    # Create cash data
    cash_data = []
    initial_cash = 5000000  # $5M starting cash
    for i, month in enumerate(months):
        # Simulate cash burn over time
        cash_balance = initial_cash - (i * 200000)  # $200K burn per month
        cash_balance = max(cash_balance, 1000000)   # Minimum $1M
        
        for entity in entities:
            cash_data.append({
                'month': month,
                'entity': entity,
                'cash_usd': cash_balance / len(entities)  # Split across entities
            })
    
    cash_df = pd.DataFrame(cash_data)
    
    # Save to Excel file
    with pd.ExcelWriter('data.xlsx', engine='openpyxl') as writer:
        actuals_df.to_excel(writer, sheet_name='actuals', index=False)
        budget_df.to_excel(writer, sheet_name='budget', index=False)
        fx_df.to_excel(writer, sheet_name='fx', index=False)
        cash_df.to_excel(writer, sheet_name='cash', index=False)
    
    print("✅ Sample data created successfully!")
    print(f"📊 Created {len(actuals_df)} actuals records")
    print(f"📊 Created {len(budget_df)} budget records")
    print(f"📊 Created {len(fx_df)} FX rate records")
    print(f"📊 Created {len(cash_df)} cash records")
    print("\n🎯 Next steps:")
    print("1. Run: python data_setup.py")
    print("2. Run: streamlit run app.py")
    print("3. Test the sample questions!")

if __name__ == "__main__":
    create_sample_data()
