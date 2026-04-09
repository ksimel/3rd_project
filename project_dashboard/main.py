from datetime import date
import streamlit as st

from core.constants import PROJECT_NAME
from core.state import (
    build_executive_summary,
    build_risk_summary,
    calc_dday,
    calc_overall_pct,
    get_active_stage,
    get_stage_detail,
    init_state,
    latest_notice,
    matches,
    unread_count,
)
from core.storage import save_state
from ui.components import color_for_status, gantt_label, page_link_row, render_calendar_card, render_circle_progress
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=PROJECT_NAME, page_icon="📘", layout="wide", initial_sidebar_state="expanded")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
active_stage = get_active_stage()
overall_pct = calc_overall_pct()
dday = calc_dday()
unread = unread_count()
latest = latest_notice()

top_search, top_alarm = st.columns([5.1, 1.4])
with top_search:
    search_keyword = st.text_input(
        "search",
        placeholder="🔍 공지사항, 체크리스트, 칸반, 파일, 단계 검색...",
        key="main_search",
        label_visibility="collapsed",
    )
with top_alarm:
    with st.popover(f"🔔 알림 ({unread})", use_container_width=True):
        p1, p2 = st.columns(2)
        with p1:
            if st.button("전체 읽음", use_container_width=True):
                for n in state["notifications"]:
                    n["read"] = True
                save_state(state)
                st.rerun()
        with p2:
            if st.button("전체 삭제", use_container_width=True):
                state["notifications"] = []
                save_state(state)
                st.rerun()
        if not state["notifications"]:
            st.info("알림이 없습니다.")
        else:
            for item in state["notifications"][:10]:
                st.markdown(
                    f"""
                    <div class="compact-card" style="margin-bottom:6px;">
                        <div style="font-weight:700;">{item["user"]}</div>
                        <div class="small-muted-2" style="margin-top:4px;">{item["text"]}</div>
                        <div class="small-muted" style="margin-top:4px;">{item["time"]}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

page_link_row()

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.markdown(f'<div class="metric-card"><div class="mc-label">전체 진행률</div><div class="mc-value">{overall_pct}%</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-card"><div class="mc-label">현재 단계</div><div class="mc-value">{active_stage["name"]}</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-card"><div class="mc-label">남은 일정</div><div class="mc-value">D-{dday}</div></div>', unsafe_allow_html=True)
with m4:
    st.markdown(f'<div class="metric-card"><div class="mc-label">공지사항</div><div class="mc-value">{len(state["notices"])}건</div></div>', unsafe_allow_html=True)
with m5:
    st.markdown(f'<div class="metric-card"><div class="mc-label">업무일지</div><div class="mc-value">{len(state["daily_reports"])}건</div></div>', unsafe_allow_html=True)

if latest:
    st.markdown(
        f"""
        <div class="panel-card" style="background:#fffdf6;border-color:#eadfae;margin-top:14px;">
            <div class="section-label">최신 공지사항</div>
            <div class="panel-title">{latest["title"]}</div>
            <div class="small-muted" style="margin-top:3px;">{latest["author"]} · {latest["date"]}</div>
            <div style="margin-top:8px;line-height:1.6;font-size:.92rem;">{latest["text"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

left, mid, right = st.columns([1.0, 1.2, 1.35], vertical_alignment="top")

with left:
    st.markdown('<div class="panel-card"><div class="panel-title" style="font-size:.95rem;">현재 단계 진행률</div>', unsafe_allow_html=True)
    render_circle_progress(active_stage["pct"], active_stage["name"])
    detail = get_stage_detail(active_stage["n"])
    st.markdown(
        f"""
        <div class="compact-card" style="margin-top:8px;">
            <div class="small-muted">단계 목표</div>
            <div class="small-muted-2" style="margin-top:4px;">{detail.get("goal","")}</div>
            <div class="small-muted" style="margin-top:8px;">담당자 {detail.get("owner","-")} · 마감 {detail.get("due","-")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/5_단계상세.py", label="현재 단계 상세 이동", icon="📌")
    st.markdown("</div>", unsafe_allow_html=True)

with mid:
    render_calendar_card(date.today(), "프로젝트 일정 캘린더")

with right:
    st.markdown('<div class="panel-card"><div class="panel-title" style="font-size:.95rem;">Executive Summary</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="compact-card" style="line-height:1.7;">{build_executive_summary()}</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title" style="font-size:.95rem;margin-top:10px;">리스크 요약</div>', unsafe_allow_html=True)
    for risk in build_risk_summary():
        st.markdown(
            f"""
            <div class="check-item" style="margin-top:6px;">
                <div style="font-weight:700;">검토 필요</div>
                <div class="small-muted-2" style="margin-top:4px;">{risk}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("### 단계별 실행 공간")
stage_cols = st.columns(3)
filtered_stages = [s for s in state["stages"] if matches(s["name"], search_keyword)]
for idx, stage in enumerate(filtered_stages):
    with stage_cols[idx % 3]:
        detail = get_stage_detail(stage["n"])
        st.markdown(
            f"""
            <div class="stage-item" style="min-height:150px;">
                <div class="info-row">
                    <div style="font-weight:800;">{stage["n"]}. {stage["name"]}</div>
                    <div class="chip">{stage["pct"]}%</div>
                </div>
                <div class="small-muted-2" style="margin-top:6px;">{detail.get("summary","")}</div>
                <div class="small-muted" style="margin-top:10px;">담당자 {detail.get("owner","-")} · 마감 {detail.get("due","-")}</div>
                <div class="progress-shell" style="margin-top:10px;">
                    <div class="progress-fill" style="width:{stage["pct"]}%;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link("pages/5_단계상세.py", label=f"{stage['name']} 상세", icon="➡️")

bottom_left, bottom_right = st.columns([1.0, 1.4], vertical_alignment="top")
with bottom_left:
    st.markdown('<div class="panel-card"><div class="panel-title" style="font-size:.95rem;">최근 공지 / 활동</div>', unsafe_allow_html=True)
    for notice in sorted(state["notices"], key=lambda x: x.get("date", ""), reverse=True)[:3]:
        if not (matches(notice["title"], search_keyword) or matches(notice["text"], search_keyword)):
            continue
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:800;">{notice["title"]}</div>
                <div class="small-muted" style="margin-top:4px;">{notice["author"]} · {notice["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{notice["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="panel-title" style="font-size:.95rem;margin-top:12px;">최근 활동 로그</div>', unsafe_allow_html=True)
    for log in state["activity_logs"][:5]:
        st.markdown(
            f"""
            <div class="activity-item" style="margin-top:6px;">
                <div style="font-weight:700;">{log["user"]}</div>
                <div class="small-muted-2" style="margin-top:4px;">{log["action"]}</div>
                <div class="small-muted" style="margin-top:4px;">{log["time"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

with bottom_right:
    st.markdown('<div class="panel-card"><div class="panel-title" style="font-size:.95rem;">간트 요약</div>', unsafe_allow_html=True)
    shown = 0
    for item in state["gantt"]:
        if not matches(item["task"], search_keyword):
            continue
        shown += 1
        pct = int(item["pct"])
        status = item["status"]
        cls = "progress-orange"
        if status == "done":
            cls = "progress-green"
        elif status == "wait":
            cls = "progress-gray"
        st.markdown(
            f"""
            <div class="check-item" style="margin-top:6px;">
                <div class="info-row">
                    <div style="font-weight:700;">{item["task"]}</div>
                    <div class="chip" style="border-color:{color_for_status(status)}55;color:{color_for_status(status)};">{gantt_label(status)}</div>
                </div>
                <div class="small-muted" style="margin-top:4px;">단계 {item.get("stage_no","-")} · {item.get("owner","-")} · {item.get("start","")} ~ {item.get("end","")}</div>
                <div class="progress-shell" style="margin-top:8px;">
                    <div class="progress-fill {cls}" style="width:{pct}%;"></div>
                </div>
                <div class="small-muted" style="margin-top:4px;">진행률 {pct}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if shown == 0:
        st.info("검색 조건에 맞는 간트 항목이 없습니다.")
    st.markdown("</div>", unsafe_allow_html=True)

