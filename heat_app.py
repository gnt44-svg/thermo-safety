
import math
import base64
from pathlib import Path
import streamlit as st

# 페이지 및 아이콘 설정
icon_path = Path(__file__).with_name("icon.png")

st.set_page_config(
    page_title="THERMO SAFETY",
    page_icon=str(icon_path) if icon_path.exists() else "🌡️",
    layout="centered"
)

# 모바일 UI 디자인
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
체감온도 계산기 · v1.2.1
</div>
</div>
</div>
""", unsafe_allow_html=True)

st.caption("참고용 시제품 · 작업 허용 여부 판정 불가")


# 체감온도 계산 함수
def calculate(ta, rh):

    if not (20 <= ta <= 50 and 5 <= rh <= 99):
        raise ValueError("계산 범위를 벗어났습니다.")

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


# 체감온도 단계별 참고 분류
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
            "무더위 시간대(14~17시) 옥외작업 중지 권고"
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
            "냉방·통풍 등 폭염 예방조치 확인"
        )

    else:
        return (
            "관심 기준 미만",
            "#CBD5E1",
            "고열·복사열 위험 및 현장 기준 별도 확인"
        )


# 기온 및 습도 입력
col1, col2 = st.columns(2)

with col1:
    ta = st.number_input(
        "기온 (℃)",
        min_value=20.0,
        max_value=50.0,
        value=None,
        step=0.1,
        format="%.1f",
        placeholder="20~50"
    )

with col2:
    rh = st.number_input(
        "습도 (%)",
        min_value=5.0,
        max_value=99.0,
        value=None,
        step=0.1,
        format="%.1f",
        placeholder="5~99",
        help="온습도계에 표시되는 상대습도(%)를 입력하세요."
    )


# 체감온도 계산 버튼
if st.button(
    "체감온도 계산",
    type="primary",
    use_container_width=True
):

    if ta is None or rh is None:

        st.warning(
            "측정한 기온과 습도를 모두 입력하세요."
        )

    else:

        at = calculate(ta, rh)
        level, color, action = classify(at)

        # 결과 카드 및 설명 문구
        st.markdown(f"""
<div class="ts-result"
style="border:1px solid {color};
background:#1C2633;color:{color}">

<div style="font-size:.8rem">
추정 체감온도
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
반올림 전 산출값 기준 · 기상특보와 별개
</div>
""", unsafe_allow_html=True)

        # 단계별 예방조치
        st.markdown("**예방조치 안내**")
        st.write(action)

        # 법정 휴식 기준
        if at >= 33:

            st.markdown(
                "**법정 휴식 기준 · 폭염작업 해당 시**"
            )

            rest1, rest2 = st.columns(2)

            with rest1:
                st.metric(
                    "휴식 부여 주기",
                    "2시간 이내"
                )

            with rest2:
                st.metric(
                    "최소 휴식시간",
                    "20분 이상"
                )

            st.caption(
                "제560조 제3항의 예외 및 실제 적용 요건은 "
                "아래 법령 참조. 추가 휴식이 필요할 수 있습니다."
            )

        elif at >= 31:

            st.caption(
                "폭염작업에 해당하면 냉방·통풍 또는 "
                "적절한 휴식 등의 조치가 필요합니다."
            )

        st.warning(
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

앱의 온도 구간 참고 분류이며 공식 기상특보가 아닙니다.
""")


# 관련 법령 및 예방수칙
with st.expander("법령 및 온열질환 예방수칙"):

    st.markdown("""
**산업안전보건기준에 관한 규칙  
제559조 제4항 및 제560조**

- 폭염으로 인해 별표 13의2에 따라 측정한 체감온도가
  31℃ 이상인 장소에서 장시간 작업하는 경우가
  폭염작업에 해당합니다.

- 체감온도 33℃ 이상에서 폭염작업을 하는 경우
  매 2시간 이내에 20분 이상의 휴식을 부여해야 합니다.

- 작업 특성상 휴식 부여가 매우 곤란하고
  개인용 냉방·보냉장구 등 체온 상승을 줄이는 조치를
  한 경우에는 법령상 예외가 있습니다.

- 실제 작업 조건과 법정 측정 방법을 별도로 확인하세요.

**폭염안전 5대 기본수칙**

- 시원한 물
- 냉방장치
- 휴식
- 보냉장구
- 119 신고

온열질환이 의심되면 즉시 작업을 중지하고
응급조치 및 119 신고를 하세요.

[산업안전보건기준에 관한 규칙 원문](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=280187)

[고용노동부 온열질환 예방자료](https://www.moel.go.kr/local/daejeon/info/dataroom/view.do?bbs_seq=20260800043)
""")


# 사내 작업표준
with st.expander("사내 작업표준"):

    st.info(
        "미등록 · 사내 승인 및 기준 검증 후 연동 예정"
    )

    st.caption(
        "현행 사내 안전기준 및 작업표준을 "
        "별도로 확인하세요."
    )


# 하단 출처 및 개발 정보
st.divider()

st.caption(
    "[산출식 출처: 기상청 기상자료개방포털]"
    "(https://data.kma.go.kr/climate/windChill/selectWindChillChart.do)"
)

st.caption(
    "Stull(2011) 습구온도 추정식"
)

st.caption(
    "단계 기준 참고: 한국산업안전보건공단"
)

st.caption(
    "개발용 시제품 · 계산기 교차 검증 및 사내 적용 승인 전"
)

st.caption(
    "Developed by 심재훈 · THERMO SAFETY v1.2.1"
)
