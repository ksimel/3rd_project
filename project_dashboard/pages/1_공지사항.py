from uuid import uuid4
import streamlit as st

from core.constants import PROJECT_NAME
from core.state import init_state, matches, member_names, notify
from core.storage import now_str, save_state
from ui.components import page_link_row
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 공지사항", page_icon="📢", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
members = member_names()

page_link_row()
st.title("공지사항")

title = st.text_input("제목", placeholder="공지 제목")
author = st.selectbox("작성자", members, index=0)
text = st.text_area("내용", height=180, placeholder="공지 내용을 입력하세요.")

if st.button("공지 등록", use_container_width=True):
    if title.strip() and text.strip():
        state["notices"].insert(
            0,
            {"id": str(uuid4()), "title": title.strip(), "author": author, "text": text.strip(), "date": now_str()},
        )
        save_state(state)
        notify("notice", author, f"공지사항 '{title.strip()}'을 등록했습니다.")
        st.rerun()
    else:
        st.warning("제목과 내용을 입력하세요.")

st.markdown("---")
search_keyword = st.text_input("공지 검색", placeholder="제목 또는 내용 검색")
notices = sorted(state["notices"], key=lambda x: x.get("date", ""), reverse=True)

for notice in notices:
    if not (matches(notice["title"], search_keyword) or matches(notice["text"], search_keyword)):
        continue
    st.markdown(
        f"""
        <div class="notice-item" style="margin-bottom:8px;">
            <div style="font-weight:800;">{notice["title"]}</div>
            <div class="small-muted" style="margin-top:4px;">{notice["author"]} · {notice["date"]}</div>
            <div class="small-muted-2" style="margin-top:8px;">{notice["text"]}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander(f"수정 / 삭제 · {notice['title']}"):
        nt = st.text_input("제목", value=notice["title"], key=f"nt_t_{notice['id']}")
        na = st.selectbox("작성자", members, index=members.index(notice["author"]) if notice["author"] in members else 0, key=f"nt_a_{notice['id']}")
        nx = st.text_area("내용", value=notice["text"], key=f"nt_x_{notice['id']}", height=120)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("공지 저장", key=f"save_{notice['id']}", use_container_width=True):
                notice["title"] = nt.strip() or notice["title"]
                notice["author"] = na
                notice["text"] = nx.strip() or notice["text"]
                notice["date"] = now_str()
                save_state(state)
                notify("edit", na, f"공지사항 '{notice['title']}'을 수정했습니다.")
                st.rerun()
        with c2:
            if st.button("공지 삭제", key=f"del_{notice['id']}", use_container_width=True):
                state["notices"] = [x for x in state["notices"] if x["id"] != notice["id"]]
                save_state(state)
                notify("delete", notice["author"], f"공지사항 '{notice['title']}'을 삭제했습니다.")
                st.rerun()

