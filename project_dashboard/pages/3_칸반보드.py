from uuid import uuid4
import streamlit as st

from core.constants import KANBAN_COLUMNS, PROJECT_NAME
from core.state import init_state, matches, notify
from core.storage import save_state
from ui.components import page_link_row
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 칸반보드", page_icon="🗂️", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state

page_link_row()
st.title("칸반보드")

search_keyword = st.text_input("칸반 검색", placeholder="카드 제목 또는 메타 검색")
kb_cols = st.columns(len(KANBAN_COLUMNS))

for col_idx, col_name in enumerate(KANBAN_COLUMNS):
    items = state["kanban"].setdefault(col_name, [])
    filtered = [x for x in items if matches(x.get("title", ""), search_keyword) or matches(x.get("meta", ""), search_keyword)]
    with kb_cols[col_idx]:
        st.markdown(f"#### {col_name}")
        for item in filtered:
            st.markdown(
                f"""
                <div class="notice-item" style="margin-bottom:6px;">
                    <div style="font-weight:700;">{item["title"]}</div>
                    <div class="small-muted" style="margin-top:4px;">{item["meta"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if not filtered:
            st.info("항목 없음")

st.markdown("---")
st.subheader("칸반 카드 관리")
for col_name in KANBAN_COLUMNS:
    st.markdown(f"### {col_name}")
    items = state["kanban"].setdefault(col_name, [])
    for item in items:
        r1, r2, r3 = st.columns([2.1, 1.7, 1.0], vertical_alignment="top")
        with r1:
            kt = st.text_input("카드 제목", value=item["title"], key=f"kb_t_{item['id']}")
        with r2:
            km = st.text_input("카드 메타", value=item["meta"], key=f"kb_m_{item['id']}")
        with r3:
            move_to = st.selectbox("이동", KANBAN_COLUMNS, index=KANBAN_COLUMNS.index(col_name), key=f"kb_mv_{item['id']}")

        b1, b2 = st.columns(2)
        with b1:
            if st.button("카드 저장", key=f"kb_save_{item['id']}", use_container_width=True):
                item["title"] = kt.strip() or item["title"]
                item["meta"] = km.strip() or item["meta"]
                if move_to != col_name:
                    moved_item = item.copy()
                    state["kanban"][col_name] = [x for x in state["kanban"][col_name] if x["id"] != item["id"]]
                    state["kanban"][move_to].append(moved_item)
                save_state(state)
                notify("edit", "허성우", f"칸반 카드 '{item['title']}'을 저장했습니다.")
                st.rerun()
        with b2:
            if st.button("카드 삭제", key=f"kb_del_{item['id']}", use_container_width=True):
                state["kanban"][col_name] = [x for x in state["kanban"][col_name] if x["id"] != item["id"]]
                save_state(state)
                notify("delete", "허성우", f"칸반 카드 '{item['title']}'을 삭제했습니다.")
                st.rerun()

    st.markdown("---")
    nk_title = st.text_input("새 카드 제목", key=f"nk_t_{col_name}")
    nk_meta = st.text_input("새 카드 메타", value="허성우 · 신규 카드", key=f"nk_m_{col_name}")
    if st.button(f"{col_name} 카드 추가", key=f"nk_add_{col_name}", use_container_width=True):
        if nk_title.strip():
            state["kanban"][col_name].append({"id": str(uuid4()), "title": nk_title.strip(), "meta": nk_meta.strip()})
            save_state(state)
            notify("edit", "허성우", f"칸반 카드 '{nk_title.strip()}'을 추가했습니다.")
            st.rerun()

