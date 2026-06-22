# 오키나와 가족여행 협업 사이트 기획서

## 1. 프로젝트 개요

### 프로젝트명
2026 오키나와 가족여행 협업 사이트

### 여행 기간
2026년 9월 11일 ~ 2026년 9월 14일  
3박 4일 가족여행

### 사용 목적
4가족이 오키나와 여행을 준비하면서 장소 후보를 함께 보고, 좋아요와 댓글로 의견을 모은 뒤, 관리자가 최종 일정을 확정하는 가족 전용 여행 협업 사이트를 만든다.

여행 전에는 장소 후보, 숙소, 렌터카, 준비물, 비용 정보를 공유하고, 여행 중에는 각 가족이 여행일지를 작성하고 사진과 후기를 공유할 수 있도록 한다.

### 핵심 방향
- 모두 아이가 있는 가족여행이므로 아이 중심 일정으로 구성한다.
- 최종 일정, 숙소, 렌터카, 비용 기준 등 중요한 정보는 관리자만 수정한다.
- 장소 후보, 댓글, 좋아요, 여행일지는 가족 구성원 모두 사용할 수 있다.
- 사이트는 개인 미니PC 서버에서 운영한다.
- 외부 접속은 Cloudflare Tunnel 또는 포트포워딩 방식으로 제공한다.
- 비로그인 사용자는 접근하지 못하게 한다.

---

## 2. 사용자 권한 구조

### 관리자
관리자는 사이트 전체를 관리한다.

관리자가 할 수 있는 기능:
- 최종 일정 등록, 수정, 삭제
- 장소 후보 등록, 수정, 삭제
- 숙소 후보 등록, 수정, 삭제
- 렌터카 정보 등록, 수정, 삭제
- 공지사항 작성, 수정, 삭제
- 비용 정산 기준 작성, 수정
- 비상정보 작성, 수정
- 모든 댓글 삭제 가능
- 모든 여행일지 관리 가능
- 가족 계정 관리

### 가족 사용자
가족 사용자는 여행 준비와 기록에 참여한다.

가족 사용자가 할 수 있는 기능:
- 장소 후보 보기
- 장소 후보 좋아요
- 장소 후보 댓글 작성
- 본인 댓글 수정, 삭제
- 여행일지 작성
- 본인이 작성한 여행일지 수정, 삭제
- 사진 업로드
- 본인 가족 준비물 체크
- 숙소 후보 좋아요 및 댓글
- 렌터카 후보 댓글

### 비로그인 사용자
비로그인 사용자는 사이트에 접근할 수 없다.

---

## 3. 사이트 메뉴 구조

```text
홈
├─ 여행 개요
├─ 최종 일정
├─ 장소 후보 / 투표
├─ 숙소 후보
├─ 렌터카 정보
├─ 아이와 갈만한 곳
├─ 맛집 / 카페 / 마트
├─ 여행일지
├─ 준비물 체크
├─ 비용 정리
├─ 태풍 / 비 오는 날 대체 일정
├─ 비상정보
└─ 공지사항
```

---

## 4. 주요 기능 상세

## 4.1 홈 화면

홈 화면에는 여행 전체 요약과 현재 결정해야 할 항목을 보여준다.

표시할 정보:
- 여행명
- 여행 기간
- D-Day
- 여행 인원
- 현재 결정 단계
- 최근 공지
- 투표가 필요한 장소
- 최근 댓글
- 최근 여행일지

예시 문구:

```text
2026 오키나와 가족여행

여행 기간: 2026년 9월 11일 ~ 9월 14일
여행 인원: 4가족 + 아이들
여행 스타일: 아이 중심, 렌터카 이동, 무리 없는 일정
현재 단계: 장소 후보 투표 및 일정 조율 중
```

---

## 4.2 최종 일정 페이지

최종 일정은 관리자만 수정할 수 있다.  
가족 사용자는 보기만 가능하다.

일정 기본안:

### 1일차 - 2026년 9월 11일
- 나하공항 도착
- 렌터카 수령
- 숙소 이동
- 차탄 아메리칸빌리지 산책
- 저녁식사
- 숙소 휴식

### 2일차 - 2026년 9월 12일
- 츄라우미 수족관
- 점심
- 비세후쿠기길
- 코우리대교 드라이브
- 숙소 복귀

### 3일차 - 2026년 9월 13일
- 오전 리조트 수영장
- 점심
- 만좌모 또는 카페
- 저녁
- 여행일지 작성

