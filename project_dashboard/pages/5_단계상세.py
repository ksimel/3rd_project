from uuid import uuid4
import streamlit as st

from core.constants import CHECK_STATUS_LABELS, PROJECT_NAME
from core.state import (
    get_stage,
    get_stage_detail,
    init_state,
    member_names,
    notify,
    safe_float,
    stage_checklist,
    stage_comments,
    stage_gantt,
    stage_memos,
    stage_worklogs,
)
from core.storage import now_str, save_state
from ui.components import page_link_row, render_circle_progress
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 단계상세", page_icon="📌", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
members = member_names()

page_link_row()
st.title("단계 상세 페이지")

stage_options = [f"{s['n']}. {s['name']}" for s in state["stages"]]
default_index = next((i for i, s in enumerate(state["stages"]) if s["st"] == "active"), 0)
selected_label = st.selectbox("단계 선택", stage_options, index=default_index)
stage_no = int(selected_label.split(".")[0])
stage = get_stage(stage_no)
detail = get_stage_detail(stage_no)

h1, h2, h3 = st.columns([1.2, 1.2, 1.2], vertical_alignment="top")
with h1:
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="section-label">단계 요약</div>
            <div class="panel-title">{stage["n"]}. {stage["name"]}</div>
            <div class="small-muted-2" style="margin-top:8px;">{detail.get("summary","")}</div>
            <div class="small-muted" style="margin-top:10px;">담당자 {detail.get("owner","-")} · 마감 {detail.get("due","-")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h2:
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="section-label">단계 목표</div>
            <div class="small-muted-2" style="margin-top:6px;">{detail.get("goal","")}</div>
            <div class="small-muted-2" style="margin-top:10px;">{detail.get("desc","")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with h3:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    render_circle_progress(stage["pct"], stage["name"])
    st.markdown("</div>", unsafe_allow_html=True)

with st.expander("단계 기본정보 수정", expanded=False):
    d1, d2, d3 = st.columns(3)
    with d1:
        new_goal = st.text_area("목표", value=detail.get("goal", ""), height=100)
    with d2:
        new_summary = st.text_area("요약", value=detail.get("summary", ""), height=100)
    with d3:
        new_desc = st.text_area("설명", value=detail.get("desc", ""), height=100)
    d4, d5 = st.columns(2)
    with d4:
        new_owner = st.selectbox("담당자", members, index=members.index(detail.get("owner")) if detail.get("owner") in members else 0)
    with d5:
        new_due = st.text_input("마감일", value=detail.get("due", ""))
    if st.button("기본정보 저장", use_container_width=True):
        state["stage_details"][str(stage_no)] = {
            "goal": new_goal.strip(),
            "summary": new_summary.strip(),
            "owner": new_owner,
            "due": new_due.strip(),
            "desc": new_desc.strip(),
        }
        save_state(state)
        notify("edit", new_owner, f"{stage['name']} 단계 기본정보를 수정했습니다.")
        st.rerun()

tabs = st.tabs(["개요", "업무일지", "메모", "일일보고", "체크리스트", "댓글", "간트 관리", "히스토리"])

with tabs[0]:
    st.markdown("#### 단계 개요")
    st.markdown(
        f"""
        <div class="notice-item">
            <div style="font-weight:700;">단계 설명</div>
            <div class="small-muted-2" style="margin-top:6px;">{detail.get("desc","설명이 없습니다.")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tabs[1]:
    st.markdown("#### 업무일지 등록")
    w1, w2, w3 = st.columns(3)
    with w1:
        worker = st.selectbox("작성자", members, key="wl_member")
    with w2:
        work_date = st.date_input("날짜", key="wl_date")
    with w3:
        work_hours = st.number_input("투입 시간", min_value=0.0, max_value=24.0, step=0.5, value=1.0, key="wl_hours")
    work_text = st.text_area("업무 내용", key="wl_text")
    if st.button("업무일지 저장", use_container_width=True):
        if work_text.strip():
            state["worklogs"].insert(
                0,
                {
                    "id": str(uuid4()),
                    "stage_no": stage_no,
                    "member": worker,
                    "date": work_date.isoformat(),
                    "hours": float(work_hours),
                    "text": work_text.strip(),
                },
            )
            save_state(state)
            notify("edit", worker, f"{stage['name']} 단계에 업무일지를 등록했습니다.")
            st.rerun()

    for row in stage_worklogs(stage_no):
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{row["member"]}</div>
                <div class="small-muted" style="margin-top:4px;">{row["date"]} · {row["hours"]}시간</div>
                <div class="small-muted-2" style="margin-top:6px;">{row["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[2]:
    memo_writer = st.selectbox("메모 작성자", members, key="stage_memo_writer")
    memo_text = st.text_area("단계 메모", key="stage_memo_text")
    if st.button("메모 등록", use_container_width=True):
        if memo_text.strip():
            state["stage_memos"].insert(
                0,
                {"id": str(uuid4()), "stage_no": stage_no, "writer": memo_writer, "date": now_str(), "text": memo_text.strip()},
            )
            save_state(state)
            notify("edit", memo_writer, f"{stage['name']} 단계 메모를 등록했습니다.")
            st.rerun()

    for memo in stage_memos(stage_no):
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{memo["writer"]}</div>
                <div class="small-muted" style="margin-top:4px;">{memo["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{memo["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[3]:
    writer = st.selectbox("보고자", members, key="stage_report_writer")
    r_date = st.date_input("보고일", key="stage_report_date")
    r_text = st.text_area("일일보고 내용", key="stage_report_text")
    if st.button("일일보고 등록", use_container_width=True):
        if r_text.strip():
            state["daily_reports"].insert(
                0,
                {
                    "id": str(uuid4()),
                    "name": writer,
                    "stage_no": stage_no,
                    "date": r_date.isoformat(),
                    "text": r_text.strip(),
                },
            )
            save_state(state)
            notify("edit", writer, f"{stage['name']} 단계 일일보고를 등록했습니다.")
            st.rerun()

    for report in [x for x in state["daily_reports"] if int(x.get("stage_no", stage_no)) == stage_no][:10]:
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{report["name"]}</div>
                <div class="small-muted" style="margin-top:4px;">{report["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{report["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[4]:
    st.markdown("#### 단계 체크리스트")
    for item in stage_checklist(stage_no):
        color = "#22c55e" if item["s"] == "done" else "#d1a500" if item["s"] == "ing" else "#9ca3af"
        st.markdown(
            f"""
            <div class="check-item" style="margin-top:6px;">
                <div style="font-weight:700;color:{color};">{item["name"]}</div>
                <div class="small-muted" style="margin-top:4px;">담당자 {item["who"]} · 마감 {item["d"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        ck_name = st.text_input("새 항목명", key="stage_ck_name")
    with c2:
        ck_owner = st.selectbox("담당자", members, key="stage_ck_owner")
    with c3:
        ck_due = st.text_input("마감일", value="2026-04-15", key="stage_ck_due")
    with c4:
        ck_status = st.selectbox("상태", ["done", "ing", "wait"], format_func=lambda x: CHECK_STATUS_LABELS[x], key="stage_ck_status")
    if st.button("체크리스트 추가", use_container_width=True):
        if ck_name.strip():
            state["checklist"].append(
                {"id": str(uuid4()), "stage_no": stage_no, "name": ck_name.strip(), "s": ck_status, "who": ck_owner, "d": ck_due.strip()}
            )
            save_state(state)
            notify("edit", ck_owner, f"{stage['name']} 단계 체크리스트를 추가했습니다.")
            st.rerun()

with tabs[5]:
    comment_writer = st.selectbox("댓글 작성자", members, key="stage_comment_writer")
    comment_text = st.text_area("댓글", key="stage_comment_text")
    if st.button("댓글 등록", use_container_width=True):
        if comment_text.strip():
            state["stage_comments"].insert(
                0,
                {"id": str(uuid4()), "stage_no": stage_no, "writer": comment_writer, "date": now_str(), "text": comment_text.strip()},
            )
            save_state(state)
            notify("edit", comment_writer, f"{stage['name']} 단계 댓글을 등록했습니다.")
            st.rerun()

    for comment in stage_comments(stage_no):
        st.markdown(
            f"""
            <div class="notice-item" style="margin-top:6px;">
                <div style="font-weight:700;">{comment["writer"]}</div>
                <div class="small-muted" style="margin-top:4px;">{comment["date"]}</div>
                <div class="small-muted-2" style="margin-top:6px;">{comment["text"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tabs[6]:
    st.markdown("#### 간트 관리")
    for row in stage_gantt(stage_no):
        g1, g2, g3, g4, g5, g6 = st.columns([2.0, 1.0, 1.0, 1.0, 1.0, 1.0])
        with g1:
            task = st.text_input("작업명", value=row["task"], key=f"gt_task_{row['id']}")
        with g2:
            owner = st.selectbox("담당", members, index=members.index(row["owner"]) if row["owner"] in members else 0, key=f"gt_owner_{row['id']}")
        with g3:
            start = st.text_input("시작", value=row["start"], key=f"gt_start_{row['id']}")
        with g4:
            end = st.text_input("종료", value=row["end"], key=f"gt_end_{row['id']}")
        with g5:
            pct = st.number_input("진행률", min_value=0, max_value=100, value=int(row["pct"]), key=f"gt_pct_{row['id']}")
        with g6:
            status = st.selectbox("상태", ["done", "ing", "wait"], index=["done", "ing", "wait"].index(row["status"]), key=f"gt_status_{row['id']}")

        a, b = st.columns(2)
        with a:
            if st.button("간트 저장", key=f"gt_save_{row['id']}", use_container_width=True):
                row["task"] = task.strip()
                row["owner"] = owner
                row["start"] = start.strip()
                row["end"] = end.strip()
                row["pct"] = int(pct)
                row["status"] = status
                save_state(state)
                notify("edit", owner, f"{stage['name']} 단계 간트 항목 '{task}'을 수정했습니다.")
                st.rerun()
        with b:
            if st.button("간트 삭제", key=f"gt_del_{row['id']}", use_container_width=True):
                state["gantt"] = [x for x in state["gantt"] if x["id"] != row["id"]]
                save_state(state)
                notify("delete", owner, f"{stage['name']} 단계 간트 항목 '{task}'을 삭제했습니다.")
                st.rerun()

    st.markdown("---")
    ng1, ng2, ng3, ng4, ng5 = st.columns(5)
    with ng1:
        new_task = st.text_input("새 작업명", key="new_gantt_task")
    with ng2:
        new_owner = st.selectbox("담당자", members, key="new_gantt_owner")
    with ng3:
        new_start = st.text_input("시작일", value="2026-04-10", key="new_gantt_start")
    with ng4:
        new_end = st.text_input("종료일", value="2026-04-15", key="new_gantt_end")
    with ng5:
        new_pct = st.number_input("진행률", min_value=0, max_value=100, value=0, key="new_gantt_pct")
    new_status = st.selectbox("상태", ["done", "ing", "wait"], key="new_gantt_status")
    if st.button("간트 항목 추가", use_container_width=True):
        if new_task.strip():
            state["gantt"].append(
                {
                    "id": str(uuid4()),
                    "task": new_task.strip(),
                    "stage_no": stage_no,
                    "owner": new_owner,
                    "start": new_start.strip(),
                    "end": new_end.strip(),
                    "pct": int(new_pct),
                    "status": new_status,
                }
            )
            save_state(state)
            notify("edit", new_owner, f"{stage['name']} 단계 간트 항목 '{new_task.strip()}'을 추가했습니다.")
            st.rerun()

with tabs[7]:
    st.markdown("#### 변경 히스토리")
    related_logs = [x for x in state["activity_logs"] if stage["name"] in x["action"] or f"{stage_no}" in x["action"]][:20]
    if not related_logs:
        st.info("해당 단계 관련 히스토리가 아직 없습니다.")
    else:
        for log in related_logs:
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

