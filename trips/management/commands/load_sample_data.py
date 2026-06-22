from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from trips.models import ChecklistItem, Family, Schedule, UserProfile

CHECKLIST_ITEMS = [
    '여권', '국제운전면허증', '한국 운전면허증', '신용카드', '엔화', 'eSIM 또는 로밍',
    '아이 수영복', '아쿠아슈즈', '모자', '선크림', '해열제', '체온계',
    '기저귀', '물티슈', '유모차', '보조배터리', '충전기',
]

SCHEDULE_DAYS = [
    (1, '2026-09-11', ['나하공항 도착', '렌터카 수령', '숙소 이동', '차탄 아메리칸빌리지 산책', '저녁식사', '숙소 휴식']),
    (2, '2026-09-12', ['츄라우미 수족관', '점심', '비세후쿠기길', '코우리대교 드라이브', '숙소 복귀']),
    (3, '2026-09-13', ['오전 리조트 수영장', '점심', '만좌모 또는 카페', '저녁', '여행일지 작성']),
    (4, '2026-09-14', ['체크아웃', '국제거리 또는 쇼핑몰', '렌터카 반납', '나하공항 출발']),
]


class Command(BaseCommand):
    help = '가족 계정, 준비물 체크리스트, 최종 일정 뼈대를 등록합니다. (장소/숙소/렌터카 후보는 가족들이 직접 등록)'

    def handle(self, *args, **options):
        User = get_user_model()
        admin_user = User.objects.filter(is_superuser=True).first()

        families_created = []
        for i in range(1, 5):
            family, _ = Family.objects.get_or_create(
                name=f'{i}번 가족',
                defaults={'adult_count': 2, 'child_count': 1},
            )
            families_created.append(family)

            username = f'family{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username=username, password='okinawa2026')
                UserProfile.objects.create(user=user, family=family, role='family')
                self.stdout.write(f'가족 계정 생성: {username} / okinawa2026')

        if admin_user and not hasattr(admin_user, 'profile'):
            UserProfile.objects.create(user=admin_user, role='admin')

        for family in families_created:
            for item in CHECKLIST_ITEMS:
                ChecklistItem.objects.get_or_create(family=family, item=item)

        order = 0
        for day_number, date, titles in SCHEDULE_DAYS:
            for title in titles:
                order += 1
                Schedule.objects.get_or_create(
                    date=date, day_number=day_number, title=title, defaults={'order': order},
                )

        self.stdout.write(self.style.SUCCESS('가족 계정/준비물/일정 데이터 등록이 완료되었습니다.'))