### 4일차 - 2026년 9월 14일
- 체크아웃
- 국제거리 또는 쇼핑몰
- 렌터카 반납
- 나하공항 출발

일정 페이지 항목:
- 날짜
- 일차
- 시간대
- 일정 제목
- 연결 장소
- 이동 메모
- 아이 관련 주의사항
- 관리자 메모
- 비 오는 날 대체 일정 여부

---

## 4.3 장소 후보 / 투표 페이지

가족들이 장소 후보를 보고 좋아요와 댓글로 의견을 남길 수 있는 핵심 페이지다.

장소 후보 카드 표시 항목:
- 장소명
- 지역
- 카테고리
- 아이 적합도
- 유모차 가능 여부
- 비 오는 날 가능 여부
- 예상 체류시간
- 이동 부담
- 추천 연령
- 장소 설명
- 구글맵 링크
- 대표 이미지
- 좋아요 수
- 댓글 수
- 최종 일정 반영 여부

장소 카테고리:
- 관광
- 실내
- 해변
- 식당
- 카페
- 쇼핑
- 마트
- 병원 / 약국
- 비 오는 날 대체 장소

정렬 기능:
- 좋아요 많은 순
- 지역별
- 카테고리별
- 아이 적합도 높은 순
- 비 오는 날 가능한 곳
- 이동 부담 낮은 순

좋아요 규칙:
- 로그인한 사용자만 좋아요 가능
- 한 사용자는 한 장소에 좋아요를 한 번만 누를 수 있음
- 다시 누르면 좋아요 취소
- 좋아요 수는 장소 후보 목록과 상세 페이지에 표시

댓글 규칙:
- 로그인한 사용자만 댓글 작성 가능
- 가족 사용자는 본인 댓글만 수정, 삭제 가능
- 관리자는 모든 댓글 삭제 가능

---

## 4.4 숙소 후보 페이지

숙소 후보를 등록하고 가족들이 좋아요와 댓글을 남길 수 있다.

숙소 후보 카드 항목:
- 숙소명
- 지역
- 숙소 유형
- 객실 수
- 수영장 여부
- 조식 여부
- 주차 가능 여부
- 세탁기 여부
- 편의점 접근성
- 병원 / 약국 접근성
- 해변 접근성
- 아이 침대 / 침대가드 가능 여부
- 1박 가격
- 총 예상 가격
- 예약 링크
- 관리자 메모
- 좋아요
- 댓글

추천 숙소 지역:
- 차탄
- 온나손
- 나고 / 모토부
- 나하

기본 추천 방향:
- 아이가 모두 있으므로 숙소 이동은 최소화한다.
- 가능하면 온나손 또는 차탄에 3박 고정하는 방식을 우선 검토한다.
- 이동 피로를 줄이고 싶으면 차탄 또는 온나손 중심 숙소가 좋다.
- 북부 관광을 편하게 하려면 나고 / 모토부 숙박도 후보로 둔다.

---

## 4.5 렌터카 정보 페이지

렌터카 정보는 관리자만 수정한다.  
가족들은 댓글로 의견을 남길 수 있다.

렌터카 결정 항목:
- 차량 대수
- 차량 종류
- 운전자
- 탑승 가족
- 카시트 수량
- 주니어시트 수량
- 수령 장소
- 반납 장소
- 보험 포함 여부
- 면책보상 포함 여부
- ETC 포함 여부
- 주유 조건
- 총 비용
- 예약 링크
- 관리자 메모

렌터카 후보:
1. 가족별 1대, 총 4대
2. 7~8인승 차량 2대
3. 5인승 2대 + 7~8인승 1대

추천 방향:
- 가장 편한 방식은 가족별 1대이다.
- 비용을 줄이려면 7~8인승 차량 2대를 비교한다.
- 단, 카시트와 캐리어를 고려하면 큰 차도 실제 공간이 부족할 수 있다.
- 아이 컨디션에 따라 가족별 이동이 필요할 수 있으므로 차량 대수는 넉넉하게 잡는 것이 좋다.

---

## 4.6 여행일지 페이지

모든 가족 사용자가 여행일지를 작성할 수 있다.

여행일지 기능:
- 글 작성
- 글 수정
- 글 삭제
- 사진 업로드
- 날짜별 보기
- 가족별 보기
- 장소별 보기
- 댓글 작성

