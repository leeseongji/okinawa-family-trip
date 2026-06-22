import re

from django.conf import settings
from django.db import models

_MAPS_SRC_RE = re.compile(
    r'src\s*=\s*["\'](https://(?:www\.google\.com/maps/embed|maps\.google\.com/maps)[^"\']*)["\']',
    re.IGNORECASE,
)


def extract_google_maps_iframe(embed_html):
    """구글맵 '지도 퍼가기'로 복사한 코드에서 src만 뽑아 안전한 iframe으로 재구성한다."""
    if not embed_html:
        return ''
    match = _MAPS_SRC_RE.search(embed_html)
    if not match:
        return ''
    src = match.group(1).replace('"', '&quot;')
    return (
        f'<iframe src="{src}" width="100%" height="100%" style="border:0;" '
        f'loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>'
    )


class Family(models.Model):
    name = models.CharField(max_length=50)
    adult_count = models.PositiveSmallIntegerField(default=0)
    child_count = models.PositiveSmallIntegerField(default=0)
    child_note = models.CharField(max_length=200, blank=True)
    memo = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', '관리자'),
        ('family', '가족 사용자'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    family = models.ForeignKey(Family, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='family')
    last_seen_comments_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'

    @property
    def is_admin_role(self):
        return self.role == 'admin' or self.user.is_superuser


class Place(models.Model):
    CATEGORY_CHOICES = [
        ('sightseeing', '관광'),
        ('indoor', '실내'),
        ('beach', '해변'),
        ('restaurant', '식당'),
        ('cafe', '카페'),
        ('shopping', '쇼핑'),
        ('mart', '마트'),
        ('hospital', '병원/약국'),
        ('rainy_backup', '비 오는 날 대체 장소'),
    ]
    CHILD_FRIENDLY_CHOICES = [
        ('very_good', '매우 좋음'),
        ('good', '좋음'),
        ('normal', '보통'),
        ('check_needed', '확인 필요'),
        ('not_recommended', '비추천'),
    ]
    TRAVEL_BURDEN_CHOICES = [
        ('low', '낮음'),
        ('normal', '보통'),
        ('high', '높음'),
    ]

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, blank=True, default='sightseeing')
    area = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    child_friendly_level = models.CharField(max_length=20, choices=CHILD_FRIENDLY_CHOICES, default='normal')
    stroller_available = models.BooleanField(default=False)
    rainy_day_available = models.BooleanField(default=False)
    expected_time = models.CharField(max_length=50, blank=True)
    travel_burden = models.CharField(max_length=10, choices=TRAVEL_BURDEN_CHOICES, default='normal')
    recommended_age = models.CharField(max_length=50, blank=True)
    map_link = models.URLField(
        blank=True,
        verbose_name='구글맵 공유 링크',
        help_text='구글맵 앱/웹에서 공유한 링크(예: maps.app.goo.gl/...)를 붙여넣으면 이름과 지도가 자동으로 채워집니다.',
    )
    map_embed_html = models.TextField(
        blank=True,
        verbose_name='구글맵 퍼가기 코드 (수동)',
        help_text='자동 인식이 안 될 때, 구글맵에서 공유 → 지도 퍼가기를 눌러 복사한 <iframe> 코드를 붙여넣으세요.',
    )
    image = models.ImageField(upload_to='places/', blank=True, null=True)
    is_selected = models.BooleanField(default=False, verbose_name='최종 일정 반영 여부')
    admin_memo = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='created_places')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @property
    def safe_map_iframe(self):
        return extract_google_maps_iframe(self.map_embed_html)

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()


class PlaceLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='place_likes')
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'place'], name='unique_user_place_like')
        ]

    def __str__(self):
        return f'{self.user} - {self.place}'


