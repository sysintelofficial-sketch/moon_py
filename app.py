import streamlit as st
import pandas as pd
import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="System Intelligence | 30-Sec Load Ranking",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS Injection ---
custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&family=Share+Tech+Mono&display=swap');

[data-testid="stAppViewContainer"] {
    background-color: #030508;
    background-image: radial-gradient(circle at center, #0a1622 0%, #020406 100%);
    color: #f0f6fc;
    font-family: 'Chakra Petch', sans-serif;
}
header {visibility: hidden;}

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

.dashboard { 
    width: 100%; max-width: 1700px; margin: 0 auto; 
    background: var(--panel-bg); border: 3px solid var(--border-cyan); 
    border-radius: 12px; padding: 25px; 
    box-shadow: 0 0 40px rgba(25, 130, 161, 0.4); 
    position: relative;
}

.header { 
    position: relative; display: flex; justify-content: center; align-items: center;
    border-bottom: 2px solid rgba(25, 130, 161, 0.4); padding-bottom: 20px; margin-bottom: 20px; 
}
.header h1 { 
    color: var(--accent-yellow); font-size: 28px; margin: 0; letter-spacing: 2px; 
    text-shadow: 0 0 15px rgba(251, 208, 104, 0.6); text-align: center;
}
.title-pipe { display: inline; color: var(--text-cyan); margin: 0 10px; }
.title-sub { display: inline; }

.edit-sheet-btn {
    position: absolute; right: 0; background: rgba(251, 208, 104, 0.1); color: var(--accent-yellow);
    border: 1px solid var(--accent-yellow); padding: 10px 18px; border-radius: 4px;
    text-decoration: none; font-size: 14px; font-weight: bold; transition: 0.3s; white-space: nowrap;
}
.edit-sheet-btn:hover { background: var(--accent-yellow); color: var(--bg-base); box-shadow: 0 0 15px var(--accent-yellow); }

/* Keyframe Animations */
@keyframes blueGlow { 0%, 100% { box-shadow: 0 0 10px rgba(59, 130, 246, 0.3); border-color: rgba(59, 130, 246, 0.5); } 50% { box-shadow: 0 0 25px rgba(59, 130, 246, 0.9); border-color: var(--accent-blue); } }
@keyframes greenGlow { 0%, 100% { box-shadow: 0 0 10px rgba(58, 211, 113, 0.3); border-color: rgba(58, 211, 113, 0.5); } 50% { box-shadow: 0 0 25px rgba(58, 211, 113, 0.9); border-color: var(--accent-green); } }
@keyframes yellowGlow { 0%, 100% { box-shadow: 0 0 10px rgba(251, 208, 104, 0.3); border-color: rgba(251, 208, 104, 0.5); } 50% { box-shadow: 0 0 25px rgba(251, 208, 104, 0.9); border-color: var(--accent-yellow); } }
@keyframes purplePulse { 0%, 100% { box-shadow: 0 0 10px rgba(168, 85, 247, 0.3); } 50% { box-shadow: 0 0 25px rgba(168, 85, 247, 0.8); } }
@keyframes greenProfitShine { 0%, 100% { text-shadow: 0 0 5px rgba(58, 211, 113, 0.5); } 50% { text-shadow: 0 0 20px rgba(58, 211, 113, 1), 0 0 10px #fff; } }
@keyframes pinkPulse { 0%, 100% { box-shadow: 0 0 10px rgba(217, 36, 116, 0.4); } 50% { box-shadow: 0 0 25px rgba(217, 36, 116, 0.9); } }
@keyframes redPulseGlow { 0%, 100% { box-shadow: 0 0 10px rgba(239, 68, 68, 0.4); border-color: rgba(239, 68, 68, 0.6); } 50% { box-shadow: 0 0 30px rgba(239, 68, 68, 0.95), 0 0 10px rgba(239, 68, 68, 0.8) inset; border-color: #ff3333; } }

.top-bar { 
    display: flex; flex-wrap: wrap; gap: 20px; padding: 20px; 
    background: rgba(5, 8, 12, 0.85); border-radius: 8px; 
    border: 2px solid var(--accent-purple); 
    animation: purplePulse 3s infinite ease-in-out; 
    margin-bottom: 20px; 
}

.stats-row { display: flex; gap: 20px; flex: 2; justify-content: space-between; width: 100%;}
.stat-card { 
    background: #05080c; padding: 15px; border-radius: 8px; text-align: center; 
    flex: 1; border: 2px solid #444; transition: transform 0.3s ease; 
}
.stat-card:hover { transform: translateY(-3px); }
.card-loads { animation: blueGlow 3s infinite ease-in-out; }
.card-profit { animation: greenGlow 3s infinite ease-in-out; }
.card-margin { animation: yellowGlow 3s infinite ease-in-out; }
.stat-card .val { font-size: 22px; font-weight: bold; color: var(--text-main); }
.stat-card .lbl { font-size: 12px; color: #8b9bb4; text-transform: uppercase; margin-top: 8px; letter-spacing: 1px; }

.table-container { max-height: 60vh; overflow-y: auto; overflow-x: auto; border: 1px solid rgba(25, 130, 161, 0.3); border-radius: 8px; }
table { width: 100%; border-collapse: collapse; min-width: 900px; }
th { 
    text-align: left; color: var(--text-cyan); font-size: 13px; padding: 15px; 
    border-bottom: 2px solid var(--border-cyan); position: sticky; top: 0; background: #050a10; z-index: 10; 
    letter-spacing: 0.5px;
}
td { padding: 15px 12px; border-bottom: 1px solid rgba(25, 130, 161, 0.2); font-size: 14px; transition: background 0.2s; }
tr:hover td { background: rgba(85, 196, 209, 0.15); }
.profit-shining { color: var(--accent-green); font-weight: bold; animation: greenProfitShine 1.5s infinite ease-in-out; }
.company-badge { background: rgba(217, 36, 116, 0.25); color: #ff75b5; border: 2px solid var(--accent-pink); padding: 5px 12px; border-radius: 6px; font-weight: bold; font-size: 12px; animation: pinkPulse 2s infinite ease-in-out; display: inline-block; }
.empty-state { text-align: center; color: var(--accent-yellow); padding: 40px !important; font-size: 18px; font-weight: bold; }

.pending-invoices-btn {
    background: linear-gradient(135deg, #dc2626, #991b1b); color: #ffffff; border: 2px solid var(--accent-red);
    padding: 12px 16px; border-radius: 4px; text-decoration: none; font-weight: bold; font-size: 14px;
    display: flex; align-items: center; justify-content: center; gap: 8px; text-align: center;
    animation: redPulseGlow 2s infinite ease-in-out; transition: 0.3s; white-space: nowrap;
}
.pending-invoices-btn:hover { background: linear-gradient(135deg, #ef4444, #dc2626); box-shadow: 0 0 35px rgba(239, 68, 68, 1); color: #fff; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# --- Data Loading Function ---
@st.cache_data(ttl=30)
def load_local_excel(file_path="data.xlsx"):
    try:
        df = pd.read_excel(file_path)
        
        # Map indices directly to match original HTML logic
        data = pd.DataFrame()
        data['Load ID'] = df.iloc[:, 0].astype(str)
        data['Date'] = pd.to_datetime(df.iloc[:, 1], errors='coerce')
        data['Company'] = df.iloc[:, 2].fillna("Unknown")
        data['Origin'] = df.iloc[:, 3].fillna("")
        data['Dest'] = df.iloc[:, 4].fillna("")
        data['Equipment'] = df.iloc[:, 5].fillna("Standard").astype(str)
        
        # Parse numeric columns
        data['Distance'] = pd.to_numeric(
            df.iloc[:, 19].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce'
        ).fillna(0)
        data['Net Profit'] = pd.to_numeric(
            df.iloc[:, 27].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce'
        ).fillna(0)
        data['Margin'] = pd.to_numeric(
            df.iloc[:, 28].astype(str).str.replace(r'[^0-9.-]', '', regex=True), errors='coerce'
        ).fillna(0)
        
        return data.dropna(subset=['Date'])
    
    except FileNotFoundError:
        return None
    except Exception as e:
        st.error(f"Error Processing Data File: {e}")
        return pd.DataFrame()

df = load_local_excel("data.xlsx")

# --- Dashboard Wrapper Opening ---
st.markdown("""
<div class="dashboard">
    <div class="header">
        <h1>SYSTEM INTELLIGENCE <span class="title-pipe">|</span><span class="title-sub">30-SEC LOAD RANKING</span></h1>
        <a href="https://docs.google.com/spreadsheets/d/11BKjTTiRXOvqh9kql2OrKDFJch59Dl_D2RVkA075UlM/edit?usp=sharing" target="_blank" class="edit-sheet-btn">📝 Edit Data Sheet</a>
    </div>
""", unsafe_allow_html=True)

if df is None:
    st.error("⚠️ File 'data.xlsx' not found in root directory. Please place the Excel file in the app directory.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()
elif df.empty:
    st.warning("⚠️ Excel sheet is empty or column layout is incompatible.")
    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# --- Filter Controls ---
col1, col2, col3, col4, col5, col6 = st.columns([1, 1, 1, 1, 2, 2])

years = ['All'] + sorted(df['Date'].dt.year.unique().astype(int).astype(str).tolist())
selected_year = col1.selectbox("📅 Year", years, index=0)

months_map = {'All': -1, 'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
selected_month = col2.selectbox("📅 Month", list(months_map.keys()), index=0)

selected_week = col3.selectbox("📅 Week", ['All', 'W1', 'W2', 'W3', 'W4'], index=0)

days = ['All'] + [str(i) for i in range(1, 32)]
selected_day = col4.selectbox("📅 Day", days, index=0)

equip_types = ['All'] + sorted(df['Equipment'].unique().tolist())
selected_equip = col5.selectbox("🚛 Equipment Type", equip_types, index=0)

with col6:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <a href="https://invoice.sysintelofficial.com/" target="_blank" class="pending-invoices-btn">
        <span>⚠️</span> PENDING INVOICES
    </a>
    """, unsafe_allow_html=True)

# --- Filter Logic ---
filtered = df.copy()

if selected_year != 'All':
    filtered = filtered[filtered['Date'].dt.year == int(selected_year)]
if selected_month != 'All':
    filtered = filtered[filtered['Date'].dt.month == months_map[selected_month]]
if selected_week != 'All':
    if selected_week == 'W1': filtered = filtered[filtered['Date'].dt.day <= 7]
    elif selected_week == 'W2': filtered = filtered[(filtered['Date'].dt.day > 7) & (filtered['Date'].dt.day <= 14)]
    elif selected_week == 'W3': filtered = filtered[(filtered['Date'].dt.day > 14) & (filtered['Date'].dt.day <= 21)]
    elif selected_week == 'W4': filtered = filtered[filtered['Date'].dt.day > 21]
if selected_day != 'All':
    filtered = filtered[filtered['Date'].dt.day == int(selected_day)]
if selected_equip != 'All':
    filtered = filtered[filtered['Equipment'] == selected_equip]

# --- Metrics Calculation ---
total_loads = len(filtered)
avg_profit = filtered['Net Profit'].mean() if total_loads > 0 else 0
avg_margin = filtered['Margin'].mean() if total_loads > 0 else 0

# --- Render Top Metrics Bar & Data Table ---
metrics_html = f"""
    <div class="top-bar">
        <div class="stats-row">
            <div class="stat-card card-loads"><div class="val" style="color: var(--accent-blue);">{total_loads}</div><div class="lbl">Loads</div></div>
            <div class="stat-card card-profit"><div class="val" style="color: var(--accent-green);">+${avg_profit:,.0f}</div><div class="lbl">Avg Profit</div></div>
            <div class="stat-card card-margin"><div class="val" style="color: var(--accent-yellow);">{avg_margin:.1f}%</div><div class="lbl">Avg Margin</div></div>
        </div>
    </div>
"""

table_rows = ""
if filtered.empty:
    table_rows = '<tr><td colspan="8" class="empty-state">No records found for the selected filters.</td></tr>'
else:
    for _, row in filtered.iterrows():
        dt_str = row['Date'].strftime('%m/%d/%Y')
        table_rows += f"""
        <tr>
            <td style="color:var(--text-cyan)">{dt_str}</td>
            <td style="font-weight:bold">{row['Load ID']}</td>
            <td><span class="company-badge">{row['Company']}</span></td>
            <td style="color:var(--accent-yellow)">{row['Equipment']}</td>
            <td>{row['Origin']} &rarr; {row['Dest']}</td>
            <td>{row['Distance']:,.0f} mi</td>
            <td class="profit-shining">+${row['Net Profit']:,.0f}</td>
            <td style="color:var(--accent-yellow); font-weight:bold">{row['Margin']:.1f}%</td>
        </tr>
        """

table_html = f"""
    <div class="table-container">
        <table>
            <thead>
                <tr>
                    <th>Date <span style="font-size: 9px; color: #8b9bb4; display: block; margin-top: 2px;">(MM/DD/YYYY)</span></th>
                    <th>Load ID</th>
                    <th>Company</th>
                    <th>Equipment Type</th>
                    <th>Route</th>
                    <th>Distance</th>
                    <th>Net Profit</th>
                    <th>Margin (%)</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>
    </div>
</div>
"""

st.markdown(metrics_html + table_html, unsafe_allow_html=True)
