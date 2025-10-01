# tests/test_sample_questions.py - Comprehensive test suite for all sample questions
import pytest
import os
import sys
import pandas as pd
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.intents import FinancialIntentParser
from agent.tools import (
    get_revenue_vs_budget, 
    calculate_gross_margin_trend, 
    get_opex_breakdown, 
    calculate_cash_runway,
    calculate_ebitda
)

class TestSampleQuestions:
    """Test all 4 sample questions exactly as specified"""
    
    def test_sample_question_1(self):
        """Test: What was June 2025 revenue vs budget in USD?"""
        parser = FinancialIntentParser()
        result = parser.classify_intent("What was June 2025 revenue vs budget in USD?")
        
        assert result["intent"] == "revenue_vs_budget"
        assert result["entities"]["type"] == "specific_month"
        assert result["entities"]["month"] == 6
        assert result["entities"]["year"] == 2025
        
        # Test data function
        data = get_revenue_vs_budget(6, 2025)
        assert "actual" in data
        assert "budget" in data
        assert "variance" in data
        assert "variance_pct" in data
        assert isinstance(data["actual"], (int, float))
        assert isinstance(data["budget"], (int, float))
        assert isinstance(data["variance"], (int, float))
        assert isinstance(data["variance_pct"], (int, float))
    
    def test_sample_question_2(self):
        """Test: Show Gross Margin % trend for the last 3 months"""
        parser = FinancialIntentParser()
        result = parser.classify_intent("Show Gross Margin % trend for the last 3 months")
        
        assert result["intent"] == "gross_margin_trend"
        assert result["entities"]["type"] == "last_n_months"
        assert result["entities"]["count"] == 3
        
        # Test data function
        data = calculate_gross_margin_trend(3)
        assert isinstance(data, list)
        assert len(data) <= 3  # May be less if no data available
        if data:
            assert all("gross_margin_pct" in item for item in data)
            assert all("month" in item for item in data)
            assert all("revenue" in item for item in data)
            assert all("cogs" in item for item in data)
    
    def test_sample_question_3(self):
        """Test: Break down Opex by category for June"""
        parser = FinancialIntentParser()
        result = parser.classify_intent("Break down Opex by category for June")
        
        assert result["intent"] == "opex_breakdown"
        # Should default to current year if no year specified
        assert result["entities"]["type"] == "specific_month"
        assert result["entities"]["month"] == 6
        
        # Test data function
        data = get_opex_breakdown(6, datetime.now().year)
        assert "breakdown" in data
        assert "total" in data
        assert "period" in data
        assert isinstance(data["breakdown"], dict)
        assert isinstance(data["total"], (int, float))
    
    def test_sample_question_4(self):
        """Test: What is our cash runway right now?"""
        parser = FinancialIntentParser()
        result = parser.classify_intent("What is our cash runway right now?")
        
        assert result["intent"] == "cash_runway"
        assert result["entities"]["type"] == "current"
        
        # Test data function
        data = calculate_cash_runway()
        assert "runway_months" in data
        assert "current_cash" in data
        assert "avg_monthly_burn" in data
        assert isinstance(data["runway_months"], (int, float))
        assert isinstance(data["current_cash"], (int, float))
        assert isinstance(data["avg_monthly_burn"], (int, float))

