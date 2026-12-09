
import streamlit as st
import math
from pathlib import Path

# 전용 아이콘 설정
icon_path = Path(__file__).with_name("icon.png")

st.set_page_config(
    page_title="THERMO SAFETY",
    page_icon=str(icon_path) if icon_path.exists() else "🌡️",
    layout="centered"
)

# 상단 화면
if icon_path.exists():
    st.image(str(icon_path), width=85)

st.title("THERMO SAFETY")
st.subheader("체감온도 계산기")

# 입력값 설정
ta = st.number_input(
    "기온 (℃)",
    min_value=20.0,
    max_value=50.0,
    value=35.0,
    step=0.1
)

rh = st.number_input(
    "상대습도 (%)",
    min_value=5.0,
    max_value=99.0,
    value=50.0,
    step=0.1
)

# 체감온도 계산
if st.button(
    "체감온도 계산",
    use_container_width=True,
    type="primary"
):

    # 습구온도 산출
    tw = (
        ta * math.atan(0.151977 * (rh + 8.313659)**0.5)
        + math.atan(ta + rh)
        - math.atan(rh - 1.67633)
        + 0.00391838 * rh**1.5
        * math.atan(0.023101 * rh)
        - 4.686035
    )

    # 기상청 체감온도 산출식
    at = (
        -0.2442 + 0.55399 * tw
        + 0.45535 * ta
        - 0.0022 * tw**2
        + 0.00278 * tw * ta
        + 3.0
    )

    st.divider()

    st.metric("체감온도", f"{at:.2f} ℃")

    # 체감온도 단계별 분류
    if at >= 38:
        st.error("🚨 위험")
    elif at >= 35:
        st.markdown("### :orange[⚠️ 경고]")
    elif at >= 33:
        st.warning("🟡 주의")
    elif at >= 31:
        st.info("🔵 관심")
    else:
        st.info("⚪ 관심 기준 미만")

    st.caption("반올림 전 산출값에 따른 참고 분류입니다.")

# 단계별 기준 안내
st.divider()

with st.expander("체감온도 단계별 기준"):
    st.markdown("""
    - 🔵 **관심** : 31℃ 이상 ~ 33℃ 미만
    - 🟡 **주의** : 33℃ 이상 ~ 35℃ 미만
    - 🟠 **경고** : 35℃ 이상 ~ 38℃ 미만
    - 🔴 **위험** : 38℃ 이상
    """)

# 하단 정보
st.divider()

st.caption("산출식 출처: 기상청 기상자료개방포털")
st.caption("단계 기준 참고: 한국산업안전보건공단")
st.caption("Developed by 심재훈")
st.caption("THERMO SAFETY v1.1")

st.warning(
    "개발용 시제품입니다. 복사열, 작업강도 및 보호구의 "
    "영향을 반영하지 않으며, 고열 작업의 안전 판정이나 "
    "공식 작업 기준을 대체하지 않습니다."
)