권한:
- 작성자는 본인 글 수정, 삭제 가능
- 관리자는 전체 글 관리 가능
- 로그인 사용자만 여행일지 보기 가능

여행일지 작성 항목:
- 제목
- 여행 날짜
- 작성자
- 가족
- 관련 장소
- 내용
- 사진
- 공개 범위: 가족 전체
- 작성일
- 수정일

사진 업로드 제한:
- 사진 1장 최대 5MB
- 일지 1개당 사진 최대 5장
- 가능하면 업로드 시 자동 리사이즈
- 원본 사진은 각자 휴대폰 또는 클라우드에 보관

---

## 4.7 준비물 체크 페이지

가족별 준비물 체크리스트를 제공한다.

권한:
- 관리자는 전체 가족 체크리스트 수정 가능
- 가족 사용자는 본인 가족 체크리스트만 체크 가능

기본 준비물:
- 여권
- 국제운전면허증
- 한국 운전면허증
- 신용카드
- 엔화
- eSIM 또는 로밍
- 유모차
- 카시트 예약 확인
- 아이 수영복
- 아쿠아슈즈
- 모자
- 선크림
- 물티슈
- 기저귀
- 해열제
- 체온계
- 아이 간식
- 보조배터리
- 충전기
- 여행자보험

---

## 4.8 비용 정리 페이지

비용 정리는 1차 버전에서는 관리자만 수정한다.

비용 항목:
- 항공권
- 숙소
- 렌터카
- 주차비
- 고속도로비
- 입장권
- 식비
- 마트비
- 기타 비용

정산 기준 예시:
- 항공권은 가족별 개별 결제
- 숙소는 객실 기준 또는 가족 수 기준으로 정산
- 렌터카는 차량별 탑승 가족끼리 정산
- 식비는 같이 먹은 가족만 정산
- 입장권은 각 가족 개별 부담
- 주차비와 톨비는 차량별 정산

---

## 4.9 태풍 / 비 오는 날 대체 일정 페이지

9월 오키나와는 태풍과 비 가능성이 있으므로 대체 일정 페이지가 필요하다.

내용:
- 해변 일정 취소 기준
- 드라이브 일정 취소 기준
- 실내 대체 장소
- 항공편 확인 링크
- 렌터카 반납 시간 재확인 안내
- 숙소 연장 가능 여부 확인 안내

비 오는 날 후보:
- 츄라우미 수족관
- 쇼핑몰
- 오키나와 월드
- 실내 키즈 시설
- 호텔 수영장
- 카페
- 마트

---

## 4.10 비상정보 페이지

비상정보는 관리자만 수정한다.

표시할 정보:
- 일본 경찰: 110
- 일본 구급 / 소방: 119
- 숙소 주소
- 가까운 병원
- 가까운 약국
- 렌터카 사고 접수 번호
- 여행자보험 연락처
- 항공사 연락처
- 가족별 긴급 연락처

주의:
- 여권번호, 주민등록번호, 카드번호, 예약번호 전체 등 민감한 개인정보는 저장하지 않는다.
- 예약번호를 넣어야 한다면 일부만 표시한다.
- 예: ABCD****, 010-****-1234

---

## 5. 데이터베이스 설계 초안

Django 기본 User 모델을 사용한다.

---

## 5.1 Family

가족 단위 정보.

필드:
- id
- name
- adult_count
- child_count
- child_note
- memo
- created_at
- updated_at

---

## 5.2 UserProfile

사용자 추가 정보.

필드:
- id
- user
- family
- role

role 값:
- admin
- family

---

## 5.3 Place

장소 후보.

필드:
- id
- name
- category
- area
- description
- child_friendly_level
- stroller_available
- rainy_day_available
- expected_time
- travel_burden
- recommended_age
- map_url
- image
- is_selected
- admin_memo
- created_by
- created_at
- updated_at

---

## 5.4 PlaceLike

장소 좋아요.

필드:
- id
- user
- place
- created_at

제약 조건:
- user + place unique

---

## 5.5 PlaceComment

장소 댓글.

필드:
- id
- place
- user
- content
- created_at
- updated_at

---

## 5.6 Schedule

최종 일정.

필드:
- id
- date
- day_number
- time_label
- title
- place
- memo
- child_note
- rainy_day_backup
- order
- created_at
- updated_at

---

## 5.7 Accommodation

숙소 후보.