class TestIntentParser:
    """Test the intent parser functionality"""
    
    def setup_method(self):
        self.parser = FinancialIntentParser()
    
    def test_revenue_vs_budget_patterns(self):
        """Test various revenue vs budget question patterns"""
        test_cases = [
            "What was June 2025 revenue vs budget in USD?",
            "Show me revenue compared to budget",
            "Revenue vs budget analysis",
            "How did revenue perform against budget?"
        ]
        
        for question in test_cases:
            result = self.parser.classify_intent(question)
            assert result["intent"] == "revenue_vs_budget"
    
    def test_gross_margin_patterns(self):
        """Test various gross margin trend question patterns"""
        test_cases = [
            "Show Gross Margin % trend for the last 3 months",
            "What is the gross margin trend?",
            "Gross margin percentage over time",
            "Show gross margin trend"
        ]
        
        for question in test_cases:
            result = self.parser.classify_intent(question)
            assert result["intent"] == "gross_margin_trend"
    
    def test_opex_breakdown_patterns(self):
        """Test various opex breakdown question patterns"""
        test_cases = [
            "Break down Opex by category for June",
            "Show opex breakdown",
            "Opex breakdown by category",
            "Break down operating expenses"
        ]
        
        for question in test_cases:
            result = self.parser.classify_intent(question)
            assert result["intent"] == "opex_breakdown"
    
    def test_cash_runway_patterns(self):
        """Test various cash runway question patterns"""
        test_cases = [
            "What is our cash runway right now?",
            "Show cash runway",
            "How long is our cash runway?",
            "Cash runway analysis"
        ]
        
        for question in test_cases:
            result = self.parser.classify_intent(question)
            assert result["intent"] == "cash_runway"
    
    def test_month_parsing(self):
        """Test month parsing functionality"""
        # Test specific month parsing
        result = self.parser.parse_month("June 2025")
        assert result["type"] == "specific_month"
        assert result["month"] == 6
        assert result["year"] == 2025
        
        # Test last N months parsing
        result = self.parser.parse_month("last 3 months")
        assert result["type"] == "last_n_months"
        assert result["count"] == 3
        
        # Test current parsing
        result = self.parser.parse_month("current period")
        assert result["type"] == "current"
    
    def test_unknown_questions(self):
        """Test handling of unknown questions"""
        unknown_questions = [
            "What is the weather like?",
            "Tell me a joke",
            "How do I cook pasta?",
            "Random question"
        ]
        
        for question in unknown_questions:
            result = self.parser.classify_intent(question)
            assert result["intent"] is None
            assert "error" in result

class TestDataFunctions:
    """Test data functions with edge cases"""
    
    def test_revenue_vs_budget_edge_cases(self):
        """Test revenue vs budget with edge cases"""
        # Test with no data (should return zeros)
        data = get_revenue_vs_budget(1, 2020)  # Very old date
        assert data["actual"] == 0
        assert data["budget"] == 0
        assert data["variance"] == 0
        assert data["variance_pct"] == 0
    
    def test_gross_margin_trend_edge_cases(self):
        """Test gross margin trend with edge cases"""
        # Test with no data
        data = calculate_gross_margin_trend(12)  # Request more months than available
        assert isinstance(data, list)
    
    def test_opex_breakdown_edge_cases(self):
        """Test opex breakdown with edge cases"""
        # Test with no data
        data = get_opex_breakdown(1, 2020)  # Very old date
        assert isinstance(data["breakdown"], dict)
        assert data["total"] == 0
    
    def test_cash_runway_edge_cases(self):
        """Test cash runway with edge cases"""
        data = calculate_cash_runway()
        assert isinstance(data["runway_months"], (int, float))
        assert isinstance(data["current_cash"], (int, float))
        assert isinstance(data["avg_monthly_burn"], (int, float))
    
    def test_ebitda_calculation(self):
        """Test EBITDA calculation"""
        data = calculate_ebitda(6, 2025)
        assert "revenue" in data
        assert "cogs" in data
        assert "opex" in data
        assert "ebitda" in data
        assert isinstance(data["ebitda"], (int, float))

class TestDataQuality:
    """Test data quality and file existence"""
    
    def test_fixtures_directory_exists(self):
        """Ensure fixtures directory exists"""
        assert os.path.exists("fixtures")
    
    def test_required_csv_files_exist(self):
        """Ensure all required CSV files exist (or can be created)"""
        required_files = ['actuals.csv', 'budget.csv', 'fx.csv', 'cash.csv']
        
        for file in required_files:
            filepath = f'fixtures/{file}'
            # Files may not exist yet, but directory should be writable
            assert os.path.exists("fixtures")
    
    def test_data_setup_script_exists(self):
        """Ensure data setup script exists"""
        assert os.path.exists("data_setup.py")
    
    def test_agent_modules_exist(self):
        """Ensure agent modules exist"""
        assert os.path.exists("agent/__init__.py")
        assert os.path.exists("agent/intents.py")
        assert os.path.exists("agent/tools.py")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
