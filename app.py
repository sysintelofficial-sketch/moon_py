import streamlit as st
import pandas as pd
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="System Intelligence | 30-Sec Load Ranking",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Session State for Dashboard Visibility ---
if 'show_dashboard' not in st.session_state:
    st.session_state.show_dashboard = False

def toggle_dashboard():
    st.session_state.show_dashboard = not st.session_state.show_dashboard

# --- Fully Auto-Responsive CSS Injection ---
custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&family=Share+Tech+Mono&display=swap');

[data-testid="stAppViewContainer"] {
    background-color: #030508;
    background-image: radial-gradient(circle at center, #0a1622 0%, #020406 100%);
    color: #f0f6fc;
    font-family: 'Chakra Petch', sans-serif;
    padding: 10px;
}
header { visibility: hidden; }

:root {
    --bg-base: #030508;
    --panel-bg: rgba(10, 20, 32, 0.95);
    --border-cyan: #1982a1;
    --text-cyan: #55c4d1;
    --accent-pink: #d92474;
    --accent-green: #3ad371;
    --accent-yellow: #fbd068;
    --accent-blue: #3b82f6;
    --accent-purple: #a855f7;
    --text-main: #f0f6fc;
    --accent-red: #ef4444;
}

div[data-testid="stButton"] button, 
div[data-testid="stDownloadButton"] button {
    background-color: #0c1b2a; border: 1px solid var(--border-cyan);
    color: var(--accent-yellow); font-family: 'Chakra Petch', sans-serif;
    transition: all 0.3s; border-radius: 6px; height: 45px; width: 100%;
}
div[data-testid="stButton"] button:hover, 
div[data-testid="stDownloadButton"] button:hover {
    background-color: var(--border-cyan); color: #fff;
    box-shadow: 0 0 15px var(--text-cyan); border-color: var(--text-cyan);
}
div[data-testid="stExpander"] { background-color: #0c1b2a; border: 1px solid var(--border-cyan); border-radius: 6px; }
div[data-testid="stExpander"] summary p { color: var(--accent-yellow); font-family: 'Chakra Petch', sans-serif; font-weight: bold; }

.dashboard { 
    width: 100%; max-width: 1700px; margin: 20px auto 0 auto; 
    background: var(--panel-bg); border: 3px solid var(--border-cyan); 
    border-radius: 12px; padding: 25px; box-shadow: 0 0 40px rgba(25, 130, 161, 0.4); 
    position: relative; box-sizing: border-box;
}

.header { 
    position: relative; display: flex; justify-content: center; align-items: center;
    border-bottom: 2px solid rgba(25, 130, 161, 0.4); padding-bottom: 20px; 
    margin-bottom: 20px; flex-wrap: wrap; text-align: center;
}
.header h1 { color: var(--accent-yellow); font-size: clamp(20px, 2.2vw, 36px); margin: 0; letter-spacing: 2px; text-shadow: 0 0 15px rgba(251, 208, 104, 0.6); }
.title-pipe { display: inline; color: var(--text-cyan); margin: 0 10px; }

/* Animations & UI elements */
@keyframes blueGlow { 0%, 100% { box-shadow: 0 0 10px rgba(59, 130, 246, 0.3); border-color: rgba(59, 130, 246, 0.5); } 50% { box-shadow: 0 0 25px rgba(59, 130, 246, 0.9); border-color: var(--accent-blue); } }
@keyframes greenGlow { 0%, 100% { box-shadow: 0 0 10px rgba(58, 211, 113, 0.3); border-color: rgba(58, 211, 113, 0.5); } 50% { box-shadow: 0 0 25px rgba(58, 211, 113, 0.9); border-color: var(--accent-green); } }
@keyframes yellowGlow { 0%, 100% { box-shadow: 0 0 10px rgba(251, 208, 104, 0.3); border-color: rgba(251, 208, 104, 0.5); } 50% { box-shadow: 0 0 25px rgba(251, 208, 104, 0.9); border-color: var(--accent-yellow); } }
@keyframes purplePulse { 0%, 100% { box-shadow: 0 0 10px rgba(168, 85, 247, 0.3); } 50% { box-shadow: 0 0 25px rgba(168, 85, 247, 0.8); } }
@keyframes greenProfitShine { 0%, 100% { text-shadow: 0 0 5px rgba(58, 211, 113, 0.5); } 50% { text-shadow: 0 0 20px rgba(58, 211, 113, 1), 0 0 10px #fff; } }

.top-bar { display: flex; flex-wrap: wrap; gap: 15px; padding: 18px; background: rgba(5, 8, 12, 0.85); border-radius: 8px; border: 2px solid var(--accent-purple); animation: purplePulse 3s infinite ease-in-out; margin-bottom: 20px; }
.stats-row { display: flex; gap: 15px; flex: 1 1 100%; justify-content: space-between; flex-wrap: wrap; }
.stat-card { background: #05080c; padding: 15px; border-radius: 8px; text-align: center; flex: 1 1 200px; border: 2px solid #444; transition: transform 0.3s ease; min-width: 140px; }
.stat-card:hover { transform: translateY(-3px); }
.card-loads { animation: blueGlow 3s infinite ease-in-out; }
.card-profit { animation: greenGlow 3s infinite ease-in-out; }
.card-margin { animation: yellowGlow 3s infinite ease-in-out; }
.stat-card .val { font-size: clamp(20px, 1.8vw, 32px); font-weight: bold; color: var(--text-main); }
.stat-card .lbl { font-size: clamp(10px, 0.9vw, 14px); color: #8b9bb4; text-transform: uppercase; margin-top: 6px; letter-spacing: 1px; }

.table-container { max-height: 60vh; overflow-y: auto; overflow-x: auto; border: 1px solid rgba(25, 130, 161, 0.3); border-radius: 8px; -webkit-overflow-scrolling: touch; }
table { width: 100%; border-collapse: collapse; min-width: 800px; }
th { text-align: left; color: var(--text-cyan); font-size: clamp(12px, 0.9vw, 16px); padding: 14px; border-bottom: 2px solid var(--border-cyan); position: sticky; top: 0; background: #050a10; z-index: 10; letter-spacing: 0.5px; }
td { padding: 12px 10px; border-bottom: 1px solid rgba(25, 130, 161, 0.2); font-size: clamp(12px, 0.85vw, 15px); transition: background 0.2s; }
tr:hover td { background: rgba(85, 196, 209, 0.15); }
.profit-shining { color: var(--accent-green); font-weight: bold; animation: greenProfitShine 1.5s infinite ease-in-out; }

.empty-state { text-align: center; color: var(--accent-yellow); padding: 40px !important; font-size: 18px; font-weight: bold; }
@media (max-width: 1024px) { [data-testid="column"] { min-width: 45% !important; flex: 1 1 calc(50% - 1rem) !important; } }
@media (max-width: 600px) { [data-testid="column"] { min-width: 100% !important; flex: 1 1 100% !important; } .title-pipe { display: none; } .header h1 { font-size: 18px; line-height: 1.3; } .stat-card { width: 100%; } }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# =====================================================================
# BACKGROUND SYSTEM DATA LOADER (No Uploader Needed)
# =====================================================================
# Set this to the exact name of the file your other Python script generates
SYSTEM_FILE_NAME = "system_generated_report.xlsx"

@st.cache_data(ttl=30)
def fetch_system_generated_data(file_path):
    if not os.path.exists(file_path):
        return None
    
    try:
        # Load exactly based on the previous iloc logic you had
        df = pd.read_excel(file_path)
        data = pd.DataFrame()
        data['Load ID'] = df.iloc[:, 0].astype(str)
        data['Date'] = pd.to_datetime(df.iloc[:, 1], errors='coerce')
        data['Company'] = df.iloc[:, 2].fillna("Unknown")
        data['Origin'] = df.iloc[:, 3].fillna("")
        data['Dest'] = df.iloc[:, 4].fillna("")
        data['Equipment'] = df.iloc[:, 5].fillna("Standard").astype(str)
        data['Distance'] = pd.to_numeric(df.iloc[:, 19].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce').fillna(0)
        data['Net Profit'] = pd.to_numeric(df.iloc[:, 27].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce').fillna(0)
        data['Margin'] = pd.to_numeric(df.iloc[:, 28].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce').fillna(0)
        
        return data.dropna(subset=['Date'])
    except Exception as e:
        st.error(f"Error Processing Data File: {e}")
        return None

# Attempt to load the data from the background system
df = fetch_system_generated_data(SYSTEM_FILE_NAME)

# Get raw bytes for the download button (so users download the exact generated file)
raw_excel_bytes = None
if os.path.exists(SYSTEM_FILE_NAME):
    with open(SYSTEM_FILE_NAME, "rb") as f:
        raw_excel_bytes = f.read()

# =====================================================================
# TOP SECTION: Document & Data Operations
# =====================================================================
st.markdown("""
<div style="margin-top: 15px; margin-bottom: 15px; border-bottom: 1px solid rgba(25, 130, 161, 0.4); padding-bottom: 10px;">
    <h3 style="color: #fbd068; text-shadow: 0 0 10px rgba(251,208,104,0.5); font-family: 'Chakra Petch', sans-serif; font-size: clamp(18px, 1.5vw, 24px); margin: 0;">
        📥 Document & Data Operations: Reports & Excel Export
    </h3>
</div>
""", unsafe_allow_html=True)

# Action Buttons
btn_col1, btn_col2, btn_col3, btn_col4 = st.columns(4)

with btn_col1:
    if st.button("📥 Bargaining PDF", use_container_width=True):
        st.success("System generating PDF...")

with btn_col2:
    if raw_excel_bytes:
        # Download the backend generated Excel report directly
        st.download_button(
            label="📊 Download Excel Report",
            data=raw_excel_bytes,
            file_name="Final_Load_Ranking.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    else:
        st.button("⚠️ No Report Found", disabled=True, use_container_width=True)

with btn_col3:
    # 📈 Toggle Dashboard Visibility
    btn_label = "👁️ Hide Analytics" if st.session_state.show_dashboard else "📈 View Visual Analytics"
    if st.button(btn_label, use_container_width=True, on_click=toggle_dashboard):
        pass

with btn_col4:
    with st.expander("✉️ Send Summary via SI"):
        st.text_input("Enter Email Address:", placeholder="admin@sysintel.com")
        if st.button("Submit & Send", use_container_width=True):
            st.success("Summary sent successfully!")

st.markdown("<br>", unsafe_allow_html=True)

# =====================================================================
# DASHBOARD VISUALIZATION
# =====================================================================
if st.session_state.show_dashboard:
    
    st.markdown("""
    <div class="dashboard">
        <div class="header">
            <h1>SYSTEM INTELLIGENCE <span class="title-pipe">|</span><span>30-SEC LOAD RANKING</span></h1>
        </div>
    """, unsafe_allow_html=True)

    if df is None or df.empty:
        st.warning(f"⚠️ System file '{SYSTEM_FILE_NAME}' is empty, not generated yet, or columns don't match.")
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        # --- Responsive Filters Grid ---
        col1, col2, col3, col4, col5 = st.columns(5)
        years = ['All'] + sorted(df['Date'].dt.year.unique().astype(int).astype(str).tolist())
        selected_year = col1.selectbox("📅 Year", years, index=0)
        months_map = {'All': -1, 'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
        selected_month = col2.selectbox("📅 Month", list(months_map.keys()), index=0)
        selected_week = col3.selectbox("📅 Week", ['All', 'W1', 'W2', 'W3', 'W4'], index=0)
        days = ['All'] + [str(i) for i in range(1, 32)]
        selected_day = col4.selectbox("📅 Day", days, index=0)
        equip_types = ['All'] + sorted(df['Equipment'].unique().tolist())
        selected_equip = col5.selectbox("🚛 Equipment Type", equip_types, index=0)

        # --- Filter Logic ---
        filtered = df.copy()
        if selected_year != 'All': filtered = filtered[filtered['Date'].dt.year == int(selected_year)]
        if selected_month != 'All': filtered = filtered[filtered['Date'].dt.month == months_map[selected_month]]
        if selected_week != 'All':
            if selected_week == 'W1': filtered = filtered[filtered['Date'].dt.day <= 7]
            elif selected_week == 'W2': filtered = filtered[(filtered['Date'].dt.day > 7) & (filtered['Date'].dt.day <= 14)]
            elif selected_week == 'W3': filtered = filtered[(filtered['Date'].dt.day > 14) & (filtered['Date'].dt.day <= 21)]
            else: filtered = filtered[filtered['Date'].dt.day > 21]
        if selected_day != 'All': filtered = filtered[filtered['Date'].dt.day == int(selected_day)]
        if selected_equip != 'All': filtered = filtered[filtered['Equipment'] == selected_equip]

        # --- Top Dashboard Stats ---
        total_loads = len(filtered)
        avg_profit = filtered['Net Profit'].mean() if total_loads > 0 else 0
        avg_margin = filtered['Margin'].mean() if total_loads > 0 else 0

        st.markdown(f"""
        <div class="top-bar">
            <div class="stats-row">
                <div class="stat-card card-loads"><div class="val">{total_loads}</div><div class="lbl">Total Ranked Loads</div></div>
                <div class="stat-card card-profit"><div class="val">${avg_profit:,.2f}</div><div class="lbl">Avg Estimated Profit</div></div>
                <div class="stat-card card-margin"><div class="val">{avg_margin:,.1f}%</div><div class="lbl">Avg Margin</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- Dynamic Data Table ---
        if total_loads > 0:
            html = '<div class="table-container"><table>'
            html += '<thead><tr><th>Load ID</th><th>Date</th><th>Origin &rarr; Dest</th><th>Dist. (mi)</th><th>Equip</th><th>Est. Profit</th><th>Margin</th></tr></thead><tbody>'
            
            for _, row in filtered.iterrows():
                origin, dest = str(row['Origin']), str(row['Dest'])
                route = f"{origin[:15]}... &rarr; {dest[:15]}..." if len(origin) > 15 else f"{origin} &rarr; {dest}"
                profit_class = "profit-shining" if row['Net Profit'] > avg_profit and row['Net Profit'] > 0 else ""
                
                html += f"""
                <tr>
                    <td style="color:var(--accent-blue); font-weight:bold;">{row['Load ID']}</td>
                    <td>{row['Date'].strftime('%d %b %y')}</td>
                    <td>{route}</td>
                    <td>{row['Distance']:,.0f}</td>
                    <td style="color:var(--accent-purple);">{row['Equipment']}</td>
                    <td class="{profit_class}">${row['Net Profit']:,.2f}</td>
                    <td style="color:var(--accent-yellow);">{row['Margin']:.1f}%</td>
                </tr>
                """
            html += '</tbody></table></div>'
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.markdown('<div class="table-container empty-state">No matching loads found. Adjust filters.</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)
