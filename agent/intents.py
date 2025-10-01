# agent/intents.py - Rule-based intent classification with precise month parsing
import re
from datetime import datetime
import pandas as pd

class FinancialIntentParser:
    """Gold-path: Rule-based intent classification with precise month parsing"""
    
    def __init__(self):
        # Common CFO keywords and phrases
        self.cfo_keywords = {
            'revenue_vs_budget': [
                'revenue', 'sales', 'income', 'top line', 'revenue performance',
                'budget', 'forecast', 'planning', 'target', 'actual vs budget',
                'revenue vs budget', 'sales vs budget', 'budget variance',
                'revenue variance', 'budget performance', 'sales performance',
                'revenue analysis', 'budget analysis', 'financial performance'
            ],
            'gross_margin_trend': [
                'gross margin', 'margin', 'profitability', 'gross profit',
                'margin trend', 'margin analysis', 'profit margin',
                'gross margin trend', 'margin performance', 'profitability trend',
                'cost of goods sold', 'cogs', 'gross profit margin',
                'margin improvement', 'margin decline', 'profitability analysis'
            ],
            'opex_breakdown': [
                'opex', 'operating expenses', 'operating costs', 'expenses',
                'opex breakdown', 'expense breakdown', 'cost breakdown',
                'operating expense analysis', 'expense analysis', 'cost analysis',
                'sales marketing', 'research development', 'general administrative',
                'operations', 'overhead', 'operational costs', 'expense categories',
                'cost structure', 'expense structure', 'operating costs breakdown'
            ],
            'cash_runway': [
                'cash', 'cash flow', 'cash runway', 'runway', 'burn rate',
                'cash burn', 'cash position', 'liquidity', 'cash management',
                'cash analysis', 'cash flow analysis', 'runway analysis',
                'cash runway analysis', 'burn rate analysis', 'cash position analysis',
                'liquidity analysis', 'cash management analysis', 'funding runway',
                'cash reserves', 'working capital', 'cash balance'
            ],
            'ebitda': [
                'ebitda', 'earnings', 'profit', 'operating profit', 'operating income',
                'ebitda analysis', 'earnings analysis', 'profit analysis',
                'operating profit analysis', 'operating income analysis',
                'ebitda margin', 'operating margin', 'profit margin analysis'
            ]
        }
        
        # Create case-insensitive patterns
        self.patterns = {}
        for intent, keywords in self.cfo_keywords.items():
            self.patterns[intent] = self._create_pattern(keywords)
    
    def _create_pattern(self, keywords):
        """Create a pattern function for a list of keywords"""
        def pattern_func(question):
            q_lower = question.lower().strip()
            
            # Check for exact matches first
            if q_lower in [kw.lower() for kw in keywords]:
                return True
            
            # Check for keyword combinations
            keyword_matches = sum(1 for kw in keywords if kw.lower() in q_lower)
            
            # For single words, require exact match
            if len(q_lower.split()) == 1:
                return keyword_matches > 0
            
            # For phrases, require at least one keyword match
            return keyword_matches > 0
        
        return pattern_func
    
    def parse_month(self, text):
        """Extract month from text with multiple formats"""
        text_lower = text.lower()
        
        # Pattern 1: "last N months"
        last_months_match = re.search(r'last (\d+) months?', text_lower)
        if last_months_match:
            return {
                'type': 'last_n_months',
                'count': int(last_months_match.group(1))
            }
        
        # Pattern 2: "MonthName YYYY" (e.g., "June 2025")
        month_names = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        
        # Find month name and year
        for month_name, month_num in month_names.items():
            if month_name in text_lower:
                year_match = re.search(r'(20\d{2})', text)
                if year_match:
                    return {
                        'type': 'specific_month',
                        'month': month_num,
                        'year': int(year_match.group(1)),
                        'period': f"{year_match.group(1)}-{month_num:02d}"
                    }
                else:
                    # Default to current year if no year specified
                    current_year = datetime.now().year
                    return {
                        'type': 'specific_month',
                        'month': month_num,
                        'year': current_year,
                        'period': f"{current_year}-{month_num:02d}"
                    }
        
        return {'type': 'current'}
    
    def classify_intent(self, question):
        """Main classification function with priority handling"""
        q_lower = question.lower()
        
        # Find matching intent with priority scoring
        intent_scores = {}
        for intent, pattern_func in self.patterns.items():
            if pattern_func(q_lower):
                # Calculate score based on keyword specificity
                keywords = self.cfo_keywords[intent]
                score = sum(1 for kw in keywords if kw.lower() in q_lower)
                intent_scores[intent] = score
        
        if not intent_scores:
            return {
                'intent': None,
                'entities': {},
                'error': 'Could not understand the question. Try asking about revenue, gross margin, opex, or cash runway.'
            }
        
        # Select intent with highest score (most specific match)
        matched_intent = max(intent_scores.items(), key=lambda x: x[1])[0]
        
        # Extract month/time entities
        entities = self.parse_month(question)
        
        # Validate month requirement for certain intents
        if matched_intent in ['opex_breakdown', 'ebitda'] and entities['type'] == 'current':
            return {
                'intent': matched_intent,
                'entities': entities,
                'error': f'Please include a month for {matched_intent}, e.g., "June 2025".'
            }
        
        return {
            'intent': matched_intent,
            'entities': entities,
            'error': None
        }

# Usage example:
# parser = FinancialIntentParser()
# result = parser.classify_intent("What was June 2025 revenue vs budget in USD?")
# print(result)  # {'intent': 'revenue_vs_budget', 'entities': {'type': 'specific_month', 'month': 6, 'year': 2025}}
