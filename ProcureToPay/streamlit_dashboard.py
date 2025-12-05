import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import random

# Page config
st.set_page_config(
    page_title="P2P Exception Management",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"
MAX_FEEDBACK_ATTEMPTS = 3

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .severity-high {
        color: #ff4b4b;
        font-weight: bold;
    }
    .severity-medium {
        color: #ffa500;
        font-weight: bold;
    }
    .severity-low {
        color: #00cc00;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'session_id' not in st.session_state:
    st.session_state.session_id = None
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'feedback_history' not in st.session_state:
    st.session_state.feedback_history = []


def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def run_analysis(invoice_number=None, po_number=None):
    """Run P2P analysis"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/analyze",
            json={
                "invoice_number": invoice_number,
                "po_number": po_number
            },
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Failed to connect to API: {str(e)}")
        return None


def submit_feedback(session_id, feedback):
    """Submit user feedback"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/feedback",
            json={
                "session_id": session_id,
                "feedback": feedback
            },
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to submit feedback: {str(e)}")
        return None


def get_mock_data():
    """Generate mock data for dashboard when API is not available"""
    return {
        "total_exceptions": 47,
        "blocked_invoices": 23,
        "high_severity": 12,
        "resolution_rate": 78.5,
        "exceptions": [
            {"type": "amount_mismatch", "count": 15, "severity": "high"},
            {"type": "payment_delay", "count": 18, "severity": "high"},
            {"type": "quantity_mismatch", "count": 8, "severity": "medium"},
            {"type": "new_vendor", "count": 6, "severity": "low"}
        ]
    }


# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/150x50/1f77b4/ffffff?text=P2P+System", use_container_width=True)
    st.title("Navigation")
    
    page = st.radio(
        "Select Page",
        ["🏠 Dashboard", "🔍 Analysis", "📈 Trends", "⚙️ Settings"]
    )
    
    st.divider()
    
    # API Status
    api_status = check_api_health()
    status_color = "🟢" if api_status else "🔴"
    st.write(f"{status_color} API Status: {'Connected' if api_status else 'Disconnected'}")
    
    if not api_status:
        st.warning("API is not running. Start the FastAPI server:\n```python main.py```")


# Main Content
if page == "🏠 Dashboard":
    st.markdown('<div class="main-header">📊 P2P Exception Management Dashboard</div>', unsafe_allow_html=True)
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    mock_data = get_mock_data()
    
    with col1:
        st.metric(
            label="Total Exceptions",
            value=mock_data["total_exceptions"],
            delta="-5 from last week"
        )
    
    with col2:
        st.metric(
            label="Blocked Invoices",
            value=mock_data["blocked_invoices"],
            delta="-3 from last week"
        )
    
    with col3:
        st.metric(
            label="High Severity",
            value=mock_data["high_severity"],
            delta="+2 from last week",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            label="Resolution Rate",
            value=f"{mock_data['resolution_rate']}%",
            delta="+5.2%"
        )
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Exception Types Distribution")
        
        # Create pie chart
        exception_df = pd.DataFrame(mock_data["exceptions"])
        fig = px.pie(
            exception_df,
            values='count',
            names='type',
            title="Exception Categories",
            color_discrete_sequence=px.colors.sequential.RdBu
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Severity Breakdown")
        
        # Create bar chart
        severity_data = {
            'Severity': ['High', 'Medium', 'Low'],
            'Count': [12, 18, 17]
        }
        fig = px.bar(
            severity_data,
            x='Severity',
            y='Count',
            color='Severity',
            color_discrete_map={'High': '#ff4b4b', 'Medium': '#ffa500', 'Low': '#00cc00'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Recent Exceptions Table
    st.subheader("Recent Exceptions")
    recent_exceptions = pd.DataFrame({
        'Invoice': ['INV_3015', 'INV_3012', 'INV_3008', 'INV_3020', 'INV_3005'],
        'Type': ['Amount Mismatch', 'Payment Delay', 'Quantity Mismatch', 'Payment Delay', 'Amount Mismatch'],
        'Severity': ['High', 'High', 'Medium', 'High', 'Medium'],
        'Detected': ['2 hours ago', '5 hours ago', '1 day ago', '1 day ago', '2 days ago'],
        'Status': ['Open', 'Open', 'In Progress', 'Open', 'Resolved']
    })
    st.dataframe(recent_exceptions, use_container_width=True)


elif page == "🔍 Analysis":
    st.markdown('<div class="main-header">🔍 Run Root Cause Analysis</div>', unsafe_allow_html=True)
    
    # Input form
    col1, col2 = st.columns(2)
    
    with col1:
        invoice_number = st.text_input("Invoice Number (optional)", placeholder="e.g., INV_3015")
    
    with col2:
        po_number = st.text_input("PO Number (optional)", placeholder="e.g., PO_1015")
    
    if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
        with st.spinner("Running multi-agent analysis..."):
            result = run_analysis(invoice_number, po_number)
            
            if result:
                st.session_state.analysis_result = result
                st.session_state.session_id = result.get("data", {}).get("session_id")
                st.success("Analysis completed!")
    
    # Display results
    if st.session_state.analysis_result:
        st.divider()
        
        result = st.session_state.analysis_result
        data = result.get("data", {})
        
        # Anomalies
        st.subheader("🚨 Detected Anomalies")
        anomalies = data.get("anomalies", [])
        
        if anomalies:
            for i, anomaly in enumerate(anomalies):
                severity = anomaly.get("severity", "low")
                severity_class = f"severity-{severity}"
                
                with st.expander(f"Anomaly {i+1}: {anomaly.get('type', 'Unknown')}"):
                    st.markdown(f"**Severity:** <span class='{severity_class}'>{severity.upper()}</span>", unsafe_allow_html=True)
                    st.write(f"**Description:** {anomaly.get('description', 'N/A')}")
                    
                    # Show additional details
                    for key, value in anomaly.items():
                        if key not in ['type', 'severity', 'description']:
                            st.write(f"**{key.replace('_', ' ').title()}:** {value}")
        else:
            st.info("No anomalies detected")
        
        # Root Cause
        st.subheader("🔎 Root Cause Analysis")
        root_cause = data.get("root_cause")
        if root_cause:
            st.info(root_cause)
        
        # Forecast
        st.subheader("📈 Risk Forecast")
        forecast = data.get("forecast")
        if forecast:
            st.warning(forecast)
        
        # Recommendations
        st.subheader("💡 Recommendations")
        recommendations = data.get("recommendations")
        if recommendations:
            st.success(recommendations)
        
        # Replace the feedback section in streamlit_dashboard.py (around line 200-230)

        # Feedback section
        st.divider()
        st.subheader("📝 Provide Feedback")
        
        feedback = st.text_area(
            "Are these recommendations helpful? Any concerns or additional context?",
            placeholder="Enter your feedback here... (e.g., 'Can you include the invoice numbers in the forecast?')",
            key="feedback_input"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("Submit Feedback", type="primary"):
                if feedback:
                    with st.spinner("Processing your feedback and re-analyzing..."):
                        feedback_result = submit_feedback(st.session_state.session_id, feedback)
                        
                        if feedback_result:
                            st.success("✅ Feedback processed! Updated analysis below:")
                            
                            # Store updated result
                            st.session_state.analysis_result = {
                                "status": "completed",
                                "data": feedback_result.get("data", {}),
                                "messages": feedback_result.get("messages", [])
                            }
                            
                            # Add to history
                            st.session_state.feedback_history.append({
                                "timestamp": datetime.now().isoformat(),
                                "feedback": feedback,
                                "satisfied": feedback_result.get("satisfied", False)
                            })
                            
                            # Show updated results
                            updated_data = feedback_result.get("data", {})
                            
                            # Display updated sections
                            if updated_data.get("forecast"):
                                st.subheader("🔄 Updated Forecast")
                                st.info(updated_data["forecast"])
                            
                            if updated_data.get("recommendations"):
                                st.subheader("🔄 Updated Recommendations")
                                st.success(updated_data["recommendations"])
                            
                            # Show feedback count
                            feedback_count = feedback_result.get("feedback_count", 0)
                            if feedback_count >= MAX_FEEDBACK_ATTEMPTS:
                                st.warning(f"Maximum feedback attempts ({MAX_FEEDBACK_ATTEMPTS}) reached.")
                            else:
                                st.info(f"Feedback iteration: {feedback_count}/{MAX_FEEDBACK_ATTEMPTS}")
                            
                            # Force rerun to update the main display
                            st.rerun()
                else:
                    st.warning("Please enter feedback")
        
        # Show feedback history
        if st.session_state.feedback_history:
            st.divider()
            st.subheader("📜 Feedback History")
            for i, fb in enumerate(st.session_state.feedback_history, 1):
                with st.expander(f"Feedback #{i} - {fb['timestamp'][:19]}"):
                    st.write(f"**Your feedback:** {fb['feedback']}")
                    status = "✅ Satisfied" if fb['satisfied'] else "🔄 Needs refinement"
                    st.write(f"**Status:** {status}")


elif page == "📈 Trends":
    st.markdown('<div class="main-header">📈 Exception Trends</div>', unsafe_allow_html=True)
    
    # Time series chart
    st.subheader("Exception Trends Over Time")
    
    # Generate mock time series data
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    trend_data = pd.DataFrame({
        'Date': dates,
        'High Severity': [random.randint(3, 8) for _ in range(30)],
        'Medium Severity': [random.randint(5, 12) for _ in range(30)],
        'Low Severity': [random.randint(4, 10) for _ in range(30)]
    })
    
    import random
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend_data['Date'], y=trend_data['High Severity'], 
                            name='High', line=dict(color='#ff4b4b', width=2)))
    fig.add_trace(go.Scatter(x=trend_data['Date'], y=trend_data['Medium Severity'], 
                            name='Medium', line=dict(color='#ffa500', width=2)))
    fig.add_trace(go.Scatter(x=trend_data['Date'], y=trend_data['Low Severity'], 
                            name='Low', line=dict(color='#00cc00', width=2)))
    
    fig.update_layout(title='Daily Exception Count by Severity', xaxis_title='Date', yaxis_title='Count')
    st.plotly_chart(fig, use_container_width=True)
    
    # Vendor performance
    st.subheader("Vendor Performance")
    
    vendor_data = pd.DataFrame({
        'Vendor': ['VEN_001', 'VEN_002', 'VEN_003', 'NEW_VEN_004'],
        'Exception Rate (%)': [8.5, 12.3, 5.2, 18.7],
        'Total Invoices': [145, 98, 203, 34],
        'Avg Days Overdue': [5.2, 12.8, 2.1, 24.5]
    })
    
    st.dataframe(vendor_data, use_container_width=True)


elif page == "⚙️ Settings":
    st.markdown('<div class="main-header">⚙️ System Settings</div>', unsafe_allow_html=True)
    
    st.subheader("API Configuration")
    
    api_url = st.text_input("API Base URL", value=API_BASE_URL)
    
    st.subheader("Notification Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.checkbox("Email notifications for high severity", value=True)
        st.checkbox("Slack notifications", value=False)
    
    with col2:
        st.checkbox("Daily summary report", value=True)
        st.checkbox("Weekly trends report", value=True)
    
    st.subheader("Threshold Configuration")
    
    amount_threshold = st.slider("Amount Mismatch Threshold (%)", 0, 20, 5)
    days_overdue_threshold = st.slider("Days Overdue Alert", 0, 90, 30)
    
    if st.button("Save Settings", type="primary"):
        st.success("Settings saved successfully!")


# Footer
st.divider()
st.caption("P2P Exception Management System v1.0 | Powered by LangGraph + FastMCP + ML")