class PlaceComment(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='place_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} - {self.place} 댓글'


class Schedule(models.Model):
    date = models.DateField()
    day_number = models.PositiveSmallIntegerField(verbose_name='일차')
    time = models.TimeField(null=True, blank=True, verbose_name='시간')
    time_label = models.CharField(max_length=50, blank=True)
    title = models.CharField(max_length=100)
    place = models.ForeignKey(Place, on_delete=models.SET_NULL, null=True, blank=True, related_name='schedules')
    memo = models.TextField(blank=True)
    child_note = models.CharField(max_length=200, blank=True)
    rainy_day_backup = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'time', 'order']

    def __str__(self):
        return f'{self.day_number}일차 - {self.title}'


class Accommodation(models.Model):
    name = models.CharField(max_length=100)
    area = models.CharField(max_length=50, blank=True)
    address = models.CharField(max_length=200, blank=True, verbose_name='주소 (참고용)')
    map_link = models.URLField(
        blank=True,
        verbose_name='구글맵 공유 링크',
        help_text='구글맵 앱/웹에서 공유한 링크(예: maps.app.goo.gl/...)를 붙여넣으면 이름과 지도가 자동으로 채워집니다.',
    )
    map_embed_html = models.TextField(
        blank=True,
        verbose_name='구글맵 퍼가기 코드 (수동)',
        help_text='자동 인식이 안 될 때, 구글맵에서 공유 → 지도 퍼가기를 눌러 복사한 <iframe> 코드를 붙여넣으세요.',
    )
    image = models.ImageField(upload_to='accommodations/', blank=True, null=True)
    accommodation_type = models.CharField(max_length=50, blank=True)
    room_count = models.PositiveSmallIntegerField(default=1)
    has_pool = models.BooleanField(default=False)
    has_breakfast = models.BooleanField(default=False)
    has_parking = models.BooleanField(default=False)
    has_laundry = models.BooleanField(default=False)
    convenience_store_nearby = models.BooleanField(default=False)
    hospital_nearby = models.BooleanField(default=False)
    beach_access = models.BooleanField(default=False)
    child_bed_available = models.BooleanField(default=False)
    price_per_night = models.PositiveIntegerField(default=0)
    total_price = models.PositiveIntegerField(default=0)
    booking_url = models.URLField(blank=True)
    admin_memo = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_accommodations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @property
    def safe_map_iframe(self):
        return extract_google_maps_iframe(self.map_embed_html)

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()

    @property
    def map_query(self):
        return self.address or f'{self.name} {self.area}'


class AccommodationLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='accommodation_likes')
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'accommodation'], name='unique_user_accommodation_like')
        ]

    def __str__(self):
        return f'{self.user} - {self.accommodation}'


class AccommodationComment(models.Model):
    accommodation = models.ForeignKey(Accommodation, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='accommodation_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} - {self.accommodation} 댓글'


class RentalCarOption(models.Model):
    company_name = models.CharField(max_length=100)
    car_type = models.CharField(max_length=100)
    car_count = models.PositiveSmallIntegerField(default=1)
    passenger_capacity = models.PositiveSmallIntegerField(default=0)
    child_seat_count = models.PositiveSmallIntegerField(default=0)
    junior_seat_count = models.PositiveSmallIntegerField(default=0)
    pickup_location = models.CharField(max_length=100, blank=True)
    return_location = models.CharField(max_length=100, blank=True)
    insurance_included = models.BooleanField(default=False)
    etc_included = models.BooleanField(default=False)
    fuel_policy = models.CharField(max_length=100, blank=True)
    total_price = models.PositiveIntegerField(default=0)
    booking_url = models.URLField(blank=True)
    admin_memo = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_rentalcar_options')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.company_name} - {self.car_type}'

    @property
    def comment_count(self):
        return self.comments.count()


class RentalCarComment(models.Model):
    rental_car_option = models.ForeignKey(RentalCarOption, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rentalcar_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} - {self.rental_car_option} 댓글'


class FlightOption(models.Model):
    airline = models.CharField(max_length=50, verbose_name='가는 항공사')
    depart_time = models.CharField(max_length=20, verbose_name='출발 시각', help_text='예: 11:30 ICN')
    arrive_time = models.CharField(max_length=20, verbose_name='도착 시각', help_text='예: 14:00 OKA')
    duration = models.CharField(max_length=50, blank=True, verbose_name='가는 비행시간')
    return_airline = models.CharField(max_length=50, blank=True, verbose_name='오는 항공사')
    return_depart_time = models.CharField(max_length=20, blank=True, verbose_name='귀국 출발 시각')
    return_arrive_time = models.CharField(max_length=20, blank=True, verbose_name='귀국 도착 시각')
    return_duration = models.CharField(max_length=50, blank=True, verbose_name='오는 비행시간')
    price = models.PositiveIntegerField(default=0, verbose_name='왕복 가격(원)')
    booking_url = models.URLField(blank=True)
    admin_memo = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_flight_options')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['price']

    def __str__(self):
        return f'{self.airline} {self.depart_time}-{self.arrive_time}'

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()


class FlightLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='flight_likes')
    flight_option = models.ForeignKey(FlightOption, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'flight_option'], name='unique_user_flight_like')
        ]

    def __str__(self):
        return f'{self.user} - {self.flight_option}'


