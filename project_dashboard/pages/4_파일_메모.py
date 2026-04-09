from uuid import uuid4
import mimetypes
import os
import streamlit as st

from core.constants import PROJECT_NAME
from core.state import init_state, matches, member_names, notify
from core.storage import delete_file, save_state, save_uploaded_file
from ui.components import page_link_row
from ui.sidebar import render_sidebar
from ui.styles import apply_global_styles

st.set_page_config(page_title=f"{PROJECT_NAME} · 파일/메모", page_icon="📁", layout="wide")

init_state()
apply_global_styles()
render_sidebar()

state = st.session_state.state
members = member_names()

page_link_row()
st.title("파일 · 메모")

left, right = st.columns([1.0, 1.55], vertical_alignment="top")

with left:
    st.subheader("파일 업로드")
    uploads = st.file_uploader("파일 직접 등록", accept_multiple_files=True, type=None, help="업로드 파일은 data/uploads 폴더에 저장됩니다.")
    uploader_name = st.selectbox("업로더", members, index=0)
    if uploads and st.button("업로드 저장", use_container_width=True):
        saved_count = 0
        for up in uploads:
            meta = save_uploaded_file(up)
            state["files"].insert(0, meta)
            saved_count += 1
            notify("upload", uploader_name, f"파일 '{up.name}'을 업로드했습니다.")
        save_state(state)
        st.success(f"{saved_count}개 파일 업로드 완료")
        st.rerun()

    st.markdown("---")
    st.subheader("업로드 목록")
    search_keyword = st.text_input("파일 검색", placeholder="파일명 검색")
    shown_file = 0
    for fmeta in state["files"]:
        if not matches(fmeta.get("name", ""), search_keyword):
            continue
        shown_file += 1
        exists = os.path.exists(fmeta["path"])
        mime = mimetypes.guess_type(fmeta["name"])[0] or "application/octet-stream"
        st.markdown(
            f"""
            <div class="file-row" style="margin-bottom:6px;">
                <div style="font-weight:700;">📄 {fmeta["name"]}</div>
                <div class="small-muted" style="margin-top:4px;">{fmeta.get("uploaded_at")} · {fmeta.get("size")} bytes</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        f1, f2 = st.columns(2)
        with f1:
            if exists:
                with open(fmeta["path"], "rb") as fp:
                    st.download_button("다운로드", data=fp.read(), file_name=fmeta["name"], mime=mime, key=f"dl_{fmeta['id']}", use_container_width=True)
            else:
                st.caption("파일이 없습니다.")
        with f2:
            if st.button("파일 삭제", key=f"del_{fmeta['id']}", use_container_width=True):
                delete_file(fmeta["path"])
                state["files"] = [x for x in state["files"] if x["id"] != fmeta["id"]]
                save_state(state)
                notify("delete", uploader_name, f"파일 '{fmeta['name']}'을 삭제했습니다.")
                st.rerun()
    if shown_file == 0:
        st.info("검색 조건에 맞는 파일이 없습니다.")

with right:
    st.subheader("공용 메모")
    memo_writer = st.selectbox("메모 작성자", members, index=0, key="memo_writer")
    memo_text = st.text_area("메모", value=state.get("memo_text", ""), height=220)
    m1, m2 = st.columns(2)
    with m1:
        if st.button("메모 저장", use_container_width=True):
            state["memo_text"] = memo_text
            save_state(state)
            notify("edit", memo_writer, "공용 메모를 저장했습니다.")
            st.rerun()
    with m2:
        if st.button("메모 초기화", use_container_width=True):
            state["memo_text"] = ""
            save_state(state)
            notify("delete", memo_writer, "공용 메모를 초기화했습니다.")
            st.rerun()

    st.markdown("---")
    st.subheader("업무일지")
    report_name = st.selectbox("작성자", members, index=0, key="report_name")
    report_date = st.date_input("날짜")
    report_text = st.text_area("업무일지 내용", height=120, key="report_text")
    if st.button("업무일지 등록", use_container_width=True):
        if report_text.strip():
            state["daily_reports"].insert(
                0,
                {"id": str(uuid4()), "name": report_name, "date": report_date.isoformat(), "text": report_text.strip()}
            )
            save_state(state)
            notify("edit", report_name, "업무일지를 등록했습니다.")
            st.rerun()
        else:
            st.warning("업무일지 내용을 입력하세요.")

    if state["daily_reports"]:
        st.markdown("##### 최근 업무일지")
        for report in state["daily_reports"][:8]:
            st.markdown(
                f"""
                <div class="notice-item" style="margin-bottom:6px;">
                    <div style="font-weight:700;">{report["name"]}</div>
                    <div class="small-muted" style="margin-top:4px;">{report["date"]}</div>
                    <div class="small-muted-2" style="margin-top:6px;">{report["text"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


