from uuid import uuid4
import streamlit as st

from core.constants import CHECK_STATUS_LABELS, PROJECT_NAME
from core.state import init_state, matches, member_names, notify
from core.storage import save_state
from ui.components import page_link_row
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 체크리스트", page_icon="✅", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
members = member_names()

page_link_row()
st.title("체크리스트")

search_keyword = st.text_input("체크리스트 검색", placeholder="항목명 검색")

for item in state["checklist"]:
    if not matches(item["name"], search_keyword):
        continue

    color = "#22c55e" if item["s"] == "done" else "#d1a500" if item["s"] == "ing" else "#9ca3af"
    deco = "text-decoration:line-through;" if item["s"] == "done" else ""

    st.markdown(
        f"""
        <div class="check-item" style="margin-bottom:6px;">
            <div style="font-weight:700;color:{color};{deco}">{item["name"]}</div>
            <div class="small-muted" style="margin-top:4px;">단계 {item.get("stage_no",1)} · 담당자 {item["who"]} · 마감 {item["d"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5 = st.columns([2.0, 1.0, 1.2, 1.0, 1.0], vertical_alignment="top")
    with c1:
        new_name = st.text_input("항목명", value=item["name"], key=f"ck_name_{item['id']}")
    with c2:
        new_status = st.selectbox("상태", ["done", "ing", "wait"], index=["done", "ing", "wait"].index(item["s"]), key=f"ck_status_{item['id']}", format_func=lambda x: CHECK_STATUS_LABELS[x])
    with c3:
        new_owner = st.selectbox("담당자", members, index=members.index(item["who"]) if item["who"] in members else 0, key=f"ck_owner_{item['id']}")
    with c4:
        new_due = st.text_input("마감일", value=item["d"], key=f"ck_due_{item['id']}")
    with c5:
        new_stage_no = st.number_input("단계", min_value=1, max_value=7, value=int(item.get("stage_no", 1)), key=f"ck_stage_{item['id']}")

    a, b = st.columns(2)
    with a:
        if st.button("체크 저장", key=f"ck_save_{item['id']}", use_container_width=True):
            item["name"] = new_name.strip() or item["name"]
            item["s"] = new_status
            item["who"] = new_owner
            item["d"] = new_due.strip() or item["d"]
            item["stage_no"] = int(new_stage_no)
            save_state(state)
            notify("edit", new_owner, f"체크리스트 '{item['name']}'을 수정했습니다.")
            st.rerun()
    with b:
        if st.button("삭제", key=f"ck_del_{item['id']}", use_container_width=True):
            state["checklist"] = [x for x in state["checklist"] if x["id"] != item["id"]]
            save_state(state)
            notify("delete", item["who"], f"체크리스트 '{item['name']}'을 삭제했습니다.")
            st.rerun()

st.markdown("---")
st.subheader("체크리스트 추가")
n1, n2, n3, n4 = st.columns(4)
with n1:
    new_name = st.text_input("새 항목명")
with n2:
    new_owner = st.selectbox("새 담당자", members, index=0)
with n3:
    new_due = st.text_input("새 마감일", value="2026-04-15")
with n4:
    new_stage = st.number_input("연결 단계", min_value=1, max_value=7, value=1)

new_status = st.selectbox("새 상태", ["done", "ing", "wait"], format_func=lambda x: CHECK_STATUS_LABELS[x])

if st.button("체크리스트 추가", use_container_width=True):
    if new_name.strip():
        state["checklist"].append(
            {"id": str(uuid4()), "stage_no": int(new_stage), "name": new_name.strip(), "s": new_status, "who": new_owner, "d": new_due.strip()}
        )
        save_state(state)
        notify("edit", new_owner, f"체크리스트 '{new_name.strip()}'을 추가했습니다.")
        st.rerun()

