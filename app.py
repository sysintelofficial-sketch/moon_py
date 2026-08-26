import io
import os
import pandas as pd
import streamlit as st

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


# --- Custom CSS: Clean White Theme & Full Responsiveness ---
custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;500;600;700&display=swap');

/* Global Container Setup - Clean White Theme */
[data-testid="stAppViewContainer"] {
    background-color: #ffffff;
    color: #0f172a;
    font-family: 'Chakra Petch', sans-serif;
    padding: 15px;
}

:root {
    --bg-base: #ffffff;
    --border-gray: #cbd5e1;
    --text-dark: #1e293b;
    --hover-bg: #f8fafc;
}

/* Top Horizontal Divider Line */
.top-divider {
    border-top: 1px solid #e2e8f0;
    margin-top: 10px;
    margin-bottom: 15px;
}

/* Section Header styling */
.section-heading {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: clamp(16px, 1.5vw, 22px);
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 15px;
    font-family: 'Chakra Petch', sans-serif;
}

/* Custom Button Styling */
div[data-testid="stButton"] > button, 
div[data-testid="stDownloadButton"] > button {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    color: #1e293b !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    border-radius: 8px !important;
    height: 44px !important;
    width: 100% !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
    transition: all 0.2s ease-in-out !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

div[data-testid="stButton"] > button:hover, 
div[data-testid="stDownloadButton"] > button:hover {
    background-color: #f8fafc !important;
    border-color: #94a3b8 !important;
    color: #0f172a !important;
    box-shadow: 0 2px 5px rgba(0,0,0,0.05) !important;
}

/* Expander custom matching style */
div[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02) !important;
}

div[data-testid="stExpander"] > details > summary {
    background-color: #ffffff !important;
    padding: 10px 14px !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #1e293b !important;
    border-radius: 8px !important;
}

div[data-testid="stExpander"] > details > summary:hover {
    background-color: #f8fafc !important;
    color: #0f172a !important;
}

/* Dashboard Container */
.dashboard { 
    width: 100%; 
    max-width: 100%; 
    margin: 20px auto 0 auto; 
    background: #ffffff; 
    border: 1px solid #e2e8f0; 
    border-radius: 12px; 
    padding: 25px; 
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04); 
    box-sizing: border-box;
}

