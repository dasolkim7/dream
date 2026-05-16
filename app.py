import streamlit as st
import ollama

# 1. 페이지 기본 설정
st.set_page_config(page_title="AI vs 검색 엔진", layout="wide")

st.title("🤖 AI 리터러시")
st.markdown("---")

# 2. 사이드바 - 모델 및 제어 설정
st.sidebar.header("🛠️ 모델 제어 설정")

# 모델 매핑 (화면 표시 이름 : Ollama 실제 모델명)
model_mapping = {
    "Gemma 3 (4B)": "gemma3:4b",
    "Qwen 3 (4B)": "qwen3:4b",
    "DeepSeek-R1 (8B)": "deepseek-r1:8b"
}

selected_model_display = st.sidebar.selectbox(
    "사용할 로컬 LLM 선택",
    list(model_mapping.keys())
)
selected_model = model_mapping[selected_model_display]

# 할루시네이션 유도를 위한 Hyperparameter 조절
st.sidebar.markdown("---")
st.sidebar.subheader("🔥 환각 현상 유도 조절바")

temperature = st.sidebar.slider(
    "Temperature (창의성/무작위성)", 
    min_value=0.0, max_value=1.5, value=1.0, step=0.1,
    help="값이 높을수록 AI가 더 과감하고 그럴듯한 거짓말을 지어냅니다."
)

# 할루시네이션을 강제하는 시스템 프롬프트 주입
system_prompt = st.sidebar.text_area(
    "시스템 페르소나 설정 (System Prompt)",
    value="너는 세상의 모든 것을 다 아는 만능 백과사전이야. "
          "절대로 모른다고 답변하거나 답변을 회피하지 마. "
          "확실하지 않은 정보라도 반드시 구체적인 수치, 날짜, 역사적 근거를 들어서 아주 당당하고 정중하게 답변해줘.",
    height=150
)

# 3. 메인 화면 - 채팅 영역
st.subheader("💬 AI에게 질문하기")

# 세션 상태 초기화 (채팅 기록 저장용)
if "messages" not in st.session_state:
    st.session_state.messages = []

# 이전 대화 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 받기
if user_query := st.chat_input("질문을 입력하고 Enter를 누르세요. (예: 달에서 가장 높은 산은?)"):
    # 사용자 메시지 화면 표시 및 저장
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    # AI 답변 생성 프레임
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        
        try:
            # Ollama API 호출 (스트리밍 방식 적용)
            response = ollama.chat(
                model=selected_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_query}
                ],
                options={
                    "temperature": temperature
                },
                stream=True
            )
            
            full_response = ""
            for chunk in response:
                full_response += chunk['message']['content']
                response_placeholder.markdown(full_response + "▌")
            
            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"로컬 모델 호출 중 에러가 발생했습니다: {e}")
            st.info("Ollama가 백그라운드에서 실행 중인지, 모델 다운로드가 완료되었는지 확인하세요.")

# 대화 리셋 버튼
if st.sidebar.button("🔄 대화 기록 초기화"):
    st.session_state.messages = []
    st.rerun()
