import calendar
from datetime import date
import streamlit as st

from core.constants import CHECK_STATUS_LABELS, PROJECT_DEADLINE, PROJECT_START, STAGE_STATUS_LABELS
from core.state import safe_int


def status_chip(stage_status: str) -> str:
    color_map = {"done": "#22c55e", "active": "#d1a500", "wait": "#9ca3af"}
    label = STAGE_STATUS_LABELS.get(stage_status, "대기")
    color = color_map.get(stage_status, "#9ca3af")
    return f"<span class='chip' style='border-color:{color}55;color:{color};'>{label}</span>"


def gantt_label(status: str) -> str:
    return CHECK_STATUS_LABELS.get(status, status)


def color_for_status(status: str) -> str:
    return {"done": "#22c55e", "ing": "#d1a500", "wait": "#9ca3af"}.get(status, "#9ca3af")


def render_circle_progress(pct, label: str) -> None:
    value = max(0, min(100, safe_int(pct)))
    st.markdown(
        f"""
        <div class="circle-wrap">
            <div class="circle-core" style="--p:{value};">
                <div class="circle-inner">
                    <div class="circle-pct">{value}%</div>
                    <div class="circle-label">{label}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_link_row():
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.page_link("main.py", label="메인", icon="🏠")
    with c2:
        st.page_link("pages/1_공지사항.py", label="공지", icon="📢")
    with c3:
        st.page_link("pages/2_체크리스트.py", label="체크", icon="✅")
    with c4:
        st.page_link("pages/3_칸반보드.py", label="칸반", icon="🗂️")
    with c5:
        st.page_link("pages/4_파일_메모.py", label="파일", icon="📁")
    with c6:
        st.page_link("pages/6_팀상태.py", label="팀 상태", icon="👥")


def render_calendar_card(target_date: date, title: str = "프로젝트 일정") -> None:
    year = target_date.year
    month = target_date.month
    cal = calendar.monthcalendar(year, month)
    today = date.today()
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]

    cells = ""
    for week in cal:
        row = ""
        for d in week:
            if d == 0:
                row += '<div class="cal-cell empty"></div>'
            else:
                cls = "cal-cell"
                cell_date = date(year, month, d)
                if cell_date == today:
                    cls += " today"
                if cell_date == PROJECT_START:
                    cls += " start"
                if cell_date == PROJECT_DEADLINE:
                    cls += " deadline"
                row += f'<div class="{cls}">{d}</div>'
        cells += f'<div class="cal-row">{row}</div>'

    headers = "".join([f'<div class="cal-head">{w}</div>' for w in weekdays])

    st.markdown(
        f"""
        <div class="panel-card">
            <div class="info-row">
                <div>
                    <div class="section-label">{title}</div>
                    <div class="panel-title">{year}년 {month}월</div>
                </div>
            </div>
            <div class="calendar-box">
                <div class="cal-header">{headers}</div>
                {cells}
            </div>
            <div class="calendar-legend">
                <span class="legend-item"><span class="legend-dot today"></span>오늘</span>
                <span class="legend-item"><span class="legend-dot start"></span>시작일</span>
                <span class="legend-item"><span class="legend-dot deadline"></span>마감일</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