필드:
- id
- name
- area
- accommodation_type
- room_count
- has_pool
- has_breakfast
- has_parking
- has_laundry
- convenience_store_nearby
- hospital_nearby
- beach_access
- child_bed_available
- price_per_night
- total_price
- booking_url
- admin_memo
- created_at
- updated_at

---

## 5.8 AccommodationLike

숙소 좋아요.

필드:
- id
- user
- accommodation
- created_at

제약 조건:
- user + accommodation unique

---

## 5.9 AccommodationComment

숙소 댓글.

필드:
- id
- accommodation
- user
- content
- created_at
- updated_at

---

## 5.10 RentalCarOption

렌터카 후보.

필드:
- id
- company_name
- car_type
- car_count
- passenger_capacity
- child_seat_count
- junior_seat_count
- pickup_location
- return_location
- insurance_included
- etc_included
- fuel_policy
- total_price
- booking_url
- admin_memo
- created_at
- updated_at

---

## 5.11 RentalCarComment

렌터카 댓글.

필드:
- id
- rental_car_option
- user
- content
- created_at
- updated_at

---

## 5.12 TravelDiary

여행일지.

필드:
- id
- title
- date
- author
- family
- place
- content
- created_at
- updated_at

---

## 5.13 DiaryPhoto

여행일지 사진.

필드:
- id
- diary
- image
- uploaded_at

---

## 5.14 ChecklistItem

준비물 체크.

필드:
- id
- family
- item
- is_checked
- memo
- created_at
- updated_at

---

## 5.15 Notice

공지사항.

필드:
- id
- title
- content
- author
- created_at
- updated_at

---

## 5.16 Expense

비용 정리.

필드:
- id
- category
- title
- amount
- payer
- split_rule
- memo
- created_at
- updated_at

---

## 6. 페이지별 권한 정리

| 페이지 | 관리자 | 가족 사용자 |
| --- | --- | --- |
| 홈 | 수정 가능 | 보기 |
| 최종 일정 | 등록/수정/삭제 | 보기 |
| 장소 후보 | 등록/수정/삭제 | 보기/좋아요/댓글 |
| 숙소 후보 | 등록/수정/삭제 | 보기/좋아요/댓글 |
| 렌터카 정보 | 등록/수정/삭제 | 보기/댓글 |
| 여행일지 | 전체 관리 | 작성/본인 글 수정/삭제 |
| 준비물 체크 | 전체 관리 | 본인 가족 체크 |
| 비용 정리 | 등록/수정/삭제 | 보기 |
| 비상정보 | 수정 가능 | 보기 |
| 공지사항 | 작성/수정/삭제 | 보기 |

---

## 7. 기술 스택

### 추천 기술
- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Bootstrap 또는 Tailwind CSS
- Pillow
- Gunicorn
- Nginx
- Cloudflare Tunnel

### 선택 이유
- Django는 로그인, 관리자 페이지, 권한 관리에 강하다.
- SQLite는 4가족 정도가 쓰는 작은 사이트에 충분하다.
- Django Admin을 사용하면 관리자가 데이터를 쉽게 수정할 수 있다.
- 미니PC 서버에서 운영하기 쉽다.
- Cloudflare Tunnel을 사용하면 포트포워딩 없이 외부 접속이 가능하다.

---

## 8. 개발 우선순위

### 1차 버전 - 필수 기능
- Django 프로젝트 생성
- 로그인 / 로그아웃
- 사용자 권한 구분
- 홈 화면
- 장소 후보 목록
- 장소 상세 페이지
- 장소 좋아요
- 장소 댓글
- 최종 일정 보기
- 여행일지 목록
- 여행일지 작성
- 본인 여행일지 수정 / 삭제
- 관리자 페이지 설정

### 2차 버전 - 추가 기능
- 사진 업로드
- 숙소 후보 좋아요 / 댓글
- 렌터카 후보 댓글
- 가족별 준비물 체크
- 비용 정리
- 모바일 화면 최적화

### 3차 버전 - 확장 기능
- 지도 링크 연동
- 좋아요 순위 통계
- 댓글 알림
- 사진 자동 리사이즈
- DB 자동 백업
- 여행 후 앨범 페이지

---

## 9. Django 앱 구조 예시

