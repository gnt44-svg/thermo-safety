
import math
import base64
from pathlib import Path
import streamlit as st

VERSION = "v1.2.5"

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

[data-testid="InputInstructions"] {
    display: none !important;
}

[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInput"] button.step-up,
[data-testid="stNumberInput"] button.step-down {
    display: none !important;
}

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
    width: 54px;
    height: 54px;
    border-radius: 12px;
    object-fit: contain;
}

.ts-name {
    font-size: 1.3rem;
    font-weight: 800;
    letter-spacing: .025em;
    line-height: 1.2;
    color: #005486;
}

.ts-subtitle {
    font-size: .85rem;
    color: #64748B;
    margin-top: 4px;
}

.ts-result {
    padding: 22px 18px;
    border-radius: 14px;
    text-align: center;
    background: #FFFFFF;
}

.ts-result-note {
    padding-top: 12px;
    padding-bottom: 12px;
    font-size: .78rem;
    color: #64748B;
    line-height: 1.6;
}

.ts-level {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    font-size: 1.2rem;
    font-weight: 700;
}

.ts-level svg {
    flex-shrink: 0;
}

.ts-action {
    padding: 16px;
    background: #FFFFFF;
    border: 1px solid #DCE3EA;
    border-radius: 12px;
    margin-bottom: 12px;
    color: #163247;
}

.ts-action-title {
    font-size: .85rem;
    font-weight: 700;
    color: #005486;
    margin-bottom: 8px;
}

.ts-action-text {
    font-size: .95rem;
    line-height: 1.6;
}

.ts-guide-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 4px;
    border-bottom: 1px solid #DCE3EA;
}

.ts-guide-label {
    font-weight: 700;
}

.ts-guide-range {
    margin-left: auto;
    font-size: .85rem;
    color: #163247;
}

[data-testid="stFormSubmitButton"] button {
    min-height: 44px;
    border-radius: 10px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# 단색 SVG 심벌
def get_icon(kind, color, size=28):

    shapes = {
        "normal": """
<circle cx="12" cy="12" r="9"/>
<path d="M8 12l3 3 5-6"/>
""",

        "info": """
<circle cx="12" cy="12" r="9"/>
<path d="M12 11v6"/>
<circle cx="12" cy="7.5" r=".7"
fill="currentColor" stroke="none"/>
""",

        "caution": """
<circle cx="12" cy="12" r="9"/>
<path d="M12 6.5v6"/>
<circle cx="12" cy="16.5" r=".9"
fill="currentColor" stroke="none"/>
""",

        "warning": """
<path d="M10.3 4.8a2 2 0 0 1 3.4 0l8 14a2 2 0 0 1-1.7 3H4a2 2 0 0 1-1.7-3z"/>
<path d="M12 9v5"/>
<circle cx="12" cy="17.5" r=".9"
fill="currentColor" stroke="none"/>
""",

        "danger": """
<path d="M8 2.5h8l5.5 5.5v8L16 21.5H8L2.5 16V8z"/>
<path d="M12 6.5v6"/>
<circle cx="12" cy="16.5" r=".9"
fill="currentColor" stroke="none"/>
"""
    }

    shape = shapes.get(kind, shapes["info"])

    return f"""
<svg xmlns="http://www.w3.org/2000/svg"
width="{size}" height="{size}"
viewBox="0 0 24 24"
style="color:{color};display:block;"
fill="none"
stroke="{color}"
stroke-width="1.9"
stroke-linecap="round"
stroke-linejoin="round"
aria-hidden="true">
{shape}
</svg>
"""


# 상단 로고
logo = "🌡️"

if icon_path.exists():

    encoded = base64.b64encode(
        icon_path.read_bytes()
    ).decode("ascii")

    logo = (
        f'<img src="data:image/png;base64,{encoded}" '
        'alt="THERMO SAFETY">'
    )

st.markdown(f"""
<div class="ts-header">
{logo}
<div>
<div class="ts-name">THERMO SAFETY</div>
<div class="ts-subtitle">체감온도 계산기 · {VERSION}</div>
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
            "위험",
            "#C62828",
            "#FFF1F2",
            "danger",
            "긴급조치 작업 외 옥외작업 중지 권고"
        )

    elif at >= 35:
        return (
            "경고",
            "#C2410C",
            "#FFF7ED",
            "warning",
            "무더위 시간대 옥외작업 중지 권고"
        )

    elif at >= 33:
        return (
            "주의",
            "#997000",
            "#FFFBEB",
            "caution",
            "작업시간대 조정 또는 옥외작업 단축 권고"
        )

    elif at >= 31:
        return (
            "관심",
            "#005486",
            "#EFF6FF",
            "info",
            "냉방·통풍 및 온열질환 예방조치 확인"
        )

    else:
        return (
            "관심 기준 미만",
            "#64748B",
            "#F8FAFC",
            "info",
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
            help="온습도계에 표시되는 상대습도(%)를 입력하세요."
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

                level = "검증 범위 초과"
                color = "#C2410C"
                background = "#FFF7ED"
                kind = "warning"
                label = "외삽 추정 체감온도"

                action = (
                    "산출식의 검증 범위를 초과하였습니다. "
                    "고열 작업환경을 별도로 평가하세요."
                )

                note = "검증되지 않은 추정값 · 안전 판정 불가"

            else:

                level, color, background, kind, action = classify(at)

                label = "추정 체감온도"

                note = "반올림 전 산출값 기준 · 참고 분류"

            symbol = get_icon(kind, color, 28)

            # 결과 카드
            st.markdown(f"""
<div class="ts-result"
style="border:1px solid {color};
background:{background};color:{color};">

<div style="font-size:.85rem;font-weight:500;">
{label}
</div>

<div style="font-size:2.7rem;
font-weight:800;line-height:1.4;">
{at:.2f} ℃
</div>

<div class="ts-level">
{symbol}
<span>{level}</span>
</div>

</div>

<div class="ts-result-note">
계산에 사용한 값: {ta:.1f}℃ · {rh:.1f}%<br>
{note}
</div>
""", unsafe_allow_html=True)

            # 예방조치 안내
            if outside_range:

                st.warning(action)

            else:

                st.markdown(f"""
<div class="ts-action">
<div class="ts-action-title">예방조치 안내</div>
<div class="ts-action-text">{action}</div>
</div>
""", unsafe_allow_html=True)

            st.caption(
                "복사열·작업강도·보호구 미반영. "
                "작업 허용시간 산정 및 WBGT 측정을 "
                "대체하지 않습니다."
            )


# 체감온도 단계별 기준
with st.expander("체감온도 단계별 기준"):

    guides = [
        ("관심", "#005486", "info", "31℃ 이상 ~ 33℃ 미만"),
        ("주의", "#997000", "caution", "33℃ 이상 ~ 35℃ 미만"),
        ("경고", "#C2410C", "warning", "35℃ 이상 ~ 38℃ 미만"),
        ("위험", "#C62828", "danger", "38℃ 이상")
    ]

    for name, color, kind, temp_range in guides:

        symbol = get_icon(kind, color, 22)

        st.markdown(f"""
<div class="ts-guide-row">
{symbol}
<span class="ts-guide-label"
style="color:{color}">{name}</span>
<span class="ts-guide-range">{temp_range}</span>
</div>
""", unsafe_allow_html=True)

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

st.markdown(f"""
<div style="
text-align:center;
font-size:.75rem;
color:#64748B;
padding-top:8px;
padding-bottom:12px;">
Developed by 심재훈<br>
THERMO SAFETY · {VERSION}
</div>
""", unsafe_allow_html=True)
