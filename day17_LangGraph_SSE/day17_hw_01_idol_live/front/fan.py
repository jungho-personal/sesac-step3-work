"""팬 페이지입니다. 아이돌을 골라 대화하고, 일정과 메모를 봅니다."""

from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

import api_client

MY_IDOL = 4  # 처음에 골라 두는 내 아이돌, 뮤니
WEEKDAYS = "월화수목금토일"


def format_time(value: str) -> str:
    """2027-01-08T22:00 을 1월 8일(금) 22:00 으로 바꿉니다."""
    time = datetime.fromisoformat(value)
    return f"{time.month}월 {time.day}일({WEEKDAYS[time.weekday()]}) {time:%H:%M}"


def pose(idol: dict, number: int) -> str:
    """뮤니면 표정이 다른 사진을, 다른 아이돌이면 프로필 사진의 주소를 돌려줍니다."""
    return api_client.image_url(f"/profiles/my_idol_{number}.png" if idol["idol_number"] == MY_IDOL else idol["image_url"])


# ---------- 아이돌 고르기 ----------
idols = {idol["idol_number"]: idol for idol in api_client.read_idols()}
with st.sidebar:
    idol_number = st.selectbox(
        "대화할 아이돌", list(idols), index=list(idols).index(MY_IDOL), format_func=lambda number: idols[number]["name"]
    )
    idol = idols[idol_number]
    avatar = api_client.image_url(idol["image_url"])
    st.image(avatar)
    st.caption(idol["catchphrase"])

st.title(f"{idol['name']}랑 수다 떨기" if idol_number == MY_IDOL else f"{idol['name']}와 대화하기")
chat_column, side_column = st.columns([3, 2], gap="large")

# ---------- 일정과 메모 ----------
# 답을 기다리는 동안에도 보이도록 대화보다 먼저 그립니다
with side_column:
    st.subheader("다가오는 일정")
    now = datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%dT%H:%M")
    upcoming = [schedule for schedule in api_client.read_schedules(idol_number) if schedule["starts_at"] >= now]
    picture, schedule_list = st.columns([1, 3], vertical_alignment="center")
    picture.image(pose(idol, 4))
    with schedule_list:
        for schedule in upcoming:
            st.markdown(f"**{format_time(schedule['starts_at'])}** · {schedule['kind']}")
            st.text(schedule["title"])
        if not upcoming:
            st.write("아직 정해진 일정이 없습니다.")

    st.subheader(f"{idol['name']}의 메모")
    memos = [memo for memo in api_client.read_memos() if memo["idol_number"] == idol_number]
    for memo in memos:
        content, button = st.columns([5, 2], vertical_alignment="center")
        content.text(memo["content"])
        if button.button("지우기", key=f"memo_{memo['memo_number']}"):
            api_client.delete_memo(memo["memo_number"])  # 이미 지운 메모(404)여도 목록을 다시 읽으면 맞습니다
            st.rerun()
    if not memos:
        picture, text = st.columns([1, 3], vertical_alignment="center")
        picture.image(pose(idol, 5))
        text.write("아직 나에 대해 기억하는 것이 없습니다. 근황이나 좋아하는 것을 말해 보세요.")

# ---------- 대화 ----------
# 답을 받지 못한 말. 아이돌마다 하나씩 남겨 두었다가 다시 보냅니다
failed = st.session_state.setdefault("failed", {})
with chat_column:
    history = st.container(height=560)
    message = st.chat_input(f"{idol['name']}에게 말 보내기", max_chars=500)

with history:
    chats = api_client.read_chats(idol_number)  # 늘 API 에서 읽어, 다시 로그인해도 대화와 사진이 그대로입니다
    if not chats and not message:
        st.write("아직 나눈 대화가 없습니다. 먼저 말을 걸어 보세요.")
    for chat in chats:
        is_fan = chat["sender"] == "user"
        with st.chat_message("user" if is_fan else "assistant", avatar=None if is_fan else avatar):
            st.text(chat["message"])
            if chat["photo_url"]:
                st.image(api_client.image_url(chat["photo_url"]), width=360)
    if idol_number in failed and not message:
        with st.chat_message("user"):
            st.text(failed[idol_number]["message"])
        st.warning(failed[idol_number]["reason"])
        if st.button("다시 보내기"):
            message = failed[idol_number]["message"]
    if message:
        failed.pop(idol_number, None)
        with st.chat_message("user"):
            st.text(message)
        with st.chat_message("assistant", avatar=avatar):
            answer_box = st.empty()  # 기다리는 사진을 보여 주다가, 글이 나오면 같은 자리를 글로 바꿉니다
            answer_box.image(pose(idol, 2), width=160)
            status_box = st.status(f"{idol['name']}가 답하는 중", expanded=True)  # 지금 하는 일을 쌓습니다
            st.caption("기다리는 동안 다른 버튼을 누르거나 새로 고치면 답이 사라집니다. 사진은 1분쯤 걸립니다.")
        answer, name, reason = "", "", "답을 끝까지 받지 못했습니다. 다시 보내 주세요."
        with status_box, st.spinner("지난 시간", show_time=True):
            for name, data in api_client.stream_message(idol_number, message):
                if name == "status":
                    status_box.write(data["text"])
                elif name == "token":
                    answer += data["text"]
                    answer_box.text(answer)
                elif name == "error":
                    reason = data["text"]
        if name != "done":  # 답을 만들다 오류가 나면 done 없이 끝납니다
            failed[idol_number] = {"message": message, "reason": reason}
        st.rerun()  # 저장된 대화와 사진, 새 메모를 다시 읽어 그립니다
