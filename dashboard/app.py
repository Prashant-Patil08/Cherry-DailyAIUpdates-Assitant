"""Cherry AI - Streamlit Dashboard
Modern, interactive research dashboard with cards, metrics, and visualizations.
"""
import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
from config.settings import DB_PATH

# Page config
st.set_page_config(
    page_title="Cherry AI Research Dashboard",
    page_icon="🍒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 42px;
        font-weight: 800;
        color: #dc2626;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 18px;
        color: #64748b;
        margin-top: 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #334155;
    }
    .report-card {
        background: #1e293b;
        padding: 24px;
        border-radius: 12px;
        border-left: 4px solid #dc2626;
        margin-bottom: 16px;
    }
    .status-healthy { color: #10b981; }
    .status-warning { color: #f59e0b; }
    .status-error { color: #ef4444; }
</style>
""", unsafe_allow_html=True)

def load_data():
    """Load data from SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    
    # Reports
    reports = pd.read_sql("""
        SELECT id, created_at, report_type, metadata
        FROM reports
        ORDER BY id DESC
        LIMIT 50
    """, conn)
    
    # Repositories
    repos = pd.read_sql("""
        SELECT repo_name, stars, forks, language, snapshot_date
        FROM tracked_repos
        ORDER BY stars DESC
        LIMIT 50
    """, conn)
    
    # Models
    models = pd.read_sql("""
        SELECT model_id, downloads, likes, snapshot_date
        FROM tracked_models
        ORDER BY downloads DESC
        LIMIT 50
    """, conn)
    
    # Papers
    papers = pd.read_sql("""
        SELECT arxiv_id, title, published_date, snapshot_date
        FROM tracked_papers
        ORDER BY snapshot_date DESC
        LIMIT 50
    """, conn)
    
    # Execution log
    executions = pd.read_sql("""
        SELECT run_date, status, duration_seconds, items_collected
        FROM execution_log
        ORDER BY run_date DESC
        LIMIT 30
    """, conn)
    
    conn.close()
    return reports, repos, models, papers, executions

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/color/96/cherry.png", width=80)
    st.title("Cherry AI")
    st.markdown("**Research Intelligence System**")
    st.divider()
    
    st.subheader("Navigation")
    page = st.radio("", [
        "📊 Overview",
        "📰 Latest Report",
        "⭐ Repositories",
        "🤖 Models",
        "📄 Papers",
        "📈 Analytics",
        "⚙️ Settings"
    ])
    
    st.divider()
    st.caption("v2.0 | Built for Prashant")

# Load data
reports, repos, models, papers, executions = load_data()

# Main content
if page == "📊 Overview":
    st.markdown('<p class="main-header">🍒 Cherry AI Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Real-time AI Engineering Intelligence</p>', unsafe_allow_html=True)
    
    st.divider()
    
    # Key metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Total Reports",
            value=len(reports),
            delta=f"+{len(reports[reports['report_type']=='daily'])}" if len(reports) > 0 else "0"
        )
    
    with col2:
        st.metric(
            label="Tracked Repos",
            value=len(repos),
            delta=None
        )
    
    with col3:
        st.metric(
            label="Tracked Models",
            value=len(models),
            delta=None
        )
    
    with col4:
        st.metric(
            label="Tracked Papers",
            value=len(papers),
            delta=None
        )
    
    with col5:
        latest_exec = executions.iloc[0] if len(executions) > 0 else None
        status = "✅ Healthy" if latest_exec is not None and latest_exec['status'] == 'success' else "⚠️ Check"
        st.metric(
            label="System Status",
            value=status,
            delta=None
        )
    
    st.divider()
    
    # Latest report preview
    if len(reports) > 0:
        latest = reports.iloc[0]
        st.subheader("Latest Research Brief")
        
        with st.container():
            st.markdown(f"""
            <div class="report-card">
                <h4>Report #{latest['id']} | {latest['report_type'].title()} | {latest['created_at']}</h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Get full content
            conn = sqlite3.connect(DB_PATH)
            content = conn.execute(
                "SELECT content FROM reports WHERE id = ?", 
                (latest['id'],)
            ).fetchone()
            conn.close()
            
            if content and content[0]:
                # Show first 2000 chars
                st.markdown(content[0][:2000] + "...")
                
                if st.button("📖 Read Full Report", type="primary"):
                    st.markdown(content[0])
    
    # Quick stats charts
    st.divider()
    st.subheader("Collection Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if len(executions) > 0:
            st.line_chart(executions.set_index('run_date')['items_collected'])
    
    with col2:
        if len(repos) > 0:
            lang_counts = repos['language'].value_counts().head(10)
            st.bar_chart(lang_counts)

elif page == "📰 Latest Report":
    st.header("📰 Latest Research Brief")
    
    if len(reports) > 0:
        latest = reports.iloc[0]
        
        conn = sqlite3.connect(DB_PATH)
        content = conn.execute(
            "SELECT content, html_content FROM reports WHERE id = ?", 
            (latest['id'],)
        ).fetchone()
        conn.close()
        
        if content:
            tab1, tab2 = st.tabs(["📝 Markdown", "🌐 HTML Preview"])
            
            with tab1:
                st.markdown(content[0])
            
            with tab2:
                if content[1]:
                    st.components.v1.html(content[1], height=800, scrolling=True)
                else:
                    st.info("HTML version not available for this report")
    else:
        st.info("No reports generated yet. Run `python run.py` to create your first digest.")

elif page == "⭐ Repositories":
    st.header("⭐ GitHub Repository Tracking")
    
    if len(repos) > 0:
        st.dataframe(
            repos,
            use_container_width=True,
            column_config={
                "repo_name": st.column_config.TextColumn("Repository", width="large"),
                "stars": st.column_config.NumberColumn("⭐ Stars", format="%d"),
                "forks": st.column_config.NumberColumn("🍴 Forks", format="%d"),
                "language": st.column_config.TextColumn("Language"),
            }
        )
        
        # Star growth visualization
        st.subheader("Top Repositories by Stars")
        top_repos = repos.head(15)
        st.bar_chart(top_repos.set_index('repo_name')['stars'])
    else:
        st.info("No repositories tracked yet.")

elif page == "🤖 Models":
    st.header("🤖 HuggingFace Model Tracking")
    
    if len(models) > 0:
        st.dataframe(
            models,
            use_container_width=True,
            column_config={
                "model_id": st.column_config.TextColumn("Model", width="large"),
                "downloads": st.column_config.NumberColumn("⬇️ Downloads", format="%d"),
                "likes": st.column_config.NumberColumn("❤️ Likes", format="%d"),
            }
        )
    else:
        st.info("No models tracked yet.")

elif page == "📄 Papers":
    st.header("📄 Research Paper Tracking")
    
    if len(papers) > 0:
        for _, paper in papers.head(10).iterrows():
            with st.expander(f"📄 {paper['title'][:80]}..."):
                st.write(f"**arXiv ID:** {paper['arxiv_id']}")
                st.write(f"**Published:** {paper['published_date']}")
                st.write(f"**Tracked:** {paper['snapshot_date']}")
    else:
        st.info("No papers tracked yet.")

elif page == "📈 Analytics":
    st.header("📈 Collection Analytics")
    
    if len(executions) > 0:
        st.subheader("Execution History")
        st.dataframe(executions)
        
        st.subheader("Success Rate")
        success_rate = (executions['status'] == 'success').mean() * 100
        st.metric("Success Rate", f"{success_rate:.1f}%")
        
        st.subheader("Average Collection Time")
        avg_duration = executions['duration_seconds'].mean()
        st.metric("Avg Duration", f"{avg_duration:.1f}s")
    else:
        st.info("No execution data available.")

elif page == "⚙️ Settings":
    st.header("⚙️ System Settings")
    
    st.subheader("Data Sources")
    st.checkbox("RSS Feeds", value=True, disabled=True)
    st.checkbox("GitHub API", value=True, disabled=True)
    st.checkbox("HuggingFace API", value=True, disabled=True)
    st.checkbox("arXiv API", value=True, disabled=True)
    st.checkbox("Firecrawl Search", value=True, disabled=True)
    st.checkbox("Tavily Search", value=False, disabled=True)
    
    st.subheader("Schedule")
    st.time_input("Daily Digest Time", value=datetime.strptime("07:00", "%H:%M"))
    st.selectbox("Weekly Digest Day", ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"])
    
    if st.button("🚀 Run Manual Collection", type="primary"):
        st.info("Run `python run.py` in your terminal to generate a new digest.")