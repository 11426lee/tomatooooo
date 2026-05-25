import streamlit as st
import pandas as pd
import numpy as np
import joblib  # pkl 파일을 불러오기 위한 라이브러리

# ==========================================
# 1. 페이지 설정 및 사용자 정의 CSS 주입 (디자인 핵심)
# ==========================================
st.set_page_config(page_title="스마트팜 착과율 예측", layout="centered", page_icon="🍅")

# 농장/식물원 느낌을 주는 CSS 주입
st.markdown("""
    <style>
    /* 전체 배경색 - 아주 연한 흙색/베이지색 */
    .stApp {
        background-color: #FAF3E0;
    }
    
    /* 기본 텍스트 색상 - 짙은 갈색(흙 느낌) */
    p, span, label {
        color: #5D4037 !important;
    }

    /* 사이드바 스타일링 */
    [data-testid="stSidebar"] {
        background-color: #E8F5E9; /* 연한 초록색 배경 */
        border-right: 2px solid #A3E4D7;
    }
    [data-testid="stSidebar"] h2 {
        color: #1E5128 !important; /* 짙은 초록색 헤더 */
        border-bottom: 2px solid #C8E6C9;
    }

    /* 메인 타이틀 스타일 */
    .main-title {
        color: #1E5128; /* 짙은 잎사귀 초록색 */
        font-family: 'Hahmlet', serif; /* (선택사항) 폰트 변경시 */
        font-weight: bold;
        text-align: center;
        border-bottom: 3px solid #4CAF50; /* 연두색 밑줄 */
        padding-bottom: 10px;
        margin-bottom: 20px;
    }

    /* 서브 헤더 스타일 */
    .sub-header {
        color: #388E3C; /* 부드러운 초록색 */
        margin-top: 25px;
        margin-bottom: 15px;
        font-weight: bold;
        display: flex;
        align-items: center;
    }
    .sub-header-icon {
        margin-right: 10px;
        font-size: 1.2em;
    }

    /* 데이터 요약/결과 컨테이너 카드 스타일 */
    .data-card {
        background-color: #FFFFFF; /* 흰색 배경 */
        border: 2px solid #C8E6C9; /* 연한 초록색 테두리 */
        border-radius: 15px; /* 부드러운 모서리 */
        padding: 20px;
        box-shadow: 3px 3px 10px rgba(0,0,0,0.05); /* 부드러운 그림자 */
        margin-bottom: 20px;
    }

    /* 예측하기 버튼 스타일 */
    .stButton>button {
        background-color: #2E7D32; /* 짙은 초록색 배경 */
        color: white;
        border-radius: 20px; /* 둥근 버튼 */
        border: none;
        width: 100%; /* 너비 가득 채움 */
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1B5E20; /* 호버시 더 짙은 초록 */
        color: white;
        transform: scale(1.02); /* 살짝 커지는 효과 */
    }
    
    /* 결과 메트릭 스타일 */
    [data-testid="stMetricValue"] {
        color: #1B5E20 !important;
        font-weight: bold;
    }

    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 로직 및 모델 불러오기 (기존 코드 유지)
# ==========================================
@st.cache_resource  # 앱이 실행될 때 모델을 한 번만 로드하도록 캐싱합니다.
def load_model():
    # tomato_model.pkl 파일이 파이썬 스크립트와 같은 폴더에 있어야 합니다.
    return joblib.load("tomato_model.pkl")

try:
    rf_model = load_model()
    model_loaded = True
except Exception as e:
    st.error("🚨 `tomato_model.pkl` 파일을 찾을 수 없거나 로드하는 데 실패했습니다.")
    st.info("💡 모델 파일이 현재 스크립트와 같은 디렉토리에 있는지, 파일 이름이 정확한지 확인해주세요.")
    model_loaded = False

# ==========================================
# 3. 화면 구성 - 제목 (디자인된 HTML 주입)
# ==========================================
st.markdown('<h1 class="main-title">🌿 토마토 착과율 분석 시스템</h1>', unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #5D4037;'>온실 내부의 온도, 습도, 지온 데이터를 입력하여 최적의 착과율을 예측해보세요.</p>", unsafe_allow_html=True)
st.write("---")

# ==========================================
# 4. 사이드바 입력 (로직 유지)
# ==========================================
st.sidebar.header("📊 실시간 환경 데이터")

temp = st.sidebar.slider("내부온도 (°C)", min_value=0.0, max_value=50.0, value=25.0, step=0.1)
humidity = st.sidebar.slider("내부습도 (%)", min_value=0.0, max_value=100.0, value=60.0, step=0.1)
soil_temp = st.sidebar.slider("지온 (°C)", min_value=0.0, max_value=50.0, value=20.0, step=0.1)

# 데이터프레임 변환 (기존 로직 유지)
input_data = pd.DataFrame([[temp, humidity, soil_temp]], columns=['내부온도', '내부습도', '지온'])

# ==========================================
# 5. 메인 화면 구성 - 입력 데이터 및 결과
# ==========================================

# 디자인 변경: 테두리가 있는 카드 안에 데이터 배치
st.markdown('<div class="data-card">', unsafe_allow_html=True)
st.markdown('<div class="sub-header"><span class="sub-header-icon">📥</span>현재 온실 입력 데이터</div>', unsafe_allow_html=True)

# 3열 레이아웃으로 메트릭 배치 (깔끔한 UI)
m_col1, m_col2, m_col3 = st.columns(3)
m_col1.metric("🌡️ 내부온도", f"{temp} °C")
m_col2.metric("💧 내부습도", f"{humidity} %")
m_col3.metric("🌱 지온", f"{soil_temp} °C")

# 데이터프레임 시각화는 필요시 볼 수 있도록 처리
with st.expander("📋 로우 데이터(DataFrame) 확인하기"):
    st.dataframe(input_data, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True) # 카드 닫기

st.write("") 

# 버튼 로직 및 결과 출력 (로직 유지, 버튼 CSS 적용)
if st.button("🚀 AI 착과율 예측하기"):
    if model_loaded:
        # 모델 예측
        predicted = rf_model.predict(input_data)
        
        # 디자인 변경: 결과 화면을 테두리가 있는 시각적 카드로 분리
        st.markdown('<div class="data-card" style="border: 3px solid #4CAF50; background-color: #F9FFF9;">', unsafe_allow_html=True)
        st.success("예측 분석이 완료되었습니다!")
        
        # 결과를 크고 선명한 메트릭 형태로 출력
        st.metric(label="🎯 AI 예상 착과율", value=f"{predicted[0]:.1f}%")
        
        # 디자인적 요소: 간단한 결과 피드백 추가
        if predicted[0] >= 80:
            st.markdown("<p style='color: #2E7D32; font-weight: bold;'>🟢 현재는 착과에 완벽한 조건입니다.</p>", unsafe_allow_html=True)
        elif predicted[0] >= 50:
            st.markdown("<p style='color: #FBC02D; font-weight: bold;'>🟡 보통 수준의 환경입니다.</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p style='color: #D32F2F; font-weight: bold;'>🔴 착과 저조 위험이 있습니다. 환경 제어 장치를 확인하세요.</p>", unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True) # 카드 닫기
    else:
        st.error("모델이 정상적으로 로드되지 않아 예측을 수행할 수 없습니다.")