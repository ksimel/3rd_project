from uuid import uuid4
import streamlit as st

from core.constants import PROJECT_NAME, STATUS_COLORS, STATUS_LABELS
from core.state import (
    init_state,
    member_names,
    member_notes,
    member_reports,
    member_worklogs,
    notify,
    update_member_status,
)
from core.storage import save_state
from ui.components import page_link_row
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 팀상태", page_icon="👥", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
members = member_names()

page_link_row()
st.title("팀 상태 상세")

selected_member = st.selectbox("팀원 선택", members, index=0)
member = next((m for m in state["members"] if m["name"] == selected_member), state["members"][0])

top1, top2, top3 = st.columns(3)
with top1:
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="section-label">기본 정보</div>
            <div class="panel-title">{member["name"]}</div>
            <div class="small-muted-2" style="margin-top:6px;">역할 {member["role"]}</div>
            <div class="small-muted" style="margin-top:6px;">최근 활동 {member["last_activity"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with top2:
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="section-label">현재 상태</div>
            <div class="panel-title">
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{STATUS_COLORS[member["status"]]};margin-right:8px;"></span>
                {STATUS_LABELS[member["status"]]}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    new_status = st.selectbox("상태 변경", list(STATUS_LABELS.keys()), index=list(STATUS_LABELS.keys()).index(member["status"]), format_func=lambda x: STATUS_LABELS[x])
    if st.button("상태 반영", use_container_width=True):
        update_member_status(member["id"], new_status)
        st.rerun()

with top3:
    reports = member_reports(selected_member)
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="section-label">요약</div>
            <div class="small-muted-2">업무일지 {len(reports)}건</div>
            <div class="small-muted-2" style="margin-top:6px;">업무로그 {len(member_worklogs(selected_member))}건</div>
            <div class="small-muted-2" style="margin-top:6px;">개인메모 {len(member_notes(selected_member))}건</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

tabs = st.tabs(["업무일지", "업무로그", "개인 메모", "일일 보고 등록"])

with tabs[0]:
    items = member_reports(selected_member)
    if not items:
        st.info("등록된 업무일지가 없습니다.")
    for row in items:
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{row["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{row["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[1]:
    items = member_worklogs(selected_member)
    if not items:
        st.info("등록된 업무로그가 없습니다.")
    for row in items:
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">단계 {row.get("stage_no", "-")} · {row["date"]}</div>
                <div class="small-muted" style="margin-top:4px;">{row["hours"]}시간</div>
                <div class="small-muted-2" style="margin-top:6px;">{row["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[2]:
    note_text = st.text_area("개인 메모", key="member_note_text")
    if st.button("개인 메모 저장", use_container_width=True):
        if note_text.strip():
            state["member_notes"].insert(
                0,
                {"id": str(uuid4()), "member": selected_member, "date": __import__("datetime").date.today().isoformat(), "text": note_text.strip()},
            )
            save_state(state)
            notify("edit", selected_member, "개인 메모를 저장했습니다.")
            st.rerun()

    for row in member_notes(selected_member):
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{row["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{row["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[3]:
    report_date = st.date_input("날짜", key="team_report_date")
    report_text = st.text_area("일일 보고 내용", key="team_report_text", height=120)
    if st.button("일일 보고 등록", use_container_width=True):
        if report_text.strip():
            state["daily_reports"].insert(
                0,
                {"id": str(uuid4()), "name": selected_member, "date": report_date.isoformat(), "text": report_text.strip()},
            )
            save_state(state)
            notify("edit", selected_member, "일일 보고를 등록했습니다.")
            st.rerun()