```text
okinawa-trip/
├─ config/
│  ├─ settings.py
│  ├─ urls.py
│  ├─ asgi.py
│  └─ wsgi.py
├─ trips/
│  ├─ models.py
│  ├─ views.py
│  ├─ urls.py
│  ├─ forms.py
│  ├─ admin.py
│  └─ templates/
│     └─ trips/
│        ├─ base.html
│        ├─ home.html
│        ├─ schedule_list.html
│        ├─ place_list.html
│        ├─ place_detail.html
│        ├─ diary_list.html
│        ├─ diary_form.html
│        ├─ accommodation_list.html
│        ├─ rentalcar_list.html
│        ├─ checklist.html
│        ├─ expense_list.html
│        └─ emergency.html
├─ media/
├─ static/
│  ├─ css/
│  ├─ js/
│  └─ images/
├─ manage.py
├─ requirements.txt
└─ README.md
```

---

## 10. 개발 시작 명령어 예시

```bash
mkdir okinawa-trip
cd okinawa-trip

python3 -m venv venv
source venv/bin/activate

pip install django pillow gunicorn

django-admin startproject config .
python manage.py startapp trips

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## 11. 미니PC 배포 구조

```text
미니PC Ubuntu
├─ Django 앱
├─ SQLite DB
├─ media 폴더
├─ static 폴더
├─ Gunicorn
├─ Nginx
└─ Cloudflare Tunnel
```

### 운영 방식
- Django 앱은 Gunicorn으로 실행한다.
- Nginx는 외부 요청을 받아 Gunicorn으로 전달한다.
- media 폴더에는 여행일지 사진을 저장한다.
- static 폴더에는 CSS, JS, 기본 이미지 파일을 저장한다.
- Cloudflare Tunnel을 사용해 외부에서 접속하게 한다.

---

## 12. 보안 원칙

- 로그인한 사용자만 사이트 접근 가능
- 관리자와 가족 사용자의 권한 분리
- 비밀번호는 가족별로 다르게 설정
- 여권번호, 주민등록번호, 카드번호 저장 금지
- 예약번호는 전체 저장하지 말고 일부 마스킹
- 사진 업로드 용량 제한
- 관리자 페이지 URL은 외부에 공유하지 않기
- DEBUG=False로 배포
- ALLOWED_HOSTS 설정
- CSRF 보호 유지

---

## 13. 백업 정책

백업 대상:
- SQLite DB 파일
- media 폴더
- 소스코드

추천 백업:
- 매일 새벽 3시 자동 백업
- 여행 전 수동 백업
- 여행 후 최종 백업
- 외장하드 또는 Google Drive에 별도 보관

백업 파일명 예시:

```text
backup_okinawa_2026_09_11.sqlite3
backup_media_2026_09_11.zip
```

---

## 14. Claude Code 작업 지시사항

Claude Code는 아래 순서로 개발한다.

### Step 1. Django 프로젝트 기본 구성
- Django 프로젝트와 trips 앱을 구성한다.
- settings.py에 templates, static, media 설정을 추가한다.
- 로그인/로그아웃 기능을 연결한다.
- 기본 base.html을 만든다.

### Step 2. 모델 생성
- Family
- UserProfile
- Place
- PlaceLike
- PlaceComment
- Schedule
- Accommodation
- AccommodationLike
- AccommodationComment
- RentalCarOption
- RentalCarComment
- TravelDiary
- DiaryPhoto
- ChecklistItem
- Notice
- Expense

위 모델을 models.py에 작성한다.

### Step 3. 관리자 페이지 구성
- 모든 모델을 admin.py에 등록한다.
- Place, Schedule, TravelDiary, Accommodation은 목록에서 주요 필드를 확인할 수 있게 list_display를 설정한다.
- 검색 가능한 필드는 search_fields를 설정한다.
- 필터가 필요한 항목은 list_filter를 설정한다.

### Step 4. 기본 페이지 구현
- home
- schedule_list
- place_list
- place_detail
- diary_list
- diary_create
- diary_update
- diary_delete
- accommodation_list
- rentalcar_list
- checklist
- expense_list
- emergency

### Step 5. 좋아요 기능 구현
- PlaceLike를 사용해 장소 좋아요를 구현한다.
- 같은 사용자가 같은 장소에 중복 좋아요를 누르지 못하게 한다.
- 다시 누르면 좋아요가 취소되게 한다.
- AccommodationLike도 같은 방식으로 구현한다.

### Step 6. 댓글 기능 구현
- PlaceComment 작성 기능을 만든다.
- AccommodationComment 작성 기능을 만든다.
- RentalCarComment 작성 기능을 만든다.
- 가족 사용자는 본인 댓글만 삭제 가능하게 한다.
- 관리자는 모든 댓글 삭제 가능하게 한다.

### Step 7. 여행일지 기능 구현
- 여행일지 목록, 상세, 작성, 수정, 삭제를 구현한다.
- 작성자 본인만 수정/삭제 가능하게 한다.
- 관리자는 전체 관리 가능하게 한다.
- DiaryPhoto로 사진 업로드를 지원한다.
- 사진 업로드 용량 제한을 고려한다.

### Step 8. 권한 처리
- 로그인하지 않은 사용자는 전체 페이지 접근 불가
- 관리자만 최종 일정, 비용, 공지, 장소 후보 등록/수정/삭제 가능
- 가족 사용자는 좋아요, 댓글, 여행일지, 준비물 체크 가능
- 본인 글/댓글만 수정 삭제 가능

### Step 9. 모바일 화면 최적화
- Bootstrap 또는 Tailwind CSS를 사용한다.
- 장소 후보와 숙소 후보는 카드 형태로 표시한다.
- 가족들이 휴대폰으로 보기 쉽게 한다.

### Step 10. 배포 준비
- requirements.txt 생성
- DEBUG=False 설정 준비
- static collect 설정
- Gunicorn 실행 설정
- Nginx reverse proxy 예시 작성
- media 파일 제공 설정
- README에 배포 방법 기록

---

## 15. 요구사항 요약

이 프로젝트는 단순 여행 안내 사이트가 아니다.

핵심은 다음과 같다.

```text
1. 가족 전용 로그인 사이트
2. 관리자는 최종 정보만 수정
3. 가족들은 장소 후보에 좋아요와 댓글 가능
4. 가족들은 여행일지 작성과 사진 업로드 가능
5. 아이 중심 여행이므로 장소별 아이 적합도, 유모차 가능 여부, 비 오는 날 가능 여부를 표시
6. 2026년 9월 11일 ~ 9월 14일 일정 기준
7. 미니PC 서버에서 운영
8. 모바일 화면을 최우선으로 설계
9. 개인정보는 최소 저장
10. DB와 사진 백업 필수
```

---

## 16. 초기 샘플 데이터

### 장소 후보 예시

```text
츄라우미 수족관
지역: 모토부
카테고리: 실내 / 관광
아이 적합도: 매우 좋음
유모차 가능: 가능
비 오는 날 가능: 가능
예상 체류시간: 2~3시간
이동 부담: 높음
추천 이유: 아이들이 좋아하고 날씨 영향을 적게 받는 대표 관광지
```

```text
아메리칸빌리지
지역: 차탄
카테고리: 쇼핑 / 산책 / 식당
아이 적합도: 좋음
유모차 가능: 가능
비 오는 날 가능: 일부 가능
예상 체류시간: 2~3시간
이동 부담: 낮음
추천 이유: 첫날 가볍게 산책하고 식사하기 좋음
```

```text
코우리대교
지역: 북부
카테고리: 드라이브 / 바다
아이 적합도: 보통
유모차 가능: 가능
비 오는 날 가능: 비추천
예상 체류시간: 30분~1시간
이동 부담: 보통
추천 이유: 드라이브 코스로 좋고 사진 찍기 좋음
```

```text
만좌모
지역: 온나손
카테고리: 자연 / 관광
아이 적합도: 보통
유모차 가능: 확인 필요
비 오는 날 가능: 비추천
예상 체류시간: 30분~1시간
이동 부담: 낮음
추천 이유: 짧게 보기 좋은 대표 자연 관광지
```

### 준비물 예시

```text
여권
국제운전면허증
한국 운전면허증
신용카드
엔화
eSIM 또는 로밍
아이 수영복
아쿠아슈즈
모자
선크림
해열제
체온계
기저귀
물티슈
유모차
보조배터리
충전기
```

---

## 17. 최종 목표

가족들이 사이트에 접속하면 다음을 할 수 있어야 한다.

```text
1. 여행 전체 일정을 한눈에 본다.
2. 장소 후보를 보고 좋아요를 누른다.
3. 댓글로 의견을 남긴다.
4. 관리자는 투표와 댓글을 보고 최종 일정을 확정한다.
5. 여행 중 각 가족은 여행일지를 작성한다.
6. 사진과 후기를 가족끼리 공유한다.
7. 준비물, 렌터카, 숙소, 비용 정보를 한곳에서 확인한다.
8. 태풍이나 비가 올 경우 대체 일정을 확인한다.
```
