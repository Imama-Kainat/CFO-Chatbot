# CFO Copilot 📊

AI-powered financial analysis assistant that answers CFO questions from Excel data and generates board-ready reports with charts.

---

## 🚀 Demo Video  
📹 [Watch the Demo](https://drive.google.com/file/d/1nBSYmGFD5H7qID052fPPX3xyNkemaOY9/view?usp=sharing)  

---

## 📂 GitHub Repository  
🔗 [CFO Chatbot – Source Code](https://github.com/Imama-Kainat/CFO-Chatbot)  

---

## 🌐 Live Application (Deployed Link)  
🟢 [Try the Chatbot](https://cfo-chatbot-mamainataki.streamlit.app/)  

---

## 🤗 Hugging Face Space  
🔗 [Hugging Face – CFO Chatbot](https://huggingface.co/spaces/MamaiNataki/CFO-Chatbot)  


## Quick Start

1. **Setup Environment**
   ```bash
   git clone https://github.com/ZainabEman/CFO-Chatbot
   cd cfo-copilot
   pip install -r requirements.txt
   ```

2. **Prepare Data** (CRITICAL FIRST STEP)
   ```bash
   # Make sure data.xlsx is in the project root directory
   python data_setup.py
   ```
   
   This will:
   - 🔍 Inspect the Excel file structure
   - 📊 Extract all sheets to CSV files in `fixtures/`
   - ✅ Validate data quality and column formats
   - 🔧 Normalize dates and account categories
   - 📋 Provide detailed setup summary

3. **Run Application**
   ```bash
   streamlit run app.py
   ```

4. **Run Tests**
   ```bash
   pytest -v
   ```

## 📊 Data Requirements

**Expected Excel Structure:**
- 📁 **File**: `data.xlsx` in project root
- 📋 **Sheets**: `actuals`, `budget`, `fx`, `cash`
- 📊 **Flexible**: Handles various column naming conventions
- 🔧 **Auto-normalization**: Converts dates and standardizes formats

**If you encounter data issues:**
1. Run `python data_setup.py` to see detailed structure analysis
2. Check the console output for column mapping suggestions
3. Ensure your Excel file contains the required financial data
4. Contact support if column names don't match expected patterns

## Sample Questions
- "What was June 2025 revenue vs budget in USD?"
- "Show Gross Margin % trend for the last 3 months."
- "Break down Opex by category for June."
- "What is our cash runway right now?"

## Architecture
- **Intent Classification**: Rule-based parsing with entity extraction
- **Data Processing**: Pandas-based financial calculations
- **Visualization**: Plotly charts optimized for board presentations
- **UI**: Executive-grade Streamlit interface with custom CSS
- **PDF Export**: Professional report generation with ReportLab

## 🎯 Features
✅ **Zero external API costs** - completely local processing  
✅ **Executive dashboard** - live metrics with status indicators  
✅ **Board-ready visualizations** - professional Plotly charts  
✅ **PDF export functionality** - one-click executive reports  
✅ **Awesome UI/UX** - gradient styling, hover effects, responsive design  
✅ **Comprehensive test coverage** - all sample questions validated  
✅ **Real-time data refresh** - manual cache clearing capability  
✅ **Professional branding** - consistent executive color scheme  

## 📄 PDF Export
The app includes a professional PDF export feature that generates:
- **Revenue vs Budget Analysis** - detailed performance metrics
- **Operating Expenses Breakdown** - category-wise spending analysis  
- **Cash Runway Analysis** - burn rate and runway calculations
- **Executive Summary** - key insights and recommendations

Access via the sidebar: `📄 Export Executive Report` → `⬇️ Download PDF Report`

## Project Structure
```
cfo-copilot/
├── README.md              # Complete setup instructions  
├── requirements.txt       # Minimal, pinned dependencies
├── app.py                # Streamlit UI (chat + charts)
├── data_setup.py         # Excel→CSV conversion (run once)
├── agent/
│   ├── __init__.py
│   ├── intents.py        # Regex router + month parsing
│   └── tools.py          # Deterministic finance functions + data loading
├── fixtures/             # Generated CSV files (mirroring Excel)
│   ├── actuals.csv       # month, entity, account_category, amount, currency, amount_usd
│   ├── budget.csv        # month, entity, account_category, amount, currency, amount_usd  
│   ├── fx.csv           # month, currency, rate_to_usd
│   └── cash.csv         # month, entity, cash_usd
└── tests/
    └── test_sample_questions.py   # Smoke tests for math & routing
```

## Dependencies
- **Core**: `streamlit`, `pandas`, `plotly` for main functionality
- **Data**: `openpyxl`, `python-dateutil` for Excel processing  
- **Testing**: `pytest` for comprehensive test coverage
- **PDF Export**: `reportlab` for professional PDF generation
- **No ML libraries**: Fast installation, no version conflicts

## Key Metrics Supported
1. **Revenue vs Budget** - Actual vs planned revenue analysis
2. **Gross Margin Trend** - Profitability analysis over time
3. **Operating Expenses Breakdown** - Category-wise spending analysis
4. **Cash Runway** - Burn rate and runway calculations
5. **EBITDA** - Earnings before interest, taxes, depreciation, and amortization

## Troubleshooting

### Data Issues
- **Excel file not found**: Ensure `data.xlsx` is in the project root
- **Missing sheets**: Check that your Excel file has `actuals`, `budget`, `fx`, and `cash` sheets
- **Column naming**: The system is flexible with column names, but run `data_setup.py` to see what was detected

### Application Issues
- **Import errors**: Make sure all dependencies are installed with `pip install -r requirements.txt`
- **Data not loading**: Run `python data_setup.py` first to extract data from Excel
- **Charts not displaying**: Check that the data contains the required account categories

### Performance
- **Slow responses**: The system uses caching for optimal performance
- **Memory usage**: Large Excel files are processed efficiently with pandas
- **Response time**: All queries should complete in under 2 seconds

## Development

### Running Tests
```bash
# Run all tests
pytest -v

# Run specific test file
pytest tests/test_sample_questions.py -v

# Run with coverage
pytest --cov=agent tests/
```

### Code Structure
- `agent/intents.py`: Intent classification and month parsing
- `agent/tools.py`: Financial calculation functions
- `app.py`: Streamlit UI and PDF export
- `data_setup.py`: Excel to CSV conversion and validation

### Adding New Metrics
1. Add intent pattern in `agent/intents.py`
2. Implement calculation function in `agent/tools.py`
3. Add chart creation in `app.py`
4. Update tests in `tests/test_sample_questions.py`

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Support
For issues and questions:
1. Check the troubleshooting section above
2. Run `python data_setup.py` to diagnose data issues
3. Check the test suite with `pytest -v`
4. Review the console output for detailed error messages

---

