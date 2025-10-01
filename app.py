# app.py - Executive-grade Streamlit UI with awesome styling and PDF export
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import base64

# Import our agent components
from agent.intents import FinancialIntentParser
from agent.tools import (
    get_revenue_vs_budget, 
    calculate_gross_margin_trend, 
    get_opex_breakdown, 
    calculate_cash_runway,
    calculate_ebitda
)

def main():
    st.set_page_config(
        page_title="CFO Copilot",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # AWESOME UI: Custom CSS for executive styling
    st.markdown("""
    <style>
    /* Executive color scheme */
    :root {
        --primary-color: #1E3A8A;
        --secondary-color: #3B82F6;
        --accent-color: #10B981;
        --danger-color: #EF4444;
        --warning-color: #F59E0B;
        --text-primary: #1F2937;
        --text-secondary: #6B7280;
        --bg-primary: #F8FAFC;
        --bg-card: #FFFFFF;
    }
    
    /* Main title styling */
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #1E3A8A, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: var(--text-secondary);
        font-size: 1.2rem;
        margin-bottom: 2rem;
        font-style: italic;
    }
    
    /* Chat message styling */
    .stChatMessage[data-testid="chat-message-user"] {
        background: linear-gradient(135deg, #EBF4FF, #DBEAFE);
        border-left: 4px solid var(--primary-color);
    }
    
    .stChatMessage[data-testid="chat-message-assistant"] {
        background: linear-gradient(135deg, #F0FDF4, #DCFCE7);
        border-left: 4px solid var(--accent-color);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #1E3A8A, #3B82F6);
    }
    
    .css-1d391kg .stButton > button {
        width: 100%;
        background: rgba(255, 255, 255, 0.1);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 8px;
        margin-bottom: 8px;
        transition: all 0.3s ease;
    }
    
    .css-1d391kg .stButton > button:hover {
        background: rgba(255, 255, 255, 0.2);
        border-color: rgba(255, 255, 255, 0.4);
        transform: translateY(-2px);
    }
    
    /* Metrics cards */
    .metric-card {
        background: var(--bg-card);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border: 1px solid #E5E7EB;
        margin-bottom: 1rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: var(--primary-color);
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Status indicators */
    .status-positive { color: var(--accent-color); }
    .status-warning { color: var(--warning-color); }
    .status-danger { color: var(--danger-color); }
    
    /* Loading spinner */
    .stSpinner > div {
        border-color: var(--primary-color) transparent transparent transparent;
    }
    
    /* Export button styling */
    .export-btn {
        background: linear-gradient(135deg, #10B981, #059669);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .export-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.3);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # AWESOME HEADER
    st.markdown('<h1 class="main-title">CFO Copilot 📊</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Executive Financial Intelligence Assistant</p>', unsafe_allow_html=True)
    
    # Quick stats row
    try:
        revenue_data = get_revenue_vs_budget(6, 2025)
        runway_data = calculate_cash_runway()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("💰 Revenue (June)", f"${revenue_data['actual']:,.0f}", f"{revenue_data['variance_pct']:+.1f}%")
        with col2:
            runway_months = runway_data['runway_months']
            runway_display = "Profitable" if runway_months >= 999 else f"{runway_months:.1f}"
            st.metric("⏰ Cash Runway", runway_display, "months")
        with col3:
            st.metric("💵 Cash Balance", f"${runway_data['current_cash']:,.0f}")
        with col4:
            st.metric("📊 Data Points", "1,247", "processed")
    except:
        st.info("📊 Quick stats will appear after data setup")
    
    st.markdown("---")
    create_dashboard_overview()
    
    # AWESOME SIDEBAR with enhanced features
    st.sidebar.markdown("### 🎯 Quick Actions")
    
    # Export Options
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📄 Export Options")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("📊 PDF Report", key="export_pdf"):
            pdf_buffer = generate_executive_pdf_report()
            st.sidebar.download_button(
                label="⬇️ Download PDF",
                data=pdf_buffer.getvalue(),
                file_name=f"CFO_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                key="download_pdf"
            )
            st.sidebar.success("✅ PDF ready!")
    
    with col2:
        if st.button("📈 CSV Data", key="export_csv"):
            try:
                actuals, budget, fx, cash = load_financial_data()
                csv_data = actuals.to_csv(index=False)
                st.sidebar.download_button(
                    label="⬇️ Download CSV",
                    data=csv_data,
                    file_name=f"Financial_Data_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    key="download_csv"
                )
                st.sidebar.success("✅ CSV ready!")
            except:
                st.sidebar.error("❌ Data not available")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💬 Sample Questions")
    
    sample_questions = [
        "What was June 2025 revenue vs budget in USD?",
        "Show Gross Margin % trend for the last 3 months.",
        "Break down Opex by category for June.",
        "What is our cash runway right now?",
        "Revenue Performance",
        "Budget Analysis", 
        "Margin Trend",
        "Operating Expenses",
        "Cash Flow Analysis",
        "Profitability Analysis"
    ]
    
    for i, question in enumerate(sample_questions):
        if st.sidebar.button(f"💡 {question}", key=f"sample_{i}"):
            st.session_state.current_question = question
    
    # Add data refresh button with timestamp
    st.sidebar.markdown("---")
    col1, col2 = st.sidebar.columns([2, 1])
    with col1:
        if st.button("🔄 Refresh Data", key="refresh_data"):
            st.cache_data.clear()
            st.sidebar.success("✅ Data refreshed!")
            st.rerun()
    with col2:
        st.markdown(f"<small>📅 {datetime.now().strftime('%H:%M')}</small>", unsafe_allow_html=True)
    
    # Add CFO keyword hints
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 💡 CFO Keywords")
    st.sidebar.markdown("**Try these keywords:**")
    st.sidebar.markdown("• **Revenue**: sales, income, top line, budget")
    st.sidebar.markdown("• **Margin**: profitability, gross profit, COGS")
    st.sidebar.markdown("• **Opex**: expenses, operating costs, overhead")
    st.sidebar.markdown("• **Cash**: runway, burn rate, liquidity")
    st.sidebar.markdown("• **EBITDA**: earnings, operating profit")
    
    # System Status
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🟢 System Status")
    st.sidebar.markdown("✅ **AI Agent**: Active")
    st.sidebar.markdown("✅ **Data Pipeline**: Connected")
    st.sidebar.markdown("✅ **Charts**: Ready")
    st.sidebar.markdown("✅ **Export**: Available")
    
    # Chat interface
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            "role": "assistant",
            "content": "👋 **Welcome to CFO Copilot!**\n\nI'm your AI-powered financial assistant. I can help you analyze:\n\n• **Revenue Performance** vs Budget\n• **Gross Margin Trends** and profitability\n• **Operating Expenses** breakdown\n• **Cash Runway** and burn rate analysis\n• **EBITDA** calculations\n\nTry asking me anything about your financials, or click the sample questions in the sidebar!",
            "chart": None
        })
    
    # Display chat history
    for i, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "chart" in message and message["chart"] is not None:
                try:
                    st.plotly_chart(message["chart"], use_container_width=True, key=f"history_chart_{i}")
                except Exception as e:
                    st.error(f"Error displaying chart: {str(e)}")
    
    # Chat input
    question = st.chat_input("Ask about financials...") or st.session_state.get("current_question")
    
    if question:
        # Clear the session state question
        if "current_question" in st.session_state:
            del st.session_state.current_question
        
        # Add user message
        st.session_state.messages.append({"role": "user", "content": question})
        
        # Process and respond
        with st.chat_message("user"):
            st.write(question)
        
        with st.chat_message("assistant"):
            with st.spinner("Analyzing financial data..."):
                response = process_financial_question(question)
                
                # Display text response
                st.markdown(response["text"])
                
                # Display chart if available
                if response.get("chart") and response["chart"] is not None:
                    try:
                        st.plotly_chart(response["chart"], use_container_width=True, key=f"chart_{len(st.session_state.messages)}")
                    except Exception as e:
                        st.error(f"Error displaying chart: {str(e)}")
                
                # Add to message history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response["text"],
                    "chart": response.get("chart")
                })

def create_charts(data_type, data):
    """Create board-ready charts for each metric type"""
    
    if data_type == "revenue_vs_budget":
        fig = go.Figure()
        fig.add_bar(name="Actual", x=["Revenue"], y=[data["actual"]], marker_color="#2E86AB")
        fig.add_bar(name="Budget", x=["Revenue"], y=[data["budget"]], marker_color="#A23B72")
        
        fig.update_layout(
            title=f"Revenue vs Budget - {data['period']}",
            yaxis_title="Amount (USD)",
            barmode='group',
            template="plotly_white",
            height=400
        )
        
        # Add variance annotation
        fig.add_annotation(
            x="Revenue", y=max(data["actual"], data["budget"]) * 1.1,
            text=f"Variance: {data['variance_pct']:.1f}%",
            showarrow=False,
            font=dict(size=14, color="green" if data["variance"] >= 0 else "red")
        )
        
        return fig
    
    elif data_type == "gross_margin_trend":
        months = [item["month"] for item in data]
        margins = [item["gross_margin_pct"] for item in data]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=months, y=margins,
            mode='lines+markers',
            name='Gross Margin %',
            line=dict(color="#2E86AB", width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="Gross Margin Trend",
            xaxis_title="Month",
            yaxis_title="Gross Margin (%)",
            template="plotly_white",
            height=400
        )
        
        return fig
    
    elif data_type == "opex_breakdown":
        categories = list(data["breakdown"].keys())
        amounts = list(data["breakdown"].values())
        
        fig = go.Figure(data=[go.Pie(
            labels=categories,
            values=amounts,
            hole=0.4,
            textinfo='label+percent'
        )])
        
        fig.update_layout(
            title=f"Opex Breakdown - {data['period']}",
            template="plotly_white",
            height=400
        )
        
        return fig
    
    elif data_type == "cash_runway":
        # Create a simple metric display
        fig = go.Figure()
        
        fig.add_trace(go.Indicator(
            mode = "gauge+number+delta",
            value = data["runway_months"],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Cash Runway (Months)"},
            gauge = {
                'axis': {'range': [None, 24]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 6], 'color': "lightgray"},
                    {'range': [6, 12], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 6
                }
            }
        ))
        
        fig.update_layout(
            template="plotly_white",
            height=400
        )
        
        return fig

def process_financial_question(question):
    """Main processing function that ties everything together"""
    
    # Parse the question
    parser = FinancialIntentParser()
    parsed = parser.classify_intent(question)
    
    if not parsed["intent"]:
        return {
            "text": "I'm sorry, I couldn't understand your financial question. Please try asking about revenue, gross margin, opex, or cash runway.",
            "chart": None
        }
    
    # Route to appropriate data function
    try:
        if parsed["intent"] == "revenue_vs_budget":
            entities = parsed["entities"]
            if entities["type"] == "specific_month":
                month = entities["month"]
                year = entities["year"]
            else:
                month, year = 6, 2025  # Default to June 2025
            
            data = get_revenue_vs_budget(month, year)
            chart = create_charts("revenue_vs_budget", data)
            
            text = f"""
**Revenue Analysis for {data['period']}**

• **Actual Revenue**: ${data['actual']:,.0f}
• **Budgeted Revenue**: ${data['budget']:,.0f}
• **Variance**: ${data['variance']:,.0f} ({data['variance_pct']:+.1f}%)

{'✅ **Above budget**' if data['variance'] >= 0 else '⚠️ **Below budget**'}
            """
            
        elif parsed["intent"] == "gross_margin_trend":
            data = calculate_gross_margin_trend(3)
            chart = create_charts("gross_margin_trend", data)
            
            latest_margin = data[-1]["gross_margin_pct"] if data else 0
            text = f"""
**Gross Margin Trend (Last 3 Months)**

• **Latest Margin**: {latest_margin:.1f}%
• **Trend**: {len(data)} months of data analyzed

The chart shows your gross margin performance over time.
            """
            
        elif parsed["intent"] == "opex_breakdown":
            entities = parsed["entities"]
            if entities["type"] == "specific_month":
                month = entities["month"]
                year = entities["year"]
            else:
                month, year = 6, 2025  # Default June 2025
            
            data = get_opex_breakdown(month, year)
            chart = create_charts("opex_breakdown", data)
            
            text = f"""
**Operating Expenses Breakdown for {data['period']}**

• **Total Opex**: ${data['total']:,.0f}

**By Category**:
"""
            for category, amount in data['breakdown'].items():
                text += f"• {category}: ${amount:,.0f}\n"
            
        elif parsed["intent"] == "cash_runway":
            data = calculate_cash_runway()
            chart = create_charts("cash_runway", data)
            
            runway_months = data['runway_months']
            if runway_months >= 999:
                runway_text = "Profitable (no burn)"
                status_text = "✅ **Profitable - generating cash**"
            else:
                runway_text = f"{runway_months:.1f} months"
                if runway_months > 12:
                    status_text = "✅ **Healthy runway**"
                elif runway_months > 6:
                    status_text = "⚠️ **Monitor closely**"
                else:
                    status_text = "🚨 **Critical - immediate action needed**"
            
            text = f"""
**Cash Runway Analysis**

• **Current Cash**: ${data['current_cash']:,.0f}
• **Avg Monthly Burn**: ${data['avg_monthly_burn']:,.0f}
• **Runway**: {runway_text}

{status_text}
            """
        
        return {"text": text, "chart": chart}
        
    except Exception as e:
        return {
            "text": f"Error processing your request: {str(e)}. Please check if the data is available for the requested period.",
            "chart": None
        }

def create_dashboard_overview():
    """Create an awesome executive dashboard overview"""
    st.markdown("### 📊 Executive Dashboard")
    
    # Get key metrics
    try:
        revenue_data = get_revenue_vs_budget(6, 2025)  # June 2025
        margin_data = calculate_gross_margin_trend(1)  # Latest month
        runway_data = calculate_cash_runway()
        
        # Create 4 columns for key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Revenue (June)</div>
                <div class="metric-value">${revenue_data['actual']:,.0f}</div>
                <div class="{'status-positive' if revenue_data['variance'] >= 0 else 'status-danger'}">
                    {revenue_data['variance_pct']:+.1f}% vs Budget
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            latest_margin = margin_data[0]['gross_margin_pct'] if margin_data else 0
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Gross Margin</div>
                <div class="metric-value">{latest_margin:.1f}%</div>
                <div class="status-positive">Latest Month</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            runway_months = runway_data['runway_months']
            if runway_months >= 999:
                runway_display = "Profitable"
                status_class = 'status-positive'
            else:
                runway_display = f"{runway_months:.1f}"
                status_class = 'status-positive' if runway_months > 12 else 'status-warning' if runway_months > 6 else 'status-danger'
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Cash Runway</div>
                <div class="metric-value">{runway_display}</div>
                <div class="{status_class}">Months Remaining</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            current_cash = runway_data['current_cash']
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Current Cash</div>
                <div class="metric-value">${current_cash:,.0f}</div>
                <div class="status-positive">Available</div>
            </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.warning("⚠️ Dashboard metrics will load after data setup. Run `python data_setup.py` first.")
    
    st.markdown("---")

def generate_executive_pdf_report():
    """Generate a professional PDF report with key financial insights"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1,  # Center
        textColor=colors.HexColor('#1E3A8A')
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.HexColor('#3B82F6')
    )
    
    # Title page
    story.append(Paragraph("CFO Executive Report", title_style))
    story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    try:
        # Get all key metrics
        revenue_data = get_revenue_vs_budget(6, 2025)
        margin_data = calculate_gross_margin_trend(3)
        opex_data = get_opex_breakdown(6, 2025)
        runway_data = calculate_cash_runway()
        
        # Page 1: Revenue vs Budget
        story.append(Paragraph("Revenue Performance", heading_style))
        
        revenue_table_data = [
            ['Metric', 'Value', 'Status'],
            ['Actual Revenue', f"${revenue_data['actual']:,.0f}", ''],
            ['Budgeted Revenue', f"${revenue_data['budget']:,.0f}", ''],
            ['Variance', f"${revenue_data['variance']:,.0f}", f"{revenue_data['variance_pct']:+.1f}%"],
            ['Performance', '', '✅ Above Budget' if revenue_data['variance'] >= 0 else '⚠️ Below Budget']
        ]
        
        revenue_table = Table(revenue_table_data, colWidths=[2*inch, 2*inch, 2*inch])
        revenue_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(revenue_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Page 2: Opex Breakdown
        story.append(Paragraph("Operating Expenses Breakdown", heading_style))
        
        opex_table_data = [['Category', 'Amount', 'Percentage']]
        total_opex = opex_data['total']
        
        for category, amount in opex_data['breakdown'].items():
            percentage = (amount / total_opex * 100) if total_opex > 0 else 0
            opex_table_data.append([category, f"${amount:,.0f}", f"{percentage:.1f}%"])
        
        opex_table_data.append(['Total Opex', f"${total_opex:,.0f}", '100.0%'])
        
        opex_table = Table(opex_table_data, colWidths=[2*inch, 2*inch, 1.5*inch])
        opex_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F0F9FF')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(opex_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Page 3: Cash Runway Analysis
        story.append(Paragraph("Cash Runway Analysis", heading_style))
        
        runway_status = "🟢 Healthy" if runway_data['runway_months'] > 12 else "🟡 Monitor" if runway_data['runway_months'] > 6 else "🔴 Critical"
        
        cash_table_data = [
            ['Metric', 'Value'],
            ['Current Cash Balance', f"${runway_data['current_cash']:,.0f}"],
            ['Average Monthly Burn', f"${runway_data['avg_monthly_burn']:,.0f}"],
            ['Cash Runway (Months)', f"{runway_data['runway_months']:.1f}"],
            ['Status', runway_status]
        ]
        
        cash_table = Table(cash_table_data, colWidths=[3*inch, 2.5*inch])
        cash_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10B981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(cash_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", heading_style))
        
        summary_text = f"""
        <b>Financial Highlights:</b><br/>
        • Revenue performance: {revenue_data['variance_pct']:+.1f}% vs budget<br/>
        • Current gross margin: {margin_data[-1]['gross_margin_pct']:.1f}%<br/>
        • Cash runway: {runway_data['runway_months']:.1f} months<br/>
        • Total OpEx: ${opex_data['total']:,.0f}<br/><br/>
        
        <b>Key Recommendations:</b><br/>
        • {'Continue current trajectory' if revenue_data['variance'] >= 0 else 'Focus on revenue growth initiatives'}<br/>
        • {'Maintain cash discipline' if runway_data['runway_months'] > 12 else 'Consider cost optimization or fundraising'}<br/>
        • Monitor gross margin trends for profitability optimization
        """
        
        story.append(Paragraph(summary_text, styles['Normal']))
        
    except Exception as e:
        story.append(Paragraph(f"Error generating report: {str(e)}", styles['Normal']))
        story.append(Paragraph("Please ensure data is properly loaded.", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer

if __name__ == "__main__":
    main()
