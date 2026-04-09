from copy import deepcopy
from typing import List
from uuid import uuid4

import streamlit as st

from core.constants import DEFAULT_STAGE_DETAILS, DEFAULT_STATE, PROJECT_DEADLINE
from core.storage import load_state, now_str, save_state


def safe_int(value, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def safe_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _normalize_stage_details(raw: dict) -> dict:
    normalized = {}
    source = raw or {}
    for key, value in source.items():
        try:
            norm_key = str(int(key))
        except Exception:
            norm_key = str(key)
        normalized[norm_key] = deepcopy(value) if isinstance(value, dict) else {
            "goal": "",
            "summary": "",
            "owner": "",
            "due": "",
            "desc": "",
        }

    for key, value in DEFAULT_STAGE_DETAILS.items():
        skey = str(key)
        normalized.setdefault(skey, deepcopy(value))

    return normalized


def ensure_state_schema(state: dict) -> dict:
    for key, value in DEFAULT_STATE.items():
        if key not in state:
            state[key] = deepcopy(value)

    state["stage_details"] = _normalize_stage_details(state.get("stage_details", {}))

    for item in state.get("checklist", []):
        item.setdefault("stage_no", 1)

    for item in state.get("gantt", []):
        item.setdefault("stage_no", 1)
        item.setdefault("owner", "")
        item.setdefault("start", "")
        item.setdefault("end", "")

    state.setdefault("worklogs", [])
    state.setdefault("stage_memos", [])
    state.setdefault("stage_comments", [])
    state.setdefault("member_notes", [])
    state.setdefault("daily_reports", [])
    state.setdefault("notifications", [])
    state.setdefault("activity_logs", [])

    return state


def sync_stage_states() -> None:
    state = st.session_state.state
    stages = state["stages"]

    active_idx = 0
    for i, stage in enumerate(stages):
        if stage["st"] == "active":
            active_idx = i
            break

    for i, stage in enumerate(stages):
        if i < active_idx:
            stage["st"] = "done"
            stage["pct"] = 100
        elif i == active_idx:
            stage["st"] = "active"
            if safe_int(stage.get("pct", 0)) <= 0:
                stage["pct"] = 1
        else:
            stage["st"] = "wait"
            if safe_int(stage.get("pct", 0)) < 0:
                stage["pct"] = 0


def init_state() -> None:
    if "state" not in st.session_state:
        st.session_state.state = ensure_state_schema(load_state())
        sync_stage_states()
        save_state(st.session_state.state)


def get_state() -> dict:
    return st.session_state.state


def member_names() -> List[str]:
    return [m["name"] for m in st.session_state.state["members"]]


def matches(text, keyword) -> bool:
    if not keyword:
        return True
    return keyword.lower() in (text or "").lower()


def calc_overall_pct() -> int:
    stages = st.session_state.state["stages"]
    if not stages:
        return 0
    return int(round(sum(safe_int(s.get("pct", 0)) for s in stages) / len(stages)))


def get_active_stage() -> dict:
    stages = st.session_state.state["stages"]
    return next((s for s in stages if s["st"] == "active"), stages[0])


def get_stage(stage_no: int) -> dict:
    stages = st.session_state.state["stages"]
    return next((s for s in stages if s["n"] == stage_no), stages[0])


def get_stage_detail(stage_no: int) -> dict:
    return st.session_state.state["stage_details"].get(str(stage_no), {})


def set_active_stage(index: int) -> None:
    state = st.session_state.state
    stages = state["stages"]

    for i, stage in enumerate(stages):
        if i < index:
            stage["st"] = "done"
            stage["pct"] = 100
        elif i == index:
            stage["st"] = "active"
            if safe_int(stage["pct"]) == 0:
                stage["pct"] = 1
        else:
            stage["st"] = "wait"
            if safe_int(stage["pct"]) > 100:
                stage["pct"] = 0

    save_state(state)


def calc_dday() -> int:
    return max((PROJECT_DEADLINE - __import__("datetime").date.today()).days, 0)


def latest_notice():
    notices = st.session_state.state["notices"]
    if not notices:
        return None
    return sorted(notices, key=lambda x: x.get("date", ""), reverse=True)[0]


def unread_count() -> int:
    return sum(1 for x in st.session_state.state["notifications"] if not x.get("read", False))


def notify(ntype: str, user: str, text: str, silent_notification: bool = False) -> None:
    state = st.session_state.state

    state["activity_logs"].insert(
        0,
        {"id": str(uuid4()), "user": user, "action": text, "time": now_str()},
    )
    state["activity_logs"] = state["activity_logs"][:120]

    if not silent_notification:
        state["notifications"].insert(
            0,
            {
                "id": str(uuid4()),
                "type": ntype,
                "user": user,
                "text": text,
                "time": now_str(),
                "read": False,
            },
        )
        state["notifications"] = state["notifications"][:120]

    save_state(state)


def update_member_status(member_id: str, new_status: str) -> None:
    state = st.session_state.state
    member = next((m for m in state["members"] if m["id"] == member_id), None)
    if member is None:
        return

    old_status = member["status"]
    if old_status == new_status:
        return

    member["status"] = new_status
    member["last_activity"] = f"상태 변경 · {now_str()}"
    save_state(state)
    notify("status", member["name"], f"상태를 '{new_status}'(으)로 변경했습니다.", silent_notification=False)


def build_executive_summary() -> str:
    active = get_active_stage()["name"]
    overall = calc_overall_pct()

    waiting_count = sum(1 for x in st.session_state.state["checklist"] if x["s"] == "wait")
    ing_count = sum(1 for x in st.session_state.state["checklist"] if x["s"] == "ing")

    if overall >= 65:
        status_line = "전체 일정 대비 비교적 안정적으로 진행 중입니다."
    elif overall >= 40:
        status_line = "핵심 단계는 진행 중이나 후속 작업 정렬이 필요합니다."
    else:
        status_line = "전반적인 진행 속도 보완이 필요한 상태입니다."

    return (
        f"현재 활성 단계는 '{active}'이며, 전체 진행률은 {overall}%입니다. "
        f"{status_line} 진행 중 작업 {ing_count}건, 대기 작업 {waiting_count}건이 확인됩니다."
    )


def build_risk_summary() -> list[str]:
    state = st.session_state.state
    risks = []

    low_progress = [x for x in state["gantt"] if safe_int(x["pct"]) < 40 and x["status"] != "done"]
    waiting_items = [x for x in state["checklist"] if x["s"] == "wait"]
    dday = calc_dday()

    if low_progress:
        risks.append("일부 간트 항목의 진행률이 40% 미만입니다.")
    if len(waiting_items) >= 3:
        risks.append("대기 중인 체크리스트 항목이 다수 존재합니다.")
    if dday <= 14:
        risks.append("발표 일정이 임박해 후반 작업 집중 관리가 필요합니다.")

    if not risks:
        return ["현재 특별한 리스크는 없으며 정상 범위로 판단됩니다."]
    return risks[:3]


def stage_checklist(stage_no: int) -> list[dict]:
    return [x for x in st.session_state.state["checklist"] if safe_int(x.get("stage_no", 1)) == stage_no]


def stage_gantt(stage_no: int) -> list[dict]:
    return [x for x in st.session_state.state["gantt"] if safe_int(x.get("stage_no", 1)) == stage_no]


def stage_worklogs(stage_no: int) -> list[dict]:
    return [x for x in st.session_state.state["worklogs"] if safe_int(x.get("stage_no", 1)) == stage_no]


def stage_memos(stage_no: int) -> list[dict]:
    return [x for x in st.session_state.state["stage_memos"] if safe_int(x.get("stage_no", 1)) == stage_no]


def stage_comments(stage_no: int) -> list[dict]:
    return [x for x in st.session_state.state["stage_comments"] if safe_int(x.get("stage_no", 1)) == stage_no]


def member_reports(member_name: str) -> list[dict]:
    return [x for x in st.session_state.state["daily_reports"] if x.get("name") == member_name]


def member_worklogs(member_name: str) -> list[dict]:
    return [x for x in st.session_state.state["worklogs"] if x.get("member") == member_name]


def member_notes(member_name: str) -> list[dict]:
    return [x for x in st.session_state.state["member_notes"] if x.get("member") == member_name]


