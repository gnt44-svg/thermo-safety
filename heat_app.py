import streamlit as st
import math

st.set_page_config(
    page_title="THERMO SAFETY",
    page_icon="🌡️"
)

st.title("🌡️ THERMO SAFETY")
st.subheader("체감온도 계산기")

ta = st.number_input(
    "기온 (℃)", 20.0, 50.0, 35.0
)

rh = st.number_input(
    "상대습도 (%)", 5.0, 99.0, 50.0
)

if st.button("체감온도 계산", use_container_width=True):

    tw = (
        ta * math.atan(0.151977 * (rh + 8.313659)**0.5)
        + math.atan(ta + rh)
        - math.atan(rh - 1.67633)
        + 0.00391838 * rh**1.5
        * math.atan(0.023101 * rh)
        - 4.686035
    )

    at = (
        -0.2442 + 0.55399 * tw
        + 0.45535 * ta
        - 0.0022 * tw**2
        + 0.00278 * tw * ta
        + 3.0
    )

    st.metric("체감온도", f"{at:.2f} ℃")

st.divider()
st.caption("산출식 출처: 기상청 기상자료개방포털")
st.caption("THERMO SAFETY v1.0")
st.warning("개발용 시제품입니다. 고열 작업 안전 판정에는 사용하지 마십시오.")
