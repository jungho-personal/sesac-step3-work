"""화면의 시작 파일입니다. 로그인한 회원의 역할에 맞는 페이지만 메뉴에 넣습니다.

실행: 다른 터미널에서 API 서버를 켠 뒤, 과제 폴더에서 uv run streamlit run front/app.py
"""

import streamlit as st

import api_client

st.set_page_config(page_title="버추얼 아이돌 챗봇", page_icon="💜", layout="wide")

if st.session_state.get("token") is None:
    pages = [st.Page("login.py", title="로그인", icon="🔑")]
else:
    me = api_client.read_me()
    pages = [st.Page("fan.py", title="팬 페이지", icon="💬")]
    if me["role"] == "manager":  # 메뉴에서 숨길 뿐입니다. 권한은 API 가 요청마다 다시 확인합니다
        pages.append(st.Page("manager.py", title="매니저 페이지", icon="📅"))
    with st.sidebar:
        st.write(f"**{me['nickname']}** 님")
        st.button("로그아웃", on_click=api_client.log_out)

st.navigation(pages).run()
