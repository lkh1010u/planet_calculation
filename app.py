import time
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# 1. 페이지 기본 설정
st.set_page_config(
    page_title="행성별 위성 공전 시뮬레이터",
    page_icon="🪐",
    layout="wide",
)

# 어두운 우주 배경 커스텀 CSS
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b0d17;
        color: #f0f2f6;
    }
    div[data-testid="stMetric"] {
        background-color: #161b2e;
        border: 1px solid #2d375a;
        padding: 12px 16px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 2. 행성 및 위성 데이터
PLANET_DATA = {
    "지구": {
        "color": "#4da6ff",
        "size": 32,
        "mass": "5.97 × 10²⁴ kg",
        "radius_km": "6,371 km",
        "desc": "생명체가 살아가는 푸른 행성으로, 1개의 큰 자연 위성(달)을 가지고 있습니다.",
        "satellites": [
            {
                "name": "달 (Moon)",
                "r": 2.2,
                "period_days": 27.3,
                "speed": 1.0,
                "size": 12,
                "color": "#d9d9d9",
                "feature": "지구의 조석 간만(밀물·썰물)을 일으킴",
            }
        ],
    },
    "화성": {
        "color": "#ff6b4a",
        "size": 26,
        "mass": "6.42 × 10²³ kg",
        "radius_km": "3,390 km",
        "desc": "붉은 행성으로 불리며, 소행성이 포획된 것으로 추정되는 작은 위성 2개를 가지고 있습니다.",
        "satellites": [
            {
                "name": "포보스 (Phobos)",
                "r": 1.5,
                "period_days": 0.32,
                "speed": 3.2,
                "size": 9,
                "color": "#c9a89d",
                "feature": "화성 표면에서 매우 가깝고 빠르게 공전함",
            },
            {
                "name": "데이모스 (Deimos)",
                "r": 2.8,
                "period_days": 1.26,
                "speed": 1.4,
                "size": 8,
                "color": "#b0a295",
                "feature": "포보스보다 멀고 작은 불규칙 모양의 위성",
            },
        ],
    },
    "목성": {
        "color": "#e3a869",
        "size": 42,
        "mass": "1.90 × 10²⁷ kg",
        "radius_km": "69,911 km",
        "desc": "태양계에서 가장 큰 행성으로, 갈릴레이가 발견한 4대 위성을 비롯해 수많은 위성이 있습니다.",
        "satellites": [
            {
                "name": "이오 (Io)",
                "r": 1.7,
                "period_days": 1.77,
                "speed": 3.5,
                "size": 11,
                "color": "#f4d03f",
                "feature": "태양계에서 화산 활동이 가장 활발함",
            },
            {
                "name": "유로파 (Europa)",
                "r": 2.3,
                "period_days": 3.55,
                "speed": 2.3,
                "size": 10,
                "color": "#a9cce3",
                "feature": "두꺼운 얼음 지각 아래 거대한 바다가 존재할 가능성",
            },
            {
                "name": "가니메데 (Ganymede)",
                "r": 3.0,
                "period_days": 7.15,
                "speed": 1.5,
                "size": 15,
                "color": "#bfc9ca",
                "feature": "태양계에서 가장 큰 위성 (수성보다 큼)",
            },
            {
                "name": "칼리스토 (Callisto)",
                "r": 3.8,
                "period_days": 16.69,
                "speed": 0.9,
                "size": 13,
                "color": "#808b96",
                "feature": "오래된 충돌 구덩이(크레이터)가 매우 많음",
            },
        ],
    },
    "토성": {
        "color": "#f5d78e",
        "size": 38,
        "mass": "5.68 × 10²⁶ kg",
        "radius_km": "58,232 km",
        "desc": "아름다운 얼음 고리를 가진 행성으로, 두꺼운 대기를 가진 타이탄 등 개성 있는 위성들이 돕니다.",
        "satellites": [
            {
                "name": "엔셀라두스 (Enceladus)",
                "r": 1.8,
                "period_days": 1.37,
                "speed": 3.2,
                "size": 9,
                "color": "#eaf2f8",
                "feature": "남극에서 얼음 물기둥(간헐천)을 뿜어냄",
            },
            {
                "name": "테티스 (Tethys)",
                "r": 2.3,
                "period_days": 1.89,
                "speed": 2.5,
                "size": 10,
                "color": "#d5dbdb",
                "feature": "대부분 얼음으로 이루어진 밝은 위성",
            },
            {
                "name": "레아 (Rhea)",
                "r": 2.9,
                "period_days": 4.52,
                "speed": 1.6,
                "size": 11,
                "color": "#aeb6bf",
                "feature": "토성에서 두 번째로 큰 위성",
            },
            {
                "name": "타이탄 (Titan)",
                "r": 3.9,
                "period_days": 15.95,
                "speed": 0.85,
                "size": 15,
                "color": "#f0b27a",
                "feature": "짙은 질소 대기와 메탄 강·바다가 존재함",
            },
        ],
    },
}

# 3. 세션 상태 초기화
if "is_playing" not in st.session_state:
    st.session_state.is_playing = True
if "sim_time" not in st.session_state:
    st.session_state.sim_time = 0.0

# 4. 사이드바 설정
with st.sidebar:
    st.header("⚙️ 시뮬레이터 설정")

    selected_planet = st.selectbox(
        "행성 선택",
        list(PLANET_DATA.keys()),
        index=2,
    )

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶️ 재생", use_container_width=True):
            st.session_state.is_playing = True
    with col2
