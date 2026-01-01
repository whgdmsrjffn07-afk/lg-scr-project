import streamlit as st
import pandas as pd

# 1. 페이지 설정
st.set_page_config(page_title="대영씨엔이 통합 공정 관제실", layout="wide")

# 2. 전사 프로젝트 데이터 초기화 (6대 부서 체계)
if 'all_projects' not in st.session_state:
    st.session_state.all_projects = {
        "LG화학 여수 NCC2": {
            "영업": [
                {"항목": "O2 농도 확인 (HRSG 15% / Ref 4%)", "상태": False}, # [cite: 6, 42]
                {"항목": "에틸렌 분해로 4년 이상 실적증명서 제출", "상태": False}, # [cite: 807]
                {"항목": "계약 범위 내 리프팅 프레임 포함 여부 확인", "상태": False} # [cite: 32, 871]
            ],
            "연구소": [
                {"항목": "4년(35,040시간) 수명 보증 설계", "상태": False}, # 
                {"항목": "Reformer 크롬(Cr) 내독성 레시피 적용", "상태": False}, # [cite: 749, 825]
                {"항목": "SO2 → SO3 전환율 최소화 설계", "상태": False} # [cite: 694, 821]
            ],
            "설계": [
                {"항목": "Reformer 가용 공간 내 물량 산출", "상태": False}, # [cite: 732, 733]
                {"항목": "HRSG Access Door(YEO30024) 간섭 체크", "상태": False}, # [cite: 91, 127]
                {"항목": "Internal Monorail(YEO55559) 하중 검토", "상태": False} # [cite: 520, 564]
            ],
            "구매": [
                {"항목": "510℃ 고온 내열 구조용 강재 수급", "상태": False}, # [cite: 979]
                {"항목": "수출용 방수 포장(Seaworthy Packing) 예약", "상태": False}, # 
                {"항목": "Reformer 전용 리프팅 프레임 2기 발주", "상태": False} # [cite: 871]
            ],
            "해외영업": [
                {"항목": "SCR 촉매 샘플 입고 일정 확인", "상태": False},
                {"항목": "해외 물류 배차 및 컨테이너 선적 관리", "상태": False},
                {"항목": "현지 통관 서류 및 GHS MSDS 준비", "상태": False} # [cite: 34, 68]
            ],
            "품질팀": [
                {"항목": "중간/최종 검수 일정 수립", "상태": False}, # [cite: 29, 64]
                {"항목": "설비당 테스트 쿠폰(2개) 및 예비품 확보", "상태": False}, # [cite: 26, 61, 952]
                {"항목": "촉매 성능 곡선(De-NOx, Slip) 작성", "상태": False} # [cite: 21, 56]
            ]
        },
        "GS칼텍스 프로젝트": {dept: [] for dept in ["영업", "연구소", "설계", "구매", "해외영업", "품질팀"]},
        "S-Oil 프로젝트": {dept: [] for dept in ["영업", "연구소", "설계", "구매", "해외영업", "품질팀"]}
    }

# 3. 진행률 계산 함수
def get_progress(project_name):
    project = st.session_state.all_projects[project_name]
    total = sum(len(tasks) for tasks in project.values())
    done = sum(sum(1 for t in tasks if t.get("상태", False)) for tasks in project.values())
    return int((done / total) * 100) if total > 0 else 0

# --- 사이드바: 프로젝트 선택 ---
st.sidebar.title("🏢 대영씨엔이 프로젝트")
selected_p = st.sidebar.selectbox("관리할 프로젝트를 선택하세요", list(st.session_state.all_projects.keys()))
st.sidebar.divider()
st.sidebar.info("💡 각 부서는 해당 탭에서 데이터를 수정한 후 반드시 '저장' 버튼을 눌러주십시오.")

# --- 메인 화면 ---
st.title("🛡️ 전사 프로젝트 통합 공정 관제실")

# [전체 요약 화면]
st.subheader("📊 전사 프로젝트 진행 요약")
summary_cols = st.columns(len(st.session_state.all_projects))

for i, p_name in enumerate(st.session_state.all_projects.keys()):
    prog = get_progress(p_name)
    summary_cols[i].metric(p_name, f"{prog}%")
    summary_cols[i].progress(prog)

st.divider()

# [선택된 프로젝트 상세 관리]
st.header(f"🚀 {selected_p} 부서별 상세 공정")
curr_p = st.session_state.all_projects[selected_p]

# 6대 부서 탭 구성
tabs = st.tabs(["💰 영업", "🔬 연구소", "📐 설계", "🛒 구매", "🌍 해외영업", "💎 품질팀"])

def render_dept(dept_name, tab_index):
    with tabs[tab_index]:
        st.subheader(f"📍 {dept_name} 파트 체크리스트")
        if curr_p[dept_name]:
            df = pd.DataFrame(curr_p[dept_name])
            edited_df = st.data_editor(df, use_container_width=True, key=f"edit_{selected_p}_{dept_name}")
            
            if st.button(f"{selected_p} {dept_name} 저장"):
                st.session_state.all_projects[selected_p][dept_name] = edited_df.to_dict('records')
                st.success(f"{dept_name} 데이터 저장 완료!")
                st.rerun()
        else:
            st.write("등록된 항목이 없습니다. 항목을 추가해 주세요.")

# 각 탭에 부서별 화면 렌더링
render_dept("영업", 0)
render_dept("연구소", 1)
render_dept("설계", 2)
render_dept("구매", 3)
render_dept("해외영업", 4)
render_dept("품질팀", 5)

st.divider()
st.caption("※ 본 대시보드는 LG화학 NCC2 프로젝트의 기술 사양서 및 도면 데이터를 바탕으로 자동 생성되었습니다.")