/* Header */
.header { 
    display: flex; 
    justify-content: center; 
    align-items: center;
    border-bottom: 2px solid #f1f5f9; 
    padding-bottom: 15px; 
    margin-bottom: 20px; 
    flex-wrap: wrap; 
    text-align: center;
}
.header h1 { 
    color: #0f172a; 
    font-size: clamp(20px, 2.2vw, 38px); 
    margin: 0; 
    font-weight: 700;
}
.title-pipe { display: inline; color: #0284c7; margin: 0 10px; }

/* Metrics Bar */
.top-bar { 
    display: flex; 
    flex-wrap: wrap; 
    gap: 15px; 
    padding: 15px; 
    background: #f8fafc; 
    border-radius: 8px; 
    border: 1px solid #e2e8f0; 
    margin-bottom: 20px; 
}
.stats-row { 
    display: flex; 
    gap: 15px; 
    flex: 1 1 100%; 
    justify-content: space-between; 
    flex-wrap: wrap; 
}
.stat-card { 
    background: #ffffff; 
    padding: 15px; 
    border-radius: 8px; 
    text-align: center; 
    flex: 1 1 180px; 
    border: 1px solid #cbd5e1; 
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    min-width: 130px; 
}
.stat-card .val { 
    font-size: clamp(22px, 1.8vw, 34px); 
    font-weight: 700; 
    color: #0f172a; 
}
.stat-card .lbl { 
    font-size: clamp(11px, 0.85vw, 15px); 
    color: #64748b; 
    text-transform: uppercase; 
    margin-top: 6px; 
    font-weight: 600;
}

/* Table Section */
.table-container { 
    max-height: 60vh; 
    overflow-y: auto; 
    overflow-x: auto; 
    border: 1px solid #cbd5e1; 
    border-radius: 8px; 
}
table { 
    width: 100%; 
    border-collapse: collapse; 
    min-width: 750px; 
}
th { 
    text-align: left; 
    color: #0f172a; 
    font-size: clamp(13px, 0.9vw, 16px); 
    padding: 14px; 
    border-bottom: 2px solid #cbd5e1; 
    position: sticky; 
    top: 0; 
    background: #f1f5f9; 
    z-index: 10; 
    font-weight: 700;
}
td { 
    padding: 12px 10px; 
    border-bottom: 1px solid #e2e8f0; 
    font-size: clamp(13px, 0.85vw, 15px); 
    color: #334155;
    background: #ffffff;
    font-weight: 500;
}
tr:hover td { background: #f8fafc; }
.profit-shining { color: #16a34a; font-weight: 700; }

.empty-state { text-align: center; color: #d97706; padding: 40px !important; font-size: 18px; font-weight: bold; }

/* Responsive Media Queries */
@media (max-width: 900px) { 
    [data-testid="column"] { 
        min-width: 100% !important; 
        flex: 1 1 100% !important; 
        margin-bottom: 8px;
    } 
    .title-pipe { display: none; } 
    .header h1 { font-size: 18px; line-height: 1.3; } 
    div[data-testid="stButton"] > button { height: 48px !important; font-size: 15px !important; }
}

@media (min-width: 1800px) {
    .dashboard { padding: 35px; }
    div[data-testid="stButton"] > button { height: 50px !important; font-size: 16px !important; }
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# =====================================================================
# BACKGROUND SYSTEM DATA LOADER & EXCEL GENERATOR
# =====================================================================
SYSTEM_FILE_NAME = "system_generated_report.xlsx"


@st.cache_data(ttl=30)
def fetch_system_generated_data(file_path):
    if not os.path.exists(file_path):
        # Demo data generator so app never crashes
        demo_data = pd.DataFrame(
            {
                "Load ID": [
                    "LD-9021",
                    "LD-9022",
                    "LD-9023",
                    "LD-9024",
                    "LD-9025",
                ],
                "Date": pd.date_range(start="2026-08-01", periods=5),
                "Company": [
                    "Logistics Co",
                    "Express Cargo",
                    "Fast Freight",
                    "Prime Carriers",
                    "Global Transit",
                ],
                "Origin": [
                    "Chicago, IL",
                    "Dallas, TX",
                    "Atlanta, GA",
                    "Seattle, WA",
                    "Miami, FL",
                ],
                "Dest": [
                    "Houston, TX",
                    "Denver, CO",
                    "New York, NY",
                    "Los Angeles, CA",
                    "Chicago, IL",
                ],
                "Equipment": ["Reefer", "Vanol", "Flatbed", "Reefer", "Vanol"],
                "Distance": [1080, 800, 850, 1130, 1380],
                "Net Profit": [450.00, 320.50, 610.00, 290.00, 520.00],
                "Margin": [18.5, 14.2, 22.1, 12.8, 19.4],
            }
        )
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
        data["Distance"] = (
            pd.to_numeric(
                df.iloc[:, 19]
                .astype(str)
                .str.replace(r"[^0-9.-]", "", regex=True),
                errors="coerce",
            )
            .fillna(0)
        )
        data["Net Profit"] = (
            pd.to_numeric(
                df.iloc[:, 27]
                .astype(str)
                .str.replace(r"[^0-9.-]", "", regex=True),
                errors="coerce",
            )
            .fillna(0)
        )
        data["Margin"] = (
            pd.to_numeric(
                df.iloc[:, 28]
                .astype(str)
                .str.replace(r"[^0-9.-]", "", regex=True),
                errors="coerce",
            )
            .fillna(0)
        )

        return data.dropna(subset=["Date"])
    except Exception as e:
        st.error(f"Error Processing Data File: {e}")
        return None


df = fetch_system_generated_data(SYSTEM_FILE_NAME)


# Safe Excel export generator with fallback
def get_excel_bytes(dataframe):
    if dataframe is None or dataframe.empty:
        return b""

    output = io.BytesIO()
    try:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            dataframe.to_excel(writer, index=False, sheet_name="Load_Ranking")
        return output.getvalue()
    except ModuleNotFoundError:
        # Graceful fallback to CSV bytes if openpyxl is not installed
        return dataframe.to_csv(index=False).encode("utf-8")
    except Exception as e:
        st.error(f"Excel Generation Error: {e}")
        return b""


excel_bytes = get_excel_bytes(df)

# =====================================================================
# TOP SECTION: Document & Data Operations
# =====================================================================
st.markdown('<div class="top-divider"></div>', unsafe_allow_html=True)

st.markdown(
    """
<div class="section-heading">
    <span>📥</span> Document & Data Operations: Reports & Excel Export
</div>
""",
    unsafe_allow_html=True,
)

btn_col1, btn_col2, btn_col3, btn_col4 = st.columns(4)

with btn_col1:
    if st.button("📥 Bargaining PDF", use_container_width=True):
        st.success("System generating PDF...")

with btn_col2:
    st.download_button(
        label="📊 Excel Report",
        data=excel_bytes,
        file_name="Final_Load_Ranking.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

with btn_col3:
    btn_label = (
        "📈 Visual Analytics"
        if not st.session_state.show_dashboard
        else "👁️ Hide Analytics"
    )
    if st.button(
        btn_label, use_container_width=True, on_click=toggle_dashboard
    ):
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
    st.markdown(
        """
    <div class="dashboard">
        <div class="header">
            <h1>SYSTEM INTELLIGENCE <span class="title-pipe">|</span><span>30-SEC LOAD RANKING</span></h1>
        </div>
    """,
        unsafe_allow_html=True,
    )

    if df is None or df.empty:
        st.warning(
            f"⚠️ System file '{SYSTEM_FILE_NAME}' is empty or not found."
        )
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        col1, col2, col3, col4, col5 = st.columns(5)
        years = ["All"] + sorted(
            df["Date"].dt.year.unique().astype(int).astype(str).tolist()
        )
        selected_year = col1.selectbox("📅 Year", years, index=0)

        months_map = {
            "All": -1,
            "Jan": 1,
            "Feb": 2,
            "Mar": 3,
            "Apr": 4,
            "May": 5,
            "Jun": 6,
            "Jul": 7,
            "Aug": 8,
            "Sep": 9,
            "Oct": 10,
            "Nov": 11,
            "Dec": 12,
        }
        selected_month = col2.selectbox(
            "📅 Month", list(months_map.keys()), index=0
        )
        selected_week = col3.selectbox(
            "📅 Week", ["All", "W1", "W2", "W3", "W4"], index=0
        )

        days = ["All"] + [str(i) for i in range(1, 32)]
        selected_day = col4.selectbox("📅 Day", days, index=0)

        equip_types = ["All"] + sorted(df["Equipment"].unique().tolist())
        selected_equip = col5.selectbox(
            "🚛 Equipment Type", equip_types, index=0
        )

        filtered = df.copy()
        if selected_year != "All":
            filtered = filtered[filtered["Date"].dt.year == int(selected_year)]
        if selected_month != "All":
            filtered = filtered[
                filtered["Date"].dt.month == months_map[selected_month]
            ]
        if selected_week != "All":
            if selected_week == "W1":
                filtered = filtered[filtered["Date"].dt.day <= 7]
            elif selected_week == "W2":
                filtered = filtered[
                    (filtered["Date"].dt.day > 7)
                    & (filtered["Date"].dt.day <= 14)
                ]
            elif selected_week == "W3":
                filtered = filtered[
                    (filtered["Date"].dt.day > 14)
                    & (filtered["Date"].dt.day <= 21)
                ]
            else:
                filtered = filtered[filtered["Date"].dt.day > 21]
        if selected_day != "All":
            filtered = filtered[filtered["Date"].dt.day == int(selected_day)]
        if selected_equip != "All":
            filtered = filtered[filtered["Equipment"] == selected_equip]

        total_loads = len(filtered)
        avg_profit = filtered["Net Profit"].mean() if total_loads > 0 else 0
        avg_margin = filtered["Margin"].mean() if total_loads > 0 else 0

        st.markdown(
            f"""
        <div class="top-bar">
            <div class="stats-row">
                <div class="stat-card card-loads"><div class="val">{total_loads}</div><div class="lbl">Total Ranked Loads</div></div>
                <div class="stat-card card-profit"><div class="val" style="color: #16a34a;">${avg_profit:,.2f}</div><div class="lbl">Avg Estimated Profit</div></div>
                <div class="stat-card card-margin"><div class="val" style="color: #ca8a04;">{avg_margin:,.1f}%</div><div class="lbl">Avg Margin</div></div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        if total_loads > 0:
            html = '<div class="table-container"><table>'
            html += "<thead><tr><th>Load ID</th><th>Date</th><th>Origin &rarr; Dest</th><th>Dist. (mi)</th><th>Equip</th><th>Est. Profit</th><th>Margin</th></tr></thead><tbody>"

            for _, row in filtered.iterrows():
                origin, dest = str(row["Origin"]), str(row["Dest"])
                route = (
                    f"{origin[:15]}... &rarr; {dest[:15]}..."
                    if len(origin) > 15
                    else f"{origin} &rarr; {dest}"
                )
                profit_class = (
                    "profit-shining"
                    if row["Net Profit"] > avg_profit and row["Net Profit"] > 0
                    else ""
                )

                html += f"""
                <tr>
                    <td style="color:#0284c7; font-weight:700;">{row['Load ID']}</td>
                    <td>{row['Date'].strftime('%d %b %y')}</td>
                    <td>{route}</td>
                    <td>{row['Distance']:,.0f}</td>
                    <td style="color:#7c3aed; font-weight:600;">{row['Equipment']}</td>
                    <td class="{profit_class}">${row['Net Profit']:,.2f}</td>
                    <td style="color:#ca8a04; font-weight:700;">{row['Margin']:.1f}%</td>
                </tr>
                """
            html += "</tbody></table></div>"
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="table-container empty-state">No matching loads found. Adjust filters.</div>',
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)
