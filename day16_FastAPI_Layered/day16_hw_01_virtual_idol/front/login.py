"""로그인과 회원 가입 페이지입니다."""

import streamlit as st

import api_client

picture, forms = st.columns(2, gap="large", vertical_alignment="center")
picture.image(api_client.image_url("/profiles/my_idol_3.png"), width=420)

with forms:
    st.title("ㅎㅇㅎㅇ 어서 오셈 ㅋㅋㅋㅋ")
    st.caption("로그인하면 뮤니와 친구들이랑 수다 떨 수 있음")
    if st.session_state.get("notice"):
        st.info(st.session_state.notice)
    login_tab, signup_tab = st.tabs(["로그인", "회원 가입"])
    with login_tab.form("login"):
        login_id = st.text_input("아이디")
        password = st.text_input("비밀번호", type="password")
        if st.form_submit_button("로그인", type="primary"):
            response = api_client.log_in(login_id, password)
            if response.status_code == 200:
                st.session_state.notice = None
                st.session_state.token = response.json()["token"]
                st.rerun()
            st.error(api_client.error_text(response))
    with signup_tab.form("signup"):
        new_id = st.text_input("아이디", help="영문 소문자와 숫자 3~20자")
        new_password = st.text_input("비밀번호", type="password", help="8~50자")
        nickname = st.text_input("닉네임", max_chars=20)
        if st.form_submit_button("가입하기", type="primary"):
            response = api_client.sign_up(new_id, new_password, nickname)
            if response.status_code == 201:
                st.success("가입했습니다. 로그인 탭에서 로그인해 주세요.")
            elif response.status_code == 422:
                st.error("아이디는 영문 소문자와 숫자 3~20자, 비밀번호는 8~50자, 닉네임은 1~20자로 적어 주세요.")
            else:
                st.error(api_client.error_text(response))
