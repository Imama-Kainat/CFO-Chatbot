# data_setup.py - Complete Excel to CSV extraction with validation
import pandas as pd
import os
import sys
from datetime import datetime

def inspect_excel_structure(excel_path='data.xlsx'):
    """
    CRITICAL FIRST STEP: Understand the actual Excel file structure
    """
    print("🔍 INSPECTING EXCEL FILE STRUCTURE")
    print("=" * 50)
    
    try:
        excel_file = pd.ExcelFile(excel_path)
        print(f"📁 File: {excel_path}")
        print(f"📊 Available sheets: {excel_file.sheet_names}")
        print()
        
        sheets_info = {}
        for sheet_name in excel_file.sheet_names:
            print(f"📋 SHEET: {sheet_name}")
            print("-" * 30)
            
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            sheets_info[sheet_name] = {
                'columns': df.columns.tolist(),
                'shape': df.shape,
                'dtypes': df.dtypes.to_dict(),
                'sample': df.head(3)
            }
            
            print(f"   Shape: {df.shape}")
            print(f"   Columns: {df.columns.tolist()}")
            print(f"   Data types: {dict(df.dtypes)}")
            print(f"   Sample data:")
            print(df.head(2).to_string(index=False))
            print()
        
        return sheets_info
        
    except FileNotFoundError:
        print(f"❌ ERROR: {excel_path} not found!")
        print("   Make sure the Excel file is in the current directory.")
        return None
    except Exception as e:
        print(f"❌ ERROR reading Excel file: {str(e)}")
        return None

def setup_data_fixtures(excel_path='data.xlsx'):
    """
    Convert Excel sheets to CSV files with proper validation and normalization
    """
    print("\n🔄 CONVERTING EXCEL TO CSV FILES")
    print("=" * 50)
    
    # Create fixtures directory
    os.makedirs("fixtures", exist_ok=True)
    
    # Expected sheets based on task requirements
    required_sheets = ['actuals', 'budget', 'fx', 'cash']
    
    try:
        excel_file = pd.ExcelFile(excel_path)
        extracted_data = {}
        
        # Check if all required sheets exist
        missing_sheets = [sheet for sheet in required_sheets if sheet not in excel_file.sheet_names]
        if missing_sheets:
            print(f"⚠️  WARNING: Missing expected sheets: {missing_sheets}")
            print(f"   Available sheets: {excel_file.sheet_names}")
            print("   Proceeding with available sheets...")
        
        # Process each available sheet
        for sheet_name in excel_file.sheet_names:
            print(f"\n📊 Processing sheet: {sheet_name}")
            
            # Read the sheet
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            print(f"   ✅ Loaded {df.shape[0]} rows, {df.shape[1]} columns")
            
            # Validate and clean data
            if sheet_name in ['actuals', 'budget']:
                df = validate_financial_data(df, sheet_name)
            elif sheet_name == 'fx':
                df = validate_fx_data(df)
            elif sheet_name == 'cash':
                df = validate_cash_data(df)
            
            # Save to CSV
            csv_path = f'fixtures/{sheet_name}.csv'
            df.to_csv(csv_path, index=False)
            print(f"   ✅ Saved to {csv_path}")
            
            extracted_data[sheet_name] = df
        
        print(f"\n🎉 SUCCESS: Converted {len(extracted_data)} sheets to CSV")
        return extracted_data
        
    except Exception as e:
        print(f"❌ ERROR during conversion: {str(e)}")
        return None

def validate_financial_data(df, sheet_type):
    """Validate and normalize actuals/budget data"""
    print(f"   🔍 Validating {sheet_type} data...")
    
    # Check for required columns (flexible naming)
    required_patterns = ['date', 'month', 'entity', 'account', 'amount']
    
    # Normalize column names to lowercase for easier matching
    df.columns = df.columns.str.lower().str.strip()
    
    # Validate essential columns exist
    found_columns = []
    for pattern in required_patterns:
        matches = [col for col in df.columns if pattern in col]
        if matches:
            found_columns.extend(matches)
        else:
            print(f"   ⚠️  No column found matching pattern: {pattern}")
    
    # Ensure date column is properly formatted
    date_columns = [col for col in df.columns if any(date_word in col for date_word in ['date', 'month', 'period'])]
    if date_columns:
        date_col = date_columns[0]
        try:
            df[date_col] = pd.to_datetime(df[date_col]).dt.to_period("M").dt.to_timestamp()
            print(f"   ✅ Normalized date column: {date_col}")
        except:
            print(f"   ⚠️  Could not normalize date column: {date_col}")
    
    # Convert currencies to USD
    if 'currency' in df.columns and 'amount' in df.columns:
        print("   💱 Converting currencies to USD...")
        # Load FX rates
        try:
            fx_df = pd.read_csv("fixtures/fx.csv")
            fx_df['month'] = pd.to_datetime(fx_df['month']).dt.to_period("M").dt.to_timestamp()
            
            # Merge with FX rates
            df = df.merge(fx_df, on=['month', 'currency'], how='left')
            df['rate_to_usd'] = df['rate_to_usd'].fillna(1.0)  # Default to 1.0 for missing rates
            df['amount_usd'] = df['amount'] * df['rate_to_usd']
            
            print(f"   ✅ Added amount_usd column")
        except Exception as e:
            print(f"   ⚠️  Could not convert currencies: {e}")
            # Fallback: assume all amounts are already in USD
            df['amount_usd'] = df['amount']
    
    # Check for account categories
    account_columns = [col for col in df.columns if 'account' in col]
    if account_columns:
        account_col = account_columns[0]
        unique_accounts = df[account_col].unique()
        
        # Check for required account types
        revenue_accounts = [acc for acc in unique_accounts if 'revenue' in str(acc).lower()]
        cogs_accounts = [acc for acc in unique_accounts if 'cogs' in str(acc).lower()]
        opex_accounts = [acc for acc in unique_accounts if 'opex' in str(acc).lower()]
        
        print(f"   📊 Found {len(revenue_accounts)} revenue accounts")
        print(f"   📊 Found {len(cogs_accounts)} COGS accounts") 
        print(f"   📊 Found {len(opex_accounts)} Opex accounts")
    
    return df

