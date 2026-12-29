# 버추얼 아이돌 챗봇 API 명세

같은 내용을 라우터별 카드로 보려면 `api-spec.html` 을 브라우저로 엽니다.

## 공통 규칙

- 서버 주소는 `http://127.0.0.1:8000` 이고, 요청 본문과 응답은 JSON 입니다
- 로그인이 필요한 요청은 `POST /login` 으로 받은 토큰을 헤더 `Authorization: Bearer 토큰` 에 넣어 보냅니다. 토큰은 1시간 뒤 만료됩니다
- 회원의 역할은 팬(`fan`)과 매니저(`manager`)입니다. 가입한 회원은 모두 팬이고, 매니저 계정은 서버가 켜질 때 만듭니다
- 오류 응답의 `detail` 에는 이유가 들어 있습니다
- 시각은 모두 한국 시각입니다
- `image_url` 과 `photo_url` 은 서버 주소 뒤에 붙여 브라우저에서 엽니다. 프로필 사진은 `/profiles/`, 팬에게 보낸 사진은 `/photos/` 로 시작하고, 없는 파일은 404 입니다

## 회원 `app/api/auth.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/signup` | 회원 가입 | 누구나 | 본문: `login_id`(영문 소문자와 숫자 3~20자), `password`(8~50자), `nickname`(1~20자, 공백만 있으면 안 됨) | `login_id`, `nickname`, `role` | 201 가입함<br>409 이미 있는 아이디<br>422 값이 비었거나 형식이 틀림 |
| POST | `/login` | 로그인하고 토큰 받기 | 누구나 | 본문: `login_id`, `password` | `token` | 200 성공<br>401 아이디 또는 비밀번호가 틀림<br>422 값이 비었음 |
| GET | `/me` | 내 닉네임과 역할 보기 | 로그인한 회원 | 헤더: 토큰 | `login_id`, `nickname`, `role`(`fan` 또는 `manager`) | 200 성공<br>401 토큰이 없거나 틀리거나 만료됨 |

## 아이돌 `app/api/idols.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/idols` | 아이돌 목록 보기 | 누구나 | 없음 | 목록. `idol_number`, `name`, `catchphrase`, `image_url` | 200 성공 |
| GET | `/idols/{idol_number}` | 아이돌 한 명의 프로필과 사진 주소 보기 | 누구나 | 경로: `idol_number` | `idol_number`, `name`, `age`, `personality`, `speaking_style`, `world`, `look`, `likes`, `catchphrase`, `image_url` | 200 성공<br>404 없는 아이돌<br>422 번호가 숫자가 아님 |

## 일정 `app/api/schedules.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/schedules` | 일정 목록 보기. 아이돌과 달로 골라 보기 | 누구나 | 쿼리(둘 다 선택): `idol_number`, `month`(`2027-01` 형식) | 시각이 빠른 차례의 목록. `schedule_number`, `idol_number`, `idol_name`, `title`, `kind`, `starts_at` | 200 성공. 맞는 일정이 없거나 없는 아이돌이면 빈 목록<br>422 `month` 의 형식이 틀림(예: `1월`, `2027-13`), `idol_number` 가 숫자가 아님 |

## 대화 `app/api/chats.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/idols/{idol_number}/chats` | 고른 아이돌에게 말을 보내고 답과 사진 주소 받기 | 로그인한 회원 | 헤더: 토큰, 경로: `idol_number`, 본문: `message`(1~500자, 공백만 있으면 안 됨) | `answer`, `photo_url`(사진이 없으면 `null`) | 200 성공. 하루 사진 세 장을 다 받았으면 답으로 알리고 `photo_url` 은 `null`<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 아이돌<br>422 말이 비었거나 공백만 있음, 500자를 넘음, 번호가 숫자가 아님<br>502 AI 모델이 답하지 못함 |
| GET | `/idols/{idol_number}/chats` | 고른 아이돌과 나눈 대화와 받은 사진 보기 | 로그인한 회원 | 헤더: 토큰, 경로: `idol_number` | 오래된 차례의 목록. `sender`(`user` 또는 `idol`), `message`, `photo_url`, `created_at` | 200 성공. 대화가 없으면 빈 목록<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 아이돌<br>422 번호가 숫자가 아님 |

## 메모 `app/api/memos.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/memos` | 아이돌이 나에 대해 남긴 메모 보기 | 로그인한 회원 | 헤더: 토큰 | 목록. `memo_number`, `idol_number`, `idol_name`, `content`, `created_at` | 200 성공. 메모가 없으면 빈 목록<br>401 토큰이 없거나 틀리거나 만료됨 |
| DELETE | `/memos/{memo_number}` | 메모 지우기 | 로그인한 회원 | 헤더: 토큰, 경로: `memo_number` | 본문 없음 | 204 지움<br>401 토큰이 없거나 틀리거나 만료됨<br>404 없는 메모, 다른 팬의 메모<br>422 번호가 숫자가 아님 |

## 매니저 `app/api/manager.py`

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/manager/schedules` | 일정 등록하기 | 매니저 | 헤더: 토큰, 본문: `idol_number`, `title`(1~50자, 공백만 있으면 안 됨), `kind`(라이브 방송, 팬미팅, 신곡 공개), `starts_at`(`2027-01-05T20:00` 형식의 한국 시각) | 등록한 일정. `schedule_number`, `idol_number`, `idol_name`, `title`, `kind`, `starts_at` | 201 등록함<br>401 토큰이 없거나 틀리거나 만료됨<br>403 매니저가 아님<br>404 없는 아이돌<br>409 그 아이돌의 같은 시각에 이미 일정이 있음<br>422 값이 비었거나, 종류나 시각의 형식이 틀림(예: `내일`) |
