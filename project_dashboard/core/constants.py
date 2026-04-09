import os
from datetime import date

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
DATA_FILE = os.path.join(DATA_DIR, "dashboard_state.json")

PROJECT_NAME = "3차 프로젝트"
PROJECT_START = date(2026, 4, 6)
PROJECT_DEADLINE = date(2026, 5, 12)

STATUS_LABELS = {
    "online": "온라인",
    "away": "자리비움",
    "offline": "오프라인",
}

STATUS_COLORS = {
    "online": "#22c55e",
    "away": "#f59e0b",
    "offline": "#9ca3af",
}

STAGE_STATUS_LABELS = {
    "done": "완료",
    "active": "진행중",
    "wait": "대기",
}

CHECK_STATUS_LABELS = {
    "done": "완료",
    "ing": "진행 중",
    "wait": "대기",
}

KANBAN_COLUMNS = ["초안 작성", "피드백 반영", "수정 중", "완료"]

DEFAULT_STAGE_DETAILS = {
    1: {
        "goal": "기안서의 문제정의, 서비스 구조, 핵심 기능, 수익모델을 정리한다.",
        "summary": "발표와 문서 산출물의 기준이 되는 단계",
        "owner": "김동욱",
        "due": "2026-04-12",
        "desc": "서비스 구조/핵심 기능/발표자료 연계 문구를 정리하는 단계입니다.",
    },
    2: {
        "goal": "프로젝트에서 사용할 데이터 출처와 수집 범위를 고정한다.",
        "summary": "수집 대상, 확보 상태, 결측 여부 확인",
        "owner": "허성우",
        "due": "2026-04-16",
        "desc": "데이터 확보 범위와 정제 기준을 문서화합니다.",
    },
    3: {
        "goal": "유사 사례와 논문, 벤치마크 자료를 정리한다.",
        "summary": "논문/자료 조사 및 인사이트 정리",
        "owner": "김규림",
        "due": "2026-04-18",
        "desc": "주요 참고문헌과 관련 아이디어를 축적합니다.",
    },
    4: {
        "goal": "데이터 전처리 및 기초 분석을 수행한다.",
        "summary": "EDA, 파생변수, 품질 검증",
        "owner": "허성우",
        "due": "2026-04-24",
        "desc": "데이터 구조와 핵심 패턴을 검토합니다.",
    },
    5: {
        "goal": "핵심 변수 간 상관관계를 분석한다.",
        "summary": "영향 변수와 해석 포인트 도출",
        "owner": "손준호",
        "due": "2026-04-27",
        "desc": "상관관계/가설 검증 결과를 정리합니다.",
    },
    6: {
        "goal": "머신러닝 모델을 설계하고 검증한다.",
        "summary": "모델링, 평가, 개선",
        "owner": "김진우",
        "due": "2026-05-04",
        "desc": "학습/평가/결과 비교를 수행합니다.",
    },
    7: {
        "goal": "최종 앱 구현과 시연 준비를 완료한다.",
        "summary": "UI, 배포, 발표 시연",
        "owner": "허성우",
        "due": "2026-05-10",
        "desc": "최종 Streamlit 앱 및 발표 준비 단계입니다.",
    },
}