def validate_fx_data(df):
    """Validate FX rates data"""
    print("   🔍 Validating FX data...")
    
    df.columns = df.columns.str.lower().str.strip()
    
    # Look for currency and rate columns
    currency_cols = [col for col in df.columns if 'currency' in col or 'curr' in col]
    rate_cols = [col for col in df.columns if 'rate' in col or 'usd' in col]
    
    if currency_cols and rate_cols:
        print(f"   ✅ Found currency column: {currency_cols[0]}")
        print(f"   ✅ Found rate column: {rate_cols[0]}")
    else:
        print("   ⚠️  Expected currency/rate columns not clearly identified")
    
    return df

def validate_cash_data(df):
    """Validate cash balance data"""
    print("   🔍 Validating cash data...")
    
    df.columns = df.columns.str.lower().str.strip()
    
    # Look for cash balance columns
    cash_cols = [col for col in df.columns if 'cash' in col or 'balance' in col]
    
    if cash_cols:
        print(f"   ✅ Found cash column: {cash_cols[0]}")
    else:
        print("   ⚠️  Cash balance column not clearly identified")
    
    return df

def validate_data_quality():
    """Validate that extracted CSV files meet requirements"""
    print("\n🧪 VALIDATING DATA QUALITY")
    print("=" * 50)
    
    required_files = ['actuals.csv', 'budget.csv', 'fx.csv', 'cash.csv']
    validation_results = {}
    
    for filename in required_files:
        filepath = f'fixtures/{filename}'
        
        if os.path.exists(filepath):
            try:
                df = pd.read_csv(filepath)
                validation_results[filename] = {
                    'exists': True,
                    'rows': len(df),
                    'columns': list(df.columns),
                    'issues': []
                }
                
                print(f"✅ {filename}: {len(df)} rows, {len(df.columns)} columns")
                
                # Check for empty data
                if len(df) == 0:
                    validation_results[filename]['issues'].append("No data rows")
                    print(f"   ⚠️  WARNING: No data in {filename}")
                
            except Exception as e:
                validation_results[filename] = {
                    'exists': True,
                    'error': str(e),
                    'issues': [f"Could not read file: {str(e)}"]
                }
                print(f"❌ {filename}: Error reading file - {str(e)}")
        else:
            validation_results[filename] = {
                'exists': False,
                'issues': ['File not found']
            }
            print(f"❌ {filename}: File not found")
    
    return validation_results

def main():
    """Main execution function"""
    print("🚀 CFO COPILOT - DATA SETUP")
    print("=" * 50)
    print("This script will extract data from data.xlsx and prepare CSV files.")
    print()
    
    # Step 1: Inspect Excel structure
    excel_path = 'data.xlsx'
    sheets_info = inspect_excel_structure(excel_path)
    
    if sheets_info is None:
        print("❌ Cannot proceed without Excel file. Exiting.")
        sys.exit(1)
    
    # Step 2: Convert to CSV
    extracted_data = setup_data_fixtures(excel_path)
    
    if extracted_data is None:
        print("❌ Data conversion failed. Exiting.")
        sys.exit(1)
    
    # Step 3: Validate data quality
    validation_results = validate_data_quality()
    
    # Step 4: Summary
    print("\n📋 SETUP SUMMARY")
    print("=" * 50)
    
    successful_files = [f for f, r in validation_results.items() if r.get('exists') and not r.get('error')]
    failed_files = [f for f, r in validation_results.items() if not r.get('exists') or r.get('error')]
    
    print(f"✅ Successfully processed: {len(successful_files)} files")
    print(f"❌ Failed/Missing: {len(failed_files)} files")
    
    if successful_files:
        print("\nReady files:")
        for file in successful_files:
            print(f"   • fixtures/{file}")
    
    if failed_files:
        print("\nIssues:")
        for file in failed_files:
            issues = validation_results[file].get('issues', [])
            for issue in issues:
                print(f"   ⚠️  {file}: {issue}")
    
    print("\n🎯 NEXT STEPS:")
    print("1. Review the data structure above")
    print("2. Adjust column names in agent/tools.py if needed")
    print("3. Run: streamlit run app.py")
    print("\n✨ Data setup complete!")

if __name__ == "__main__":
    main()
