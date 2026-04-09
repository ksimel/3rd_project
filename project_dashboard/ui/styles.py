import streamlit as st


def apply_global_styles() -> None:
    st.markdown(
        """
<style>
:root{
    --bg:#f6f7f9;
    --panel:#ffffff;
    --line:#e6e9ef;
    --line2:#d8dde6;
    --text:#16181d;
    --muted:#737b87;
    --title:#1b1e24;
    --accent:#d1a500;
    --green:#22c55e;
    --orange:#f59e0b;
    --red:#ef4444;
    --blue:#5b8def;
}
html, body, [class*="css"]{
    font-family:"Inter","Pretendard","Apple SD Gothic Neo",sans-serif;
    color:var(--text);
}
.stApp{
    background:linear-gradient(180deg,#f8f9fb 0%,#f3f5f8 100%);
}
.block-container{
    max-width:1200px !important;
    padding-top:4.2rem !important;
    padding-bottom:1rem !important;
    padding-left:1rem !important;
    padding-right:1rem !important;
}
.stTextInput input,
.stTextArea textarea,
.stDateInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div{
    background:#ffffff !important;
    color:var(--text) !important;
    border:1px solid var(--line2) !important;
    border-radius:10px !important;
    min-height:36px !important;
    font-size:.85rem !important;
}
.stButton > button,
.stDownloadButton > button{
    width:100%;
    min-height:34px !important;
    border-radius:10px !important;
    border:1px solid var(--line2) !important;
    background:#ffffff !important;
}
.panel-card,.compact-card,.stage-item,.member-item,.notice-item,.check-item,.file-row,.activity-item{
    background:var(--panel);
    border:1px solid var(--line);
    border-radius:12px;
    padding:10px 12px;
    box-shadow:0 1px 2px rgba(16,24,40,.04);
}
.metric-card{
    background:var(--panel);
    border:1px solid var(--line);
    border-radius:12px;
    padding:10px 12px;
    min-height:76px;
}
.metric-card .mc-label{
    font-size:.68rem;
    color:#8a7382;
    text-transform:uppercase;
    letter-spacing:.04em;
}
.metric-card .mc-value{
    font-size:1.15rem;
    font-weight:800;
    color:#1d2129;
    margin-top:4px;
}
.section-label{
    font-size:10px;
    letter-spacing:.12em;
    text-transform:uppercase;
    color:#8a7280;
}
.panel-title{
    font-size:15px;
    font-weight:800;
    color:var(--title);
    margin-top:3px;
}
.small-muted{font-size:11px;color:#8a93a0;}
.small-muted-2{font-size:12px;color:#6d7581;line-height:1.6;}
.chip{
    display:inline-flex;
    align-items:center;
    justify-content:center;
    padding:2px 8px;
    border-radius:999px;
    border:1px solid var(--line2);
    background:#fffdfa;
    font-size:10px;
}
.progress-shell{
    width:100%;
    height:8px;
    border-radius:999px;
    background:#f1f3f6;
    border:1px solid #e7ebf0;
    overflow:hidden;
}
.progress-fill{
    height:100%;
    border-radius:999px;
    background:linear-gradient(90deg,#c59b00,#d8b325,#ead27e);
}
.progress-green{ background:linear-gradient(90deg,#1da552,#22c55e,#73e59a); }
.progress-orange{ background:linear-gradient(90deg,#c18b06,#d1a500,#ecd782); }
.progress-gray{ background:linear-gradient(90deg,#9ca3af,#b0b7c2,#c3c9d2); }
.circle-wrap{
    position:relative;
    width:148px;height:148px;margin:0 auto;display:flex;align-items:center;justify-content:center;
}
.circle-core{
    --p:0;
    width:120px;height:120px;border-radius:50%;
    background:
      radial-gradient(closest-side,#ffffff 79%,transparent 80% 100%),
      conic-gradient(var(--accent) calc(var(--p)*1%),#edf0f4 0);
    display:flex;align-items:center;justify-content:center;border:1px solid var(--line);
}
.circle-inner{
    width:82px;height:82px;border-radius:50%;
    background:#ffffff;border:1px solid var(--line);
    display:flex;align-items:center;justify-content:center;flex-direction:column;
}
.circle-pct{ font-size:22px; font-weight:900; color:#1c2129; line-height:1; }
.circle-label{ margin-top:3px; font-size:9px; color:#7e8793; text-align:center; padding:0 4px; }
.cal-header,.cal-row{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;}
.cal-head{text-align:center;font-size:10px;color:#8a7382;padding:3px 0;}
.cal-cell{
    min-height:30px;border-radius:6px;border:1px solid var(--line);
    background:#ffffff;display:flex;align-items:center;justify-content:center;font-size:10px;
}
.cal-cell.empty{background:transparent;border:1px dashed #eef1f5;}
.cal-cell.today{border-color:#c8d8ff;background:#f4f8ff;}
.cal-cell.start{border-color:#bfe8cb;background:#f5fff8;}
.cal-cell.deadline{border-color:#ebd27a;background:#fffaf0;}
.calendar-legend{display:flex;gap:10px;flex-wrap:wrap;margin-top:8px;}
.legend-item{display:flex;align-items:center;gap:4px;font-size:10px;color:#7f8896;}
.legend-dot{width:7px;height:7px;border-radius:50%;}
.legend-dot.today{background:#5b8def;}
.legend-dot.start{background:#22c55e;}
.legend-dot.deadline{background:#d1a500;}
</style>
        """,
        unsafe_allow_html=True,
    )

