# agent/tools.py - Deterministic finance functions for all 5 metrics
import pandas as pd
from datetime import datetime, timedelta
import functools
import os

# Data loading with caching
@functools.lru_cache(maxsize=None)
def load_financial_data():
    """Load and cache all financial data"""
    try:
        actuals = pd.read_csv("fixtures/actuals.csv")
        budget = pd.read_csv("fixtures/budget.csv") 
        cash = pd.read_csv("fixtures/cash.csv")
        
        # Normalize dates
        for df in [actuals, budget, cash]:
            if 'month' in df.columns:
                df['month'] = pd.to_datetime(df['month']).dt.to_period("M").dt.to_timestamp()
        
        return actuals, budget, cash
    except FileNotFoundError as e:
        print(f"Data file not found: {e}")
        print("Please run 'python data_setup.py' first to extract data from Excel.")
        return None, None, None

def get_revenue_vs_budget(month=None, year=None):
    """Revenue vs Budget analysis with proper schema"""
    actuals, budget, _ = load_financial_data()
    
    if actuals is None or budget is None:
        return {
            'actual': 0,
            'budget': 0, 
            'variance': 0,
            'variance_pct': 0,
            'period': "No data available"
        }
    
    # Filter by month/year if provided
    if month and year:
        target_date = pd.to_datetime(f"{year}-{month:02d}-01")
        actuals_filtered = actuals[actuals['month'] == target_date]
        budget_filtered = budget[budget['month'] == target_date]
    else:
        actuals_filtered = actuals
        budget_filtered = budget
    
    # Sum revenue (account_category == 'Revenue')
    rev_actual = actuals_filtered[
        actuals_filtered['account_category'] == 'Revenue'
    ]['amount_usd'].sum()
    
    rev_budget = budget_filtered[
        budget_filtered['account_category'] == 'Revenue' 
    ]['amount_usd'].sum()
    
    variance = rev_actual - rev_budget
    variance_pct = (variance / rev_budget * 100) if rev_budget != 0 else 0
    
    return {
        'actual': rev_actual,
        'budget': rev_budget, 
        'variance': variance,
        'variance_pct': variance_pct,
        'period': f"{year}-{month:02d}" if month and year else "All periods"
    }

def calculate_gross_margin_trend(last_n_months=3):
    """Gross Margin % trend for last N months"""
    actuals, _, _ = load_financial_data()
    
    if actuals is None:
        return []
    
    # Get last N months
    latest_month = actuals['month'].max()
    months_data = []
    
    for i in range(last_n_months):
        target_month = latest_month - pd.DateOffset(months=i)
        month_data = actuals[actuals['month'] == target_month]
        
        revenue = month_data[
            month_data['account_category'] == 'Revenue'
        ]['amount_usd'].sum()
        
        cogs = month_data[
            month_data['account_category'] == 'COGS'
        ]['amount_usd'].sum()
        
        # Skip months with no revenue
        if revenue > 0:
            gm_pct = (revenue - cogs) / revenue * 100
            months_data.append({
                'month': target_month.strftime('%B %Y'),
                'revenue': revenue,
                'cogs': cogs, 
                'gross_margin_pct': gm_pct
            })
    
    return list(reversed(months_data))  # Chronological order

def get_opex_breakdown(month, year):
    """Opex breakdown by category for specific month"""
    actuals, _, _ = load_financial_data()
    
    if actuals is None:
        return {
            'breakdown': {},
            'total': 0,
            'period': f"{year}-{month:02d}"
        }
    
    target_date = pd.to_datetime(f"{year}-{month:02d}-01")
    month_data = actuals[actuals['month'] == target_date]
    
    # Filter for Opex categories (account_category starts with 'Opex:')
    opex_data = month_data[
        month_data['account_category'].str.startswith('Opex:', na=False)
    ]
    
    # Group by category and sum
    breakdown = opex_data.groupby('account_category')['amount_usd'].sum().to_dict()
    
    # Clean category names (remove 'Opex:' prefix)
    clean_breakdown = {}
    for category, amount in breakdown.items():
        clean_name = category.replace('Opex:', '').strip()
        clean_breakdown[clean_name] = amount
    
    total_opex = sum(clean_breakdown.values())
    
    return {
        'breakdown': clean_breakdown,
        'total': total_opex,
        'period': f"{year}-{month:02d}"
    }

def calculate_cash_runway():
    """Cash runway calculation"""
    actuals, _, cash = load_financial_data()
    
    if actuals is None or cash is None:
        return {
            'current_cash': 0,
            'avg_monthly_burn': 0,
            'runway_months': 0,
            'status': 'No data available'
        }
    
    # Get latest cash balance
    latest_cash = cash['cash_usd'].iloc[-1]
    
    # Calculate net burn for last 3 months
    latest_month = actuals['month'].max()
    monthly_burns = []
    
    for i in range(3):
        target_month = latest_month - pd.DateOffset(months=i)
        month_data = actuals[actuals['month'] == target_month]
        
        revenue = month_data[
            month_data['account_category'] == 'Revenue'
        ]['amount_usd'].sum()
        
        cogs = month_data[
            month_data['account_category'] == 'COGS'
        ]['amount_usd'].sum()
        
        opex = month_data[
            month_data['account_category'].str.startswith('Opex:', na=False)
        ]['amount_usd'].sum()
        
        net_burn = cogs + opex - revenue  # Positive = burning cash
        monthly_burns.append(net_burn)
    
    avg_burn = sum(monthly_burns) / len(monthly_burns)
    
    if avg_burn <= 0:
        return {
            'current_cash': latest_cash,
            'avg_monthly_burn': avg_burn,
            'runway_months': 999,  # Use 999 instead of inf for display
            'status': 'Profitably funded (no burn)'
        }
    
    runway_months = latest_cash / avg_burn
    
    return {
        'current_cash': latest_cash,
        'avg_monthly_burn': avg_burn, 
        'runway_months': runway_months,
        'monthly_burns': monthly_burns
    }

def calculate_ebitda(month, year):
    """EBITDA proxy calculation for specific month"""
    actuals, _, _ = load_financial_data()
    
    if actuals is None:
        return {
            'revenue': 0,
            'cogs': 0,
            'opex': 0,
            'ebitda': 0,
            'period': f"{year}-{month:02d}"
        }
    
    target_date = pd.to_datetime(f"{year}-{month:02d}-01")
    month_data = actuals[actuals['month'] == target_date]
    
    revenue = month_data[
        month_data['account_category'] == 'Revenue'
    ]['amount_usd'].sum()
    
    cogs = month_data[
        month_data['account_category'] == 'COGS'
    ]['amount_usd'].sum()
    
    total_opex = month_data[
        month_data['account_category'].str.startswith('Opex:', na=False)
    ]['amount_usd'].sum()
    
    ebitda = revenue - cogs - total_opex
    
    return {
        'revenue': revenue,
        'cogs': cogs,
        'opex': total_opex,
        'ebitda': ebitda,
        'period': f"{year}-{month:02d}"
    }