class FlightComment(models.Model):
    flight_option = models.ForeignKey(FlightOption, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='flight_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user} - {self.flight_option} 댓글'


class TravelDiary(models.Model):
    title = models.CharField(max_length=100)
    date = models.DateField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='travel_diaries')
    family = models.ForeignKey(Family, on_delete=models.SET_NULL, null=True, blank=True, related_name='diaries')
    place = models.ForeignKey(Place, on_delete=models.SET_NULL, null=True, blank=True, related_name='diaries')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return self.title


class DiaryPhoto(models.Model):
    diary = models.ForeignKey(TravelDiary, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='diary_photos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.diary} 사진'

    def save(self, *args, **kwargs):
        if self.image and self._state.adding:
            self._resize_image()
        super().save(*args, **kwargs)

    def _resize_image(self):
        from io import BytesIO

        from django.core.files.base import ContentFile
        from PIL import Image, ImageOps

        MAX_DIMENSION = 1600

        self.image.seek(0)
        img = Image.open(self.image)
        img = ImageOps.exif_transpose(img)

        if img.width > MAX_DIMENSION or img.height > MAX_DIMENSION:
            img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=85, optimize=True)
        name = self.image.name.rsplit('.', 1)[0] + '.jpg'
        self.image = ContentFile(buffer.getvalue(), name=name)


class ChecklistItem(models.Model):
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='checklist_items')
    item = models.CharField(max_length=100)
    is_checked = models.BooleanField(default=False)
    memo = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.family} - {self.item}'


class Poll(models.Model):
    title = models.CharField(max_length=200, verbose_name='투표 제목')
    description = models.TextField(blank=True, verbose_name='설명')
    is_active = models.BooleanField(default=True, verbose_name='진행 중')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_polls')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def voter_count(self):
        return self.votes.filter(rank=1).values('user').distinct().count()


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='options')
    label = models.CharField(max_length=200)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.poll} - {self.label}'

    def rank_count(self, rank):
        return self.votes.filter(rank=rank).count()


class PollVote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='votes')
    option = models.ForeignKey(PollOption, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='poll_votes')
    rank = models.PositiveSmallIntegerField(verbose_name='순위 (1=1순위)')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['poll', 'user', 'option'], name='unique_poll_user_option'),
            models.UniqueConstraint(fields=['poll', 'user', 'rank'], name='unique_poll_user_rank'),
        ]

    def __str__(self):
        return f'{self.user} - {self.option} ({self.rank}순위)'


class Notice(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='notices')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('flight', '항공권'),
        ('accommodation', '숙소'),
        ('rentalcar', '렌터카'),
        ('parking', '주차비'),
        ('toll', '고속도로비'),
        ('ticket', '입장권'),
        ('food', '식비'),
        ('mart', '마트비'),
        ('etc', '기타 비용'),
    ]

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    title = models.CharField(max_length=100)
    amount = models.PositiveIntegerField(default=0)
    payer = models.CharField(max_length=100, blank=True)
    split_rule = models.CharField(max_length=200, blank=True)
    memo = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
