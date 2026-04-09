import streamlit as st

from core.constants import PROJECT_DEADLINE, PROJECT_START, STATUS_COLORS, STATUS_LABELS
from core.state import (
    calc_dday,
    calc_overall_pct,
    get_active_stage,
    get_stage_detail,
    notify,
    set_active_stage,
    update_member_status,
)
from core.storage import save_state
from ui.components import status_chip


def render_sidebar() -> None:
    state = st.session_state.state

    st.sidebar.markdown("### 통합 제어 패널")

    stage_labels = [f"{s['n']}. {s['name']}" for s in state["stages"]]
    active_idx = next((i for i, s in enumerate(state["stages"]) if s["st"] == "active"), 0)

    selected_stage_label = st.sidebar.selectbox("활성 단계", stage_labels, index=active_idx)
    selected_stage_index = stage_labels.index(selected_stage_label)

    new_stage_pct = st.sidebar.slider(
        "선택 단계 진행률",
        min_value=0,
        max_value=100,
        value=int(state["stages"][selected_stage_index]["pct"]),
        step=1,
    )

    s1, s2 = st.sidebar.columns(2)
    with s1:
        if st.button("단계 적용", use_container_width=True):
            set_active_stage(selected_stage_index)
            state["stages"][selected_stage_index]["pct"] = new_stage_pct
            save_state(state)
            notify("edit", "허성우", f"활성 단계를 '{state['stages'][selected_stage_index]['name']}'(으)로 변경했습니다.")
            st.rerun()

    with s2:
        if st.button("진행률 저장", use_container_width=True):
            state["stages"][selected_stage_index]["pct"] = new_stage_pct
            save_state(state)
            notify("edit", "허성우", f"단계 '{state['stages'][selected_stage_index]['name']}' 진행률을 저장했습니다.")
            st.rerun()

    st.sidebar.markdown("### 단계 목록")
    for stage in state["stages"]:
        detail = get_stage_detail(stage["n"])
        with st.sidebar.container():
            st.markdown(
                f"""
                <div class="stage-item {'active' if stage['st']=='active' else ''}">
                    <div class="info-row">
                        <div style="font-weight:800;color:#1f2430;font-size:.93rem;">{stage["n"]}. {stage["name"]}</div>
                        {status_chip(stage["st"])}
                    </div>
                    <div class="small-muted-2" style="margin-top:5px;">담당자 {detail.get("owner","-")} · 마감 {detail.get("due","-")}</div>
                    <div class="progress-shell" style="margin-top:8px;">
                        <div class="progress-fill" style="width:{stage["pct"]}%;"></div>
                    </div>
                    <div class="small-muted" style="margin-top:4px;">진행률 {stage["pct"]}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.page_link(
                "pages/5_단계상세.py",
                label=f"{stage['name']} 상세 보기",
                icon="📌",
            )

    st.sidebar.markdown("### 팀 상태")
    for member in state["members"]:
        st.sidebar.markdown(
            f"""
            <div class="member-item" style="margin-bottom:6px;">
                <div class="info-row">
                    <div>
                        <div style="font-weight:700;">
                            <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{STATUS_COLORS[member["status"]]};margin-right:6px;"></span>
                            {member["name"]}
                        </div>
                        <div class="small-muted" style="margin-top:3px;">{member["role"]}</div>
                        <div class="small-muted-2" style="margin-top:4px;">{member["last_activity"]}</div>
                    </div>
                    <div class="chip">{STATUS_LABELS[member["status"]]}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        new_status = st.sidebar.selectbox(
            f"{member['name']} 상태",
            options=list(STATUS_LABELS.keys()),
            index=list(STATUS_LABELS.keys()).index(member["status"]),
            format_func=lambda x: STATUS_LABELS[x],
            key=f"member_status_{member['id']}",
            label_visibility="collapsed",
        )

        if new_status != member["status"]:
            update_member_status(member["id"], new_status)
            st.rerun()

    st.sidebar.page_link("pages/6_팀상태.py", label="팀 상태 상세", icon="👥")

    st.sidebar.markdown("### 프로젝트 요약")
    overall = calc_overall_pct()
    dday = calc_dday()
    active_stage_name = get_active_stage()["name"]

    st.sidebar.markdown(
        f"""
        <div class="panel-card">
            <div class="small-muted">시작일 {PROJECT_START.isoformat()}</div>
            <div class="small-muted">마감일 {PROJECT_DEADLINE.isoformat()}</div>
            <div class="small-muted" style="margin-top:6px;">현재 단계</div>
            <div style="font-weight:800;color:#1c2129;">{active_stage_name}</div>
            <div class="small-muted" style="margin-top:6px;">전체 진행률</div>
            <div style="font-weight:800;color:#1c2129;">{overall}%</div>
            <div class="small-muted" style="margin-top:6px;">남은 일정</div>
            <div style="font-weight:800;color:#1c2129;">D-{dday}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

