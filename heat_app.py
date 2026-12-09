
import math
import base64
from pathlib import Path
import streamlit as st

# 페이지 설정
icon_path = Path(__file__).with_name("icon.png")

st.set_page_config(
    page_title="THERMO SAFETY",
    page_icon=str(icon_path) if icon_path.exists() else "🌡️",
    layout="centered"
)

# UI 디자인
st.markdown("""
<style>
.block-container {
    max-width: 640px;
    padding: 3.1rem 1rem 1.5rem;
}

[data-testid="stVerticalBlock"] {
    gap: .65rem;
}

[data-testid="stHorizontalBlock"] {
    gap: .6rem;
}

/* Enter 안내 제거 */
[data-testid="InputInstructions"] {
    display: none !important;
}

/* 숫자 입력창의 증감 버튼 제거 */
[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInput"] button.step-up,
[data-testid="stNumberInput"] button.step-down {
    display: none !important;
}

/* 입력 숫자 강조 */
[data-testid="stNumberInput"] input {
    font-size: 1.15rem !important;
    font-weight: 500;
}

@media(max-width: 640px) {
    [data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
    }

    [data-testid="stColumn"],
    [data-testid="column"] {
        min-width: 0 !important;
        flex: 1 1 0 !important;
    }
}

.ts-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
}

.ts-header img {
    width: 48px;
    height: 48px;
    border-radius: 12px;
}

.ts-name {
    font-size: 1.3rem;
    font-weight: 800;
    letter-spacing: .025em;
    line-height: 1.2;
}

.ts-result {
    padding: 18px;
    border-radius: 14px;
    text-align: center;
}

.ts-result-note {
    padding-top: 12px;
    padding-bottom: 12px;
    font-size: .78rem;
    opacity: .7;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# 상단 로고
logo = "🌡️"

if icon_path.exists():
    encoded = base64.b64encode(
        icon_path.read_bytes()
    ).decode("ascii")

    logo = f'<img src="data:image/png;base64,{encoded}" alt="THERMO SAFETY">'

st.markdown(f"""
<div class="ts-header">
{logo}
<div>
<div class="ts-name">THERMO SAFETY</div>
<div style="font-size:.85rem;opacity:.8">
체감온도 계산기 · v1.2.3
</div>
</div>
</div>
""", unsafe_allow_html=True)

st.caption("온열환경 관리 · 참고용 시제품")


# 체감온도 계산 함수
def calculate(ta, rh):

    tw = (
        ta * math.atan(
            0.151977 * (rh + 8.313659)**0.5
        )
        + math.atan(ta + rh)
        - math.atan(rh - 1.67633)
        + 0.00391838 * rh**1.5
        * math.atan(0.023101 * rh)
        - 4.686035
    )

    at = (
        -0.2442
        + 0.55399 * tw
        + 0.45535 * ta
        - 0.0022 * tw**2
        + 0.00278 * tw * ta
        + 3.0
    )

    return at


# 체감온도 단계별 분류
def classify(at):

    if at >= 38:
        return (
            "🚨 위험",
            "#FCA5A5",
            "긴급조치 작업 외 옥외작업 중지 권고"
        )

    elif at >= 35:
        return (
            "⚠️ 경고",
            "#FDBA74",
            "무더위 시간대 옥외작업 중지 권고"
        )

    elif at >= 33:
        return (
            "❗ 주의",
            "#FDE047",
            "작업시간대 조정 또는 옥외작업 단축 권고"
        )

    elif at >= 31:
        return (
            "ℹ️ 관심",
            "#93C5FD",
            "냉방·통풍 및 온열질환 예방조치 확인"
        )

    else:
        return (
            "관심 기준 미만",
            "#CBD5E1",
            "작업환경 및 복사열 위험 별도 확인"
        )


# 입력 폼
with st.form(
    "heat_form",
    border=False,
    enter_to_submit=False
):

    col1, col2 = st.columns(2)

    with col1:
        ta = st.number_input(
            "기온 (℃)",
            min_value=20.0,
            value=None,
            step=0.1,
            format="%.1f",
            placeholder="기온 입력"
        )

    with col2:
        rh = st.number_input(
            "습도 (%)",
            min_value=5.0,
            max_value=99.0,
            value=None,
            step=0.1,
            format="%.1f",
            placeholder="습도 입력",
            help="온습도계의 상대습도(%)를 입력하세요."
        )

    submitted = st.form_submit_button(
        "체감온도 계산",
        type="primary",
        use_container_width=True
    )


# 계산 및 결과 출력
if submitted:

    if ta is None or rh is None:

        st.warning("기온과 습도를 모두 입력하세요.")

    elif not math.isfinite(ta) or not math.isfinite(rh):

        st.error("올바른 측정값을 입력하세요.")

    else:

        try:
            at = calculate(ta, rh)
        except OverflowError:
            at = float("nan")

        if not math.isfinite(at):

            st.error("계산할 수 없는 입력값입니다.")

        else:

            outside_range = ta > 50

            if outside_range:

                level = "⚠️ 검증 범위 초과"
                color = "#FDBA74"
                label = "외삽 추정 체감온도"

                action = (
                    "산출식의 검증 범위를 초과하였습니다. "
                    "고열 작업환경을 별도로 평가하세요."
                )

                note = "검증되지 않은 추정값 · 안전 판정 불가"

            else:

                level, color, action = classify(at)
                label = "추정 체감온도"
                note = "반올림 전 산출값 기준 · 참고 분류"

            st.markdown(f"""
<div class="ts-result"
style="border:1px solid {color};
background:#1C2633;color:{color}">

<div style="font-size:.8rem">
{label}
</div>

<div style="font-size:2.5rem;
font-weight:800;line-height:1.3">
{at:.2f} ℃
</div>

<div style="font-size:1.15rem;font-weight:700">
{level}
</div>

</div>

<div class="ts-result-note">
계산에 사용한 값: {ta:.1f}℃ · {rh:.1f}%<br>
{note}
</div>
""", unsafe_allow_html=True)

            if outside_range:

                st.warning(action)

            else:

                st.markdown("**예방조치 안내**")
                st.write(action)

            st.caption(
                "복사열·작업강도·보호구 미반영. "
                "작업 허용시간 산정 및 WBGT 측정을 "
                "대체하지 않습니다."
            )


# 체감온도 단계별 기준
with st.expander("체감온도 단계별 기준"):

    st.markdown("""
- 🔵 **관심** : 31℃ 이상 ~ 33℃ 미만
- 🟡 **주의** : 33℃ 이상 ~ 35℃ 미만
- 🟠 **경고** : 35℃ 이상 ~ 38℃ 미만
- 🔴 **위험** : 38℃ 이상
""")

    st.caption(
        "체감온도에 따른 참고 분류이며 "
        "공식 기상특보와는 별개입니다."
    )


# 사내 작업표준
with st.expander("사내 작업표준"):

    st.info("사내 승인 및 기준 검증 후 연동 예정")


# 출처 및 개발 정보
st.divider()

st.caption(
    "[산출식 출처: 기상청 기상자료개방포털]"
    "(https://data.kma.go.kr/climate/windChill/selectWindChillChart.do)"
)

st.caption("Stull(2011) 습구온도 추정식")
st.caption("단계 기준 참고: 한국산업안전보건공단")
st.caption("개발용 시제품 · 사내 적용 승인 전")

st.caption(
    "Developed by 심재훈 · THERMO SAFETY v1.2.3"
)
