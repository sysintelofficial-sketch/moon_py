import io
import os
import json
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# --- Page Configuration ---
st.set_page_config(
    page_title="System Intelligence | 30-Sec Load Ranking",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Session State for Dashboard Visibility ---
if "show_dashboard" not in st.session_state:
    st.session_state.show_dashboard = False

def toggle_dashboard():
    st.session_state.show_dashboard = not st.session_state.show_dashboard

# --- Custom CSS for Streamlit Top UI ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;500;600;700&display=swap');

/* Hide Streamlit Default Elements & Logo */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
[data-testid="stHeader"] {display: none !important;}
[data-testid="stToolbar"] {display: none !important;}
.stAppHeader {display: none !important;}

/* Global Container Setup - Clean White Theme for Top Tools */
[data-testid="stAppViewContainer"] {
    background-color: #ffffff;
    font-family: 'Chakra Petch', sans-serif;
    padding: 15px;
}

/* Custom Button Styling */
div[data-testid="stButton"] > button, 
div[data-testid="stDownloadButton"] > button {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    color: #1e293b !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    border-radius: 8px !important;
    height: 44px !important;
    width: 100% !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}

div[data-testid="stButton"] > button:hover, 
div[data-testid="stDownloadButton"] > button:hover {
    background-color: #f8fafc !important;
    border-color: #94a3b8 !important;
    box-shadow: 0 2px 5px rgba(0,0,0,0.05) !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================================================
# SYSTEM DATA LOADER & EXCEL GENERATOR
# =====================================================================
SYSTEM_FILE_NAME = "system_generated_report.xlsx"

@st.cache_data(ttl=30)
def fetch_system_generated_data(file_path):
    if not os.path.exists(file_path):
        # Demo data generator
        demo_data = pd.DataFrame({
            "Load ID": ["LD-9021", "LD-9022", "LD-9023", "LD-9024", "LD-9025"],
            "Date": pd.date_range(start="2026-08-01", periods=5),
            "Company": ["Logistics Co", "Express Cargo", "Fast Freight", "Prime Carriers", "Global Transit"],
            "Origin": ["Chicago, IL", "Dallas, TX", "Atlanta, GA", "Seattle, WA", "Miami, FL"],
            "Dest": ["Houston, TX", "Denver, CO", "New York, NY", "Los Angeles, CA", "Chicago, IL"],
            "Equipment": ["Reefer", "Vanol", "Flatbed", "Reefer", "Vanol"],
            "Distance": [1080, 800, 850, 1130, 1380],
            "Net Profit": [450.00, 320.50, 610.00, 290.00, 520.00],
            "Margin": [18.5, 14.2, 22.1, 12.8, 19.4],
            "Predictive Score": [92.4, 88.1, 95.0, 79.2, 91.5]
        })
        return demo_data
    
    try:
        df = pd.read_excel(file_path)
        data = pd.DataFrame()
        data["Load ID"] = df.iloc[:, 0].astype(str)
        data["Date"] = pd.to_datetime(df.iloc[:, 1], errors="coerce")
        data["Company"] = df.iloc[:, 2].fillna("Unknown")
        data["Origin"] = df.iloc[:, 3].fillna("")
        data["Dest"] = df.iloc[:, 4].fillna("")
        data["Equipment"] = df.iloc[:, 5].fillna("Standard").astype(str)
        data["Distance"] = pd.to_numeric(df.iloc[:, 19].astype(str).str.replace(r"[^0-9.-]", "", regex=True), errors="coerce").fillna(0)
        data["Net Profit"] = pd.to_numeric(df.iloc[:, 27].astype(str).str.replace(r"[^0-9.-]", "", regex=True), errors="coerce").fillna(0)
        data["Margin"] = pd.to_numeric(df.iloc[:, 28].astype(str).str.replace(r"[^0-9.-]", "", regex=True), errors="coerce").fillna(0)
        
        if df.shape[1] > 29:
            data["Predictive Score"] = pd.to_numeric(df.iloc[:, 29].astype(str).str.replace(r"[^0-9.-]", "", regex=True), errors="coerce").fillna(85.0)
        else:
            data["Predictive Score"] = 85.0
            
        return data.dropna(subset=["Date"])
    except Exception as e:
        st.error(f"Error Processing Data File: {e}")
        return None

df = fetch_system_generated_data(SYSTEM_FILE_NAME)

def get_excel_bytes(dataframe):
    if dataframe is None or dataframe.empty: return b""
    output = io.BytesIO()
    try:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="Load_Ranking")
        return output.getvalue()
    except:
        return dataframe.to_csv(index=False).encode('utf-8')

excel_bytes = get_excel_bytes(df)

# =====================================================================
# TOP SECTION: Document & Data Operations
# =====================================================================
st.markdown("""
<div style="font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 15px; font-family: 'Chakra Petch', sans-serif;">
    📥 Document & Data Operations: Reports & Excel Export
</div>
""", unsafe_allow_html=True)

btn_col1, btn_col2, btn_col3, btn_col4, btn_col5 = st.columns(5)

with btn_col1:
    if st.button("📥 Bargaining PDF", use_container_width=True):
        st.success("System generating PDF...")

with btn_col2:
    st.download_button(
        label="📊 Excel Report",
        data=excel_bytes,
        file_name="Final_Load_Ranking.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

with btn_col3:
    if st.button("⚡ 30-Sec Load Ranking", use_container_width=True):
        st.session_state.show_dashboard = True
        st.success("Dashboard Connected with Excel Data!")

with btn_col4:
    btn_label = "📈 Visual Analytics" if not st.session_state.show_dashboard else "👁️ Hide Analytics"
    st.button(btn_label, use_container_width=True, on_click=toggle_dashboard)

with btn_col5:
    with st.expander("✉️ Send Summary"):
        st.text_input("Enter Email:", placeholder="admin@sysintel.com")
        if st.button("Submit", use_container_width=True):
            st.success("Sent successfully!")

st.markdown("<hr style='margin-top:5px; margin-bottom:15px; border-top: 1px solid #e2e8f0;'>", unsafe_allow_html=True)

# =====================================================================
# EMBEDDED CUSTOM HTML DASHBOARD
# =====================================================================
if st.session_state.show_dashboard:
    if df is None or df.empty:
        st.warning("⚠️ No data available to generate the dashboard.")
    else:
        # Convert Python DataFrame to JSON for HTML injection
        df_js = df.copy()
        df_js["Date"] = df_js["Date"].dt.strftime('%m/%d/%Y')
        json_data = json.dumps(df_js.to_dict(orient="records"))

        # Your beautiful HTML code with dynamic data injection
        custom_html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&display=swap" rel="stylesheet">
            <style>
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

                * { box-sizing: border-box; }

                /* Custom Scrollbar */
                ::-webkit-scrollbar { width: 8px; height: 8px; }
                ::-webkit-scrollbar-track { background: #05080c; border-radius: 4px; }
                ::-webkit-scrollbar-thumb { background: var(--border-cyan); border-radius: 4px; }
                ::-webkit-scrollbar-thumb:hover { background: var(--text-cyan); }

                body { 
                    background-color: var(--bg-base); 
                    color: var(--text-main); 
                    font-family: 'Chakra Petch', sans-serif; 
                    margin: 0; 
                    padding: 15px; 
                    display: flex; 
                    justify-content: center; 
                    align-items: flex-start;
                    min-height: 100vh; 
                    background-image: radial-gradient(circle at center, #0a1622 0%, #020406 100%); 
                    overflow-x: hidden;
                }

                .dashboard { 
                    width: 100%; max-width: 1700px; margin: 0 auto; 
                    background: var(--panel-bg); border: 3px solid var(--border-cyan); 
                    border-radius: 12px; padding: 25px; 
                    box-shadow: 0 0 40px rgba(25, 130, 161, 0.4); 
                    position: relative;
                }

                /* Header Layout */
                .header { display: flex; justify-content: center; align-items: center; border-bottom: 2px solid rgba(25, 130, 161, 0.4); padding-bottom: 20px; margin-bottom: 20px; position: relative; }
                .header h1 { color: var(--accent-yellow); font-size: 28px; margin: 0; letter-spacing: 2px; text-shadow: 0 0 15px rgba(251, 208, 104, 0.6); text-align: center; }
                .title-pipe { display: inline; color: var(--text-cyan); margin: 0 10px; }

                /* Animations */
                @keyframes blueGlow { 0%, 100% { box-shadow: 0 0 10px rgba(59, 130, 246, 0.3); border-color: rgba(59, 130, 246, 0.5); } 50% { box-shadow: 0 0 25px rgba(59, 130, 246, 0.9); border-color: var(--accent-blue); } }
                @keyframes greenGlow { 0%, 100% { box-shadow: 0 0 10px rgba(58, 211, 113, 0.3); border-color: rgba(58, 211, 113, 0.5); } 50% { box-shadow: 0 0 25px rgba(58, 211, 113, 0.9); border-color: var(--accent-green); } }
                @keyframes yellowGlow { 0%, 100% { box-shadow: 0 0 10px rgba(251, 208, 104, 0.3); border-color: rgba(251, 208, 104, 0.5); } 50% { box-shadow: 0 0 25px rgba(251, 208, 104, 0.9); border-color: var(--accent-yellow); } }
                @keyframes purplePulse { 0%, 100% { box-shadow: 0 0 10px rgba(168, 85, 247, 0.3); } 50% { box-shadow: 0 0 25px rgba(168, 85, 247, 0.8); } }
                @keyframes greenProfitShine { 0%, 100% { text-shadow: 0 0 5px rgba(58, 211, 113, 0.5); } 50% { text-shadow: 0 0 20px rgba(58, 211, 113, 1), 0 0 10px #fff; } }
                @keyframes pinkPulse { 0%, 100% { box-shadow: 0 0 10px rgba(217, 36, 116, 0.4); } 50% { box-shadow: 0 0 25px rgba(217, 36, 116, 0.9); } }
                @keyframes redPulseGlow { 0%, 100% { box-shadow: 0 0 10px rgba(239, 68, 68, 0.4); border-color: rgba(239, 68, 68, 0.6); } 50% { box-shadow: 0 0 30px rgba(239, 68, 68, 0.95); border-color: #ff3333; } }

                /* Top Bar & Filters */
                .top-bar { display: flex; flex-wrap: wrap; gap: 20px; padding: 20px; background: rgba(5, 8, 12, 0.85); border-radius: 8px; border: 2px solid var(--accent-purple); animation: purplePulse 3s infinite ease-in-out; margin-bottom: 20px; }
                .filter-group { display: flex; gap: 15px; flex: 2; flex-wrap: wrap; align-items: center; }
                select { background: #0c1b2a; color: var(--accent-yellow); border: 1px solid var(--accent-purple); padding: 12px; border-radius: 4px; cursor: pointer; flex: 1; outline: none; min-width: 120px; font-family: 'Chakra Petch', sans-serif; font-size: 14px; }
                
                .pending-invoices-btn { background: linear-gradient(135deg, #dc2626, #991b1b); color: #ffffff; border: 2px solid var(--accent-red); padding: 12px 16px; border-radius: 4px; text-decoration: none; font-weight: bold; font-size: 14px; font-family: 'Chakra Petch', sans-serif; display: flex; align-items: center; justify-content: center; gap: 8px; animation: redPulseGlow 2s infinite ease-in-out; transition: 0.3s; white-space: nowrap; flex: 1; }

                .stats-row { display: flex; gap: 20px; flex: 2; justify-content: space-between; }
                .stat-card { background: #05080c; padding: 15px; border-radius: 8px; text-align: center; flex: 1; border: 2px solid #444; }
                .card-loads { animation: blueGlow 3s infinite ease-in-out; }
                .card-profit { animation: greenGlow 3s infinite ease-in-out; }
                .card-margin { animation: yellowGlow 3s infinite ease-in-out; }
                .stat-card .val { font-size: 22px; font-weight: bold; color: var(--text-main); }
                .stat-card .lbl { font-size: 12px; color: #8b9bb4; text-transform: uppercase; margin-top: 8px; }

                /* Table */
                .table-container { max-height: 60vh; overflow-y: auto; overflow-x: auto; border: 1px solid rgba(25, 130, 161, 0.3); border-radius: 8px; }
                table { width: 100%; border-collapse: collapse; min-width: 1000px; }
                th { text-align: left; color: var(--text-cyan); font-size: 13px; padding: 15px; border-bottom: 2px solid var(--border-cyan); position: sticky; top: 0; background: #050a10; z-index: 10; }
                td { padding: 15px 12px; border-bottom: 1px solid rgba(25, 130, 161, 0.2); font-size: 14px; }
                tr:hover td { background: rgba(85, 196, 209, 0.15); }
                .profit-shining { color: var(--accent-green); font-weight: bold; animation: greenProfitShine 1.5s infinite ease-in-out; }
                .company-badge { background: rgba(217, 36, 116, 0.25); color: #ff75b5; border: 2px solid var(--accent-pink); padding: 5px 12px; border-radius: 6px; font-weight: bold; font-size: 12px; animation: pinkPulse 2s infinite ease-in-out; }

                @media (max-width: 1024px) { .top-bar { flex-direction: column; } .filter-group, .stats-row { width: 100%; } }
            </style>
        </head>
        <body>

        <div class="dashboard">
            <div class="header">
                <h1>SYSTEM INTELLIGENCE <span class="title-pipe">|</span><span>30-SEC LOAD RANKING</span></h1>
            </div>

            <div class="top-bar">
                <div class="filter-group">
                    <select id="yearFilter" onchange="applyFilters()"><option value="all">📅 Year</option><option value="2026">2026</option><option value="2027">2027</option></select>
                    <select id="monthFilter" onchange="applyFilters()"><option value="all">📅 Month</option><option value="0">Jan</option><option value="1">Feb</option><option value="2">Mar</option><option value="3">Apr</option><option value="4">May</option><option value="5">Jun</option><option value="6">Jul</option><option value="7">Aug</option><option value="8">Sep</option><option value="9">Oct</option><option value="10">Nov</option><option value="11">Dec</option></select>
                    <select id="weekFilter" onchange="applyFilters()"><option value="all">📅 Week</option><option value="1">W1</option><option value="2">W2</option><option value="3">W3</option><option value="4">W4</option></select>
                    <select id="dayFilter" onchange="applyFilters()"><option value="all">📅 Day</option></select>
                    <select id="equipmentFilter" onchange="applyFilters()"><option value="all">🚛 Equipment</option></select>
                    <a href="https://invoice.sysintelofficial.com/" target="_blank" class="pending-invoices-btn"><span>⚠️</span> PENDING INVOICES</a>
                </div>
                
                <div class="stats-row">
                    <div class="stat-card card-loads"><div class="val" id="total-loads" style="color: var(--accent-blue);">0</div><div class="lbl">Loads</div></div>
                    <div class="stat-card card-profit"><div class="val" id="avg-profit" style="color: var(--accent-green);">+$0</div><div class="lbl">Avg Profit</div></div>
                    <div class="stat-card card-margin"><div class="val" id="avg-margin" style="color: var(--accent-yellow);">0.0%</div><div class="lbl">Avg Margin</div></div>
                </div>
            </div>

            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Load ID</th>
                            <th>Company</th>
                            <th>Equipment Type</th>
                            <th>Predictive Score</th>
                            <th>Route</th>
                            <th>Distance</th>
                            <th>Net Profit</th>
                            <th>Margin (%)</th>
                        </tr>
                    </thead>
                    <tbody id="table-body"></tbody>
                </table>
            </div>
        </div>

        <script>
            // Days dropdown
            const daySelect = document.getElementById('dayFilter');
            for (let i = 1; i <= 31; i++) { daySelect.innerHTML += `<option value="${i}">${i}</option>`; }

            // INJECTED DATA FROM STREAMLIT EXCEL REPORT
            const rawData = INJECT_JSON_DATA_HERE;
            
            let allLoadData = [];
            let equipmentSet = new Set();

            function loadData() {
                allLoadData = rawData.map(row => {
                    let equip = row["Equipment"] || "Standard"; 
                    equipmentSet.add(equip);

                    return {
                        loadId: row["Load ID"], 
                        date: row["Date"], 
                        company: row["Company"], 
                        origin: row["Origin"], 
                        dest: row["Dest"],
                        equipment: equip,
                        predictiveScore: row["Predictive Score"],
                        distance: row["Distance"].toString(), 
                        netProfit: row["Net Profit"].toString(), 
                        margin: row["Margin"].toString()
                    };
                });
                
                const equipmentFilterSelect = document.getElementById('equipmentFilter');
                equipmentSet.forEach(eq => {
                    equipmentFilterSelect.innerHTML += `<option value="${eq}">${eq}</option>`;
                });

                applyFilters();
            }

            function applyFilters() {
                const y = document.getElementById('yearFilter').value;
                const m = document.getElementById('monthFilter').value;
                const w = document.getElementById('weekFilter').value;
                const dayVal = document.getElementById('dayFilter').value;
                const eqVal = document.getElementById('equipmentFilter').value;
                
                let filtered = allLoadData.filter(l => {
                    const d = new Date(l.date);
                    if (isNaN(d)) return false;
                    
                    if (y !== 'all' && d.getFullYear().toString() !== y) return false;
                    if (m !== 'all' && d.getMonth().toString() !== m) return false;
                    
                    if (w !== 'all') {
                        const day = d.getDate();
                        let wn = (day <= 7) ? 1 : (day <= 14) ? 2 : (day <= 21) ? 3 : 4;
                        if (wn.toString() !== w) return false;
                    }
                    
                    if (dayVal !== 'all' && d.getDate().toString() !== dayVal) return false;
                    if (eqVal !== 'all' && l.equipment !== eqVal) return false;
                    return true;
                });

                const tbody = document.getElementById('table-body');
                let rowsHTML = ''; 
                let totalP = 0, totalM = 0;

                if (filtered.length === 0) {
                    rowsHTML = `<tr><td colspan="9" style="text-align:center; padding:40px; color:#fbd068;">No records found.</td></tr>`;
                } else {
                    filtered.forEach(l => {
                        let pVal = parseFloat(l.netProfit) || 0;
                        let mVal = parseFloat(l.margin) || 0;
                        let distVal = parseFloat(l.distance) || 0;
                        let score = parseFloat(l.predictiveScore) || 85.0;
                        
                        totalP += pVal; totalM += mVal;

                        rowsHTML += `<tr>
                            <td style="color:var(--text-cyan)">${l.date}</td>
                            <td style="font-weight:bold">${l.loadId}</td>
                            <td><span class="company-badge">${l.company}</span></td>
                            <td style="color:var(--accent-yellow)">${l.equipment}</td>
                            <td><strong style="color:var(--accent-blue)">${score.toFixed(1)}</strong></td>
                            <td>${l.origin} &rarr; ${l.dest}</td>
                            <td>${distVal.toLocaleString()} mi</td>
                            <td class="profit-shining">+$${pVal.toLocaleString(undefined, {maximumFractionDigits: 0})}</td>
                            <td style="color:var(--accent-yellow); font-weight:bold">${mVal.toFixed(1)}%</td>
                        </tr>`;
                    });
                }

                tbody.innerHTML = rowsHTML;

                document.getElementById('total-loads').innerText = filtered.length;
                document.getElementById('avg-profit').innerText = filtered.length ? `+$${(totalP/filtered.length).toLocaleString(undefined, {maximumFractionDigits: 0})}` : "+$0";
                document.getElementById('avg-margin').innerText = filtered.length ? `${(totalM/filtered.length).toFixed(1)}%` : "0.0%"; 
            }

            // Initialize data
            loadData();
        </script>
        </body>
        </html>
        """
        
        # Inject JSON into HTML securely
        final_html = custom_html.replace("INJECT_JSON_DATA_HERE", json_data)
        
        # Render the custom HTML via Streamlit Components
        components.html(final_html, height=850, scrolling=True)
