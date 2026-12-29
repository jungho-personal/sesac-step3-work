"""매니저 페이지입니다. 일정을 등록하고 목록을 봅니다."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import streamlit as st

import api_client

KINDS = ["라이브 방송", "팬미팅", "신곡 공개"]

st.title("일정 관리")
names = {idol["idol_number"]: idol["name"] for idol in api_client.read_idols()}
form_column, list_column = st.columns([2, 3], gap="large")

# ---------- 일정 등록 ----------
with form_column:
    st.subheader("일정 등록")
    with st.form("schedule"):
        today = datetime.now(ZoneInfo("Asia/Seoul")).date()
        idol_number = st.selectbox("아이돌", list(names), index=len(names) - 1, format_func=names.get)
        title = st.text_input("제목", max_chars=50)
        kind = st.selectbox("종류", KINDS)
        day = st.date_input("날짜", value=today + timedelta(days=1), min_value=today)
        clock = st.time_input("시각(한국 시각)", value=time(20, 0))
        if st.form_submit_button("등록하기", type="primary"):
            response = api_client.add_schedule(idol_number, title, kind, f"{day:%Y-%m-%d}T{clock:%H:%M}")
            if response.status_code == 201:
                st.success(f"{names[idol_number]}의 일정을 등록했습니다.")
            elif response.status_code == 422:
                st.error("제목을 1~50자로 적어 주세요.")
            else:
                st.error(api_client.error_text(response))

# ---------- 일정 목록 ----------
with list_column:
    st.subheader("일정 목록")
    idol_filter, month_filter = st.columns(2)
    chosen_idol = idol_filter.selectbox(
        "아이돌로 고르기", [None, *names], format_func=lambda number: names.get(number, "전체")
    )
    months = sorted({schedule["starts_at"][:7] for schedule in api_client.read_schedules()})
    chosen_month = month_filter.selectbox("달로 고르기", [None, *months], format_func=lambda month: month or "전체")
    schedules = api_client.read_schedules(chosen_idol, chosen_month)
    st.dataframe(
        [
            {
                "시각": schedule["starts_at"].replace("T", " "),
                "아이돌": schedule["idol_name"],
                "종류": schedule["kind"],
                "제목": schedule["title"],
            }
            for schedule in schedules
        ],
        hide_index=True,
    )
    st.caption(f"{len(schedules)}개")