DEFAULT_STATE = {
    "stages": [
        {"n": 1, "name": "기안서 작성", "pct": 68, "st": "active"},
        {"n": 2, "name": "데이터 수집", "pct": 0, "st": "wait"},
        {"n": 3, "name": "논문 조사", "pct": 0, "st": "wait"},
        {"n": 4, "name": "데이터 분석", "pct": 0, "st": "wait"},
        {"n": 5, "name": "상관관계 분석", "pct": 0, "st": "wait"},
        {"n": 6, "name": "머신러닝", "pct": 0, "st": "wait"},
        {"n": 7, "name": "앱 개발", "pct": 0, "st": "wait"},
    ],
    "stage_details": DEFAULT_STAGE_DETAILS,
    "members": [
        {"id": "mem_hs", "initials": "HS", "name": "허성우", "role": "관리자", "status": "offline", "last_activity": "최근 활동 없음"},
        {"id": "mem_kd", "initials": "KD", "name": "김동욱", "role": "팀장", "status": "offline", "last_activity": "최근 활동 없음"},
        {"id": "mem_kr", "initials": "KR", "name": "김규림", "role": "조원", "status": "offline", "last_activity": "최근 활동 없음"},
        {"id": "mem_sj", "initials": "SJ", "name": "손준호", "role": "조원", "status": "offline", "last_activity": "최근 활동 없음"},
        {"id": "mem_jw", "initials": "JW", "name": "김진우", "role": "조원", "status": "offline", "last_activity": "최근 활동 없음"},
    ],
    "gantt": [
        {"id": "g1", "task": "기획 배경 및 목적 정리", "stage_no": 1, "owner": "김동욱", "start": "2026-04-06", "end": "2026-04-08", "pct": 100, "status": "done"},
        {"id": "g2", "task": "서비스 구조도 작성", "stage_no": 1, "owner": "허성우", "start": "2026-04-08", "end": "2026-04-12", "pct": 80, "status": "ing"},
        {"id": "g3", "task": "핵심 기능 정의", "stage_no": 1, "owner": "김규림", "start": "2026-04-09", "end": "2026-04-13", "pct": 70, "status": "ing"},
        {"id": "g4", "task": "수익 모델 정리", "stage_no": 1, "owner": "김진우", "start": "2026-04-10", "end": "2026-04-16", "pct": 35, "status": "ing"},
        {"id": "g5", "task": "발표용 초안 작성", "stage_no": 1, "owner": "손준호", "start": "2026-04-15", "end": "2026-04-20", "pct": 0, "status": "wait"},
        {"id": "g6", "task": "최종 기안서 검토 및 제출", "stage_no": 1, "owner": "김동욱", "start": "2026-05-08", "end": "2026-05-10", "pct": 0, "status": "wait"},
    ],
    "checklist": [
        {"id": "c1", "stage_no": 1, "name": "프로젝트 개요 작성", "s": "done", "who": "김동욱", "d": "2026-04-08"},
        {"id": "c2", "stage_no": 1, "name": "문제 정의 작성", "s": "done", "who": "허성우", "d": "2026-04-09"},
        {"id": "c3", "stage_no": 1, "name": "핵심 기능 정리", "s": "ing", "who": "김규림", "d": "2026-04-12"},
        {"id": "c4", "stage_no": 1, "name": "기대 효과 정리", "s": "wait", "who": "김동욱", "d": "2026-04-18"},
        {"id": "c5", "stage_no": 1, "name": "수익 모델 작성", "s": "wait", "who": "김진우", "d": "2026-04-22"},
    ],
    "kanban": {
        "초안 작성": [
            {"id": "k1", "title": "서비스 구조 1차 초안", "meta": "김동욱 · 2026-04-10"},
            {"id": "k2", "title": "핵심 기능 문구 정리", "meta": "허성우 · 2026-04-11"},
        ],
        "피드백 반영": [
            {"id": "k3", "title": "문제 정의 문장 다듬기", "meta": "김규림 · 진행 중"},
        ],
        "수정 중": [
            {"id": "k4", "title": "수익 모델 표현 수정", "meta": "김진우 · 검토 필요"},
        ],
        "완료": [
            {"id": "k5", "title": "프로젝트 개요 초안 완료", "meta": "김동욱 · 완료"},
        ],
    },
    "memo_text": "기안서 작성 단계 기준으로 기능/수익모델/발표 연계 흐름을 계속 맞춰야 함.",
    "files": [],
    "notices": [
        {
            "id": "n1",
            "title": "기안서 작성 단계 전환",
            "author": "김동욱",
            "text": "현재 활성 단계를 데이터 분석이 아닌 기안서 작성으로 전환합니다. 이후 산출물도 해당 기준으로 맞춰주세요.",
            "date": "2026-04-08 09:10",
        },
        {
            "id": "n2",
            "title": "서비스 구조도 우선 작성",
            "author": "허성우",
            "text": "기획 배경과 핵심 기능 정리 후 서비스 구조도를 먼저 고정합니다.",
            "date": "2026-04-08 11:20",
        },
    ],
    "notifications": [],
    "activity_logs": [],
    "daily_reports": [],
    "worklogs": [
        {"id": "w1", "stage_no": 1, "member": "허성우", "date": "2026-04-09", "hours": 3.5, "text": "메인 구조 및 사이드바 흐름 점검"},
        {"id": "w2", "stage_no": 1, "member": "김동욱", "date": "2026-04-09", "hours": 2.0, "text": "기안서 구조 수정"},
    ],
    "stage_memos": [
        {"id": "sm1", "stage_no": 1, "writer": "허성우", "date": "2026-04-09", "text": "발표용 문구와 실제 서비스 기능 문구를 분리해서 관리할 것."}
    ],
    "stage_comments": [
        {"id": "sc1", "stage_no": 1, "writer": "김동욱", "date": "2026-04-09 10:10", "text": "서비스 구조도는 오늘 안에 1차 고정 필요."}
    ],
    "member_notes": [
        {"id": "mn1", "member": "허성우", "date": "2026-04-09", "text": "메인페이지 기능 연결성 보완 필요"}
    ],
}

