from itertools import chain

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    AccommodationCommentForm,
    AccommodationForm,
    FlightCommentForm,
    FlightOptionForm,
    PlaceCommentForm,
    PlaceForm,
    PollForm,
    RentalCarCommentForm,
    RentalCarOptionForm,
    ScheduleForm,
    TravelDiaryForm,
)
from .maps_utils import resolve_google_maps_link
from .models import (
    Accommodation,
    AccommodationComment,
    AccommodationLike,
    ChecklistItem,
    DiaryPhoto,
    Expense,
    FlightComment,
    FlightLike,
    FlightOption,
    Notice,
    Place,
    PlaceComment,
    PlaceLike,
    Poll,
    PollOption,
    PollVote,
    RentalCarComment,
    RentalCarOption,
    Schedule,
    TravelDiary,
)

TRIP_START_DATE = timezone.datetime(2026, 9, 11).date()
TRIP_END_DATE = timezone.datetime(2026, 9, 14).date()

RENTALCAR_SEARCH_LINKS = [
    {
        'name': 'Trip.com',
        'url': 'https://kr.trip.com/carhire/online/list?scountry=42&locale=ko-KR&curr=KRW&fromPage=Home&pcity=207&pcityname=%EC%98%A4%ED%82%A4%EB%82%98%EC%99%80&ptime=2026%2F09%2F11%2010%3A00&pcode=OKA&paddress=%EB%82%98%ED%95%98%20%EA%B3%B5%ED%95%AD&ptype=1&ptimezone=&plat=26.206403&plon=127.646542&rcity=207&rcityname=%EC%98%A4%ED%82%A4%EB%82%98%EC%99%80&rtime=2026%2F09%2F14%2010%3A00&rcode=OKA&raddress=%EB%82%98%ED%95%98%20%EA%B3%B5%ED%95%AD&rtype=1&rtimezone=&rlat=26.206403&rlon=127.646542&age=30-60&channelid=238827&utm_source=naver&allianceid=14887&sid=88858575',
    },
    {
        'name': 'Klook',
        'url': 'https://www.klook.com/ko/car-rentals/results/?pDate=2026-09-11%2010%3A00&dDate=2026-09-14%2010%3A00&pick=%EB%82%98%ED%95%98%20%EA%B3%B5%ED%95%AD&lat=26.19581&long=127.64587&code=JP&iata=&pCityId=13641&pCityName=&pPoiId=&search_id=7a01e225e7be11789a25b691b5dcdd81',
    },
    {
        'name': '오키투어',
        'url': 'https://www.okitour.co.kr/rentacars/search/?local=okinawa&reservation_date=2026-09-11&reservation_time=10:00&return_date=2026-09-14&return_time=10:00&pickup_car_area=1&return_car_area=1&mode=local&different_branch=false',
    },
]

MAX_DIARY_PHOTOS = 5
MAX_PHOTO_SIZE = 5 * 1024 * 1024


def is_admin_user(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.role == 'admin')


@login_required
def home(request):
    today = timezone.localdate()
    d_day = (TRIP_START_DATE - today).days

    active_poll = Poll.objects.filter(is_active=True).first()
    context = {
        'd_day': d_day,
        'trip_start': TRIP_START_DATE,
        'trip_end': TRIP_END_DATE,
        'recent_notices': Notice.objects.all()[:3],
        'top_places': Place.objects.order_by('-id')[:5],
        'recent_comments': PlaceComment.objects.select_related('place', 'user').order_by('-created_at')[:5],
        'recent_diaries': TravelDiary.objects.select_related('author').order_by('-created_at')[:5],
        'active_poll': active_poll,
        'my_poll_voted': bool(active_poll and PollVote.objects.filter(poll=active_poll, user=request.user).exists()),
    }
    return render(request, 'trips/home.html', context)


@login_required
def schedule_list(request):
    schedules = Schedule.objects.select_related('place').all()
    days = {}
    for schedule in schedules:
        days.setdefault(schedule.day_number, []).append(schedule)
    context = {
        'days': sorted(days.items()),
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/schedule_list.html', context)


def _day_number_for_date(date):
    return (date - TRIP_START_DATE).days + 1


def _autofill_from_map_link(post_data):
    """구글맵 공유 링크가 있으면 풀어서 이름/지도 임베드를 비어있는 칸에 채워준다."""
    map_link = post_data.get('map_link', '').strip()
    if not map_link:
        return post_data
    name, embed_src = resolve_google_maps_link(map_link)
    if name and not post_data.get('name', '').strip():
        post_data['name'] = name
    if embed_src and not post_data.get('map_embed_html', '').strip():
        post_data['map_embed_html'] = f'<iframe src="{embed_src}"></iframe>'
    return post_data


@login_required
def schedule_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('최종 일정 등록은 관리자만 가능합니다.')
    if request.method == 'POST':
        form = ScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.day_number = _day_number_for_date(schedule.date)
            schedule.save()
            messages.success(request, '일정이 등록되었습니다.')
            return redirect('schedule_list')
    else:
        form = ScheduleForm()
    return render(request, 'trips/schedule_form.html', {
        'form': form, 'mode': 'create',
        'trip_start': TRIP_START_DATE, 'trip_end': TRIP_END_DATE,
    })


@login_required
def schedule_update(request, pk):
    if not is_admin_user(request.user):
        raise PermissionDenied('최종 일정 수정은 관리자만 가능합니다.')
    schedule = get_object_or_404(Schedule, pk=pk)
    if request.method == 'POST':
        form = ScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.day_number = _day_number_for_date(schedule.date)
            schedule.save()
            messages.success(request, '일정이 수정되었습니다.')
            return redirect('schedule_list')
    else:
        form = ScheduleForm(instance=schedule)
    return render(request, 'trips/schedule_form.html', {
        'form': form, 'mode': 'update', 'schedule': schedule,
        'trip_start': TRIP_START_DATE, 'trip_end': TRIP_END_DATE,
    })


@login_required
def schedule_delete(request, pk):
    if not is_admin_user(request.user):
        raise PermissionDenied('최종 일정 삭제는 관리자만 가능합니다.')
    schedule = get_object_or_404(Schedule, pk=pk)
    if request.method == 'POST':
        schedule.delete()
        messages.success(request, '일정이 삭제되었습니다.')
    return redirect('schedule_list')


@login_required
def place_list(request):
    places = Place.objects.all()

    category = request.GET.get('category')
    area = request.GET.get('area')
    sort = request.GET.get('sort')

    if category:
        places = places.filter(category=category)
    if area:
        places = places.filter(area=area)

    if sort == 'likes':
        places = sorted(places, key=lambda p: p.like_count, reverse=True)
    elif sort == 'area':
        places = places.order_by('area')
    elif sort == 'category':
        places = places.order_by('category')
    elif sort == 'rainy':
        places = places.filter(rainy_day_available=True)
    elif sort == 'burden':
        burden_order = {'low': 0, 'normal': 1, 'high': 2}
        places = sorted(places, key=lambda p: burden_order.get(p.travel_burden, 1))
    else:
        places = places.order_by('-created_at')

    context = {
        'places': places,
        'categories': Place.CATEGORY_CHOICES,
        'selected_category': category,
        'selected_area': area,
        'selected_sort': sort,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/place_list.html', context)


@login_required
def place_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('장소 후보 등록은 관리자만 가능합니다.')
    if request.method == 'POST':
        data = _autofill_from_map_link(request.POST.copy())
        form = PlaceForm(data, request.FILES)
        if form.is_valid():
            place = form.save(commit=False)
            place.created_by = request.user
            place.save()
            messages.success(request, '장소 후보가 등록되었습니다.')
            return redirect('place_detail', pk=place.pk)
    else:
        form = PlaceForm()
    return render(request, 'trips/place_form.html', {'form': form})


@login_required
def place_detail(request, pk):
    place = get_object_or_404(Place, pk=pk)
    user_liked = place.likes.filter(user=request.user).exists()
    comments = place.comments.select_related('user').all()
    comment_form = PlaceCommentForm()

    context = {
        'place': place,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/place_detail.html', context)


@login_required
def place_like_toggle(request, pk):
    if request.method != 'POST':
        return redirect('place_detail', pk=pk)

    place = get_object_or_404(Place, pk=pk)
    like = PlaceLike.objects.filter(user=request.user, place=place).first()
    if like:
        like.delete()
    else:
        PlaceLike.objects.create(user=request.user, place=place)
    return redirect('place_detail', pk=pk)


@login_required
def place_comment_create(request, pk):
    place = get_object_or_404(Place, pk=pk)
    if request.method == 'POST':
        form = PlaceCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.place = place
            comment.user = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
    return redirect('place_detail', pk=pk)


@login_required
def place_comment_delete(request, pk, comment_pk):
    comment = get_object_or_404(PlaceComment, pk=comment_pk, place_id=pk)
    if comment.user != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 댓글만 삭제할 수 있습니다.')
    if request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')
    return redirect('place_detail', pk=pk)


@login_required
def diary_list(request):
    diaries = TravelDiary.objects.select_related('author', 'family', 'place').all()

    date_filter = request.GET.get('date')
    family_filter = request.GET.get('family')
    place_filter = request.GET.get('place')

    if date_filter:
        diaries = diaries.filter(date=date_filter)
    if family_filter:
        diaries = diaries.filter(family_id=family_filter)
    if place_filter:
        diaries = diaries.filter(place_id=place_filter)

    context = {
        'diaries': diaries,
        'places': Place.objects.all(),
    }
    return render(request, 'trips/diary_list.html', context)


@login_required
def diary_detail(request, pk):
    diary = get_object_or_404(TravelDiary.objects.select_related('author', 'family', 'place'), pk=pk)
    context = {
        'diary': diary,
        'can_edit': diary.author == request.user or is_admin_user(request.user),
    }
    return render(request, 'trips/diary_detail.html', context)


def _save_diary_photos(request, diary):
    photos = request.FILES.getlist('photos')
    if len(photos) > MAX_DIARY_PHOTOS:
        messages.warning(request, f'사진은 최대 {MAX_DIARY_PHOTOS}장까지 업로드할 수 있습니다. 처음 {MAX_DIARY_PHOTOS}장만 저장됩니다.')
        photos = photos[:MAX_DIARY_PHOTOS]
    for photo in photos:
        if photo.size > MAX_PHOTO_SIZE:
            messages.warning(request, f'{photo.name} 파일은 5MB를 초과하여 업로드되지 않았습니다.')
            continue
        DiaryPhoto.objects.create(diary=diary, image=photo)


@login_required
def diary_create(request):
    if request.method == 'POST':
        form = TravelDiaryForm(request.POST)
        if form.is_valid():
            diary = form.save(commit=False)
            diary.author = request.user
            diary.save()
            _save_diary_photos(request, diary)
            messages.success(request, '여행일지가 등록되었습니다.')
            return redirect('diary_detail', pk=diary.pk)
    else:
        form = TravelDiaryForm()
    return render(request, 'trips/diary_form.html', {'form': form, 'mode': 'create'})


@login_required
def diary_update(request, pk):
    diary = get_object_or_404(TravelDiary, pk=pk)
    if diary.author != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 글만 수정할 수 있습니다.')

    if request.method == 'POST':
        form = TravelDiaryForm(request.POST, instance=diary)
        if form.is_valid():
            form.save()
            _save_diary_photos(request, diary)
            messages.success(request, '여행일지가 수정되었습니다.')
            return redirect('diary_detail', pk=diary.pk)
    else:
        form = TravelDiaryForm(instance=diary)
    return render(request, 'trips/diary_form.html', {'form': form, 'mode': 'update', 'diary': diary})


@login_required
def diary_delete(request, pk):
    diary = get_object_or_404(TravelDiary, pk=pk)
    if diary.author != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 글만 삭제할 수 있습니다.')
    if request.method == 'POST':
        diary.delete()
        messages.success(request, '여행일지가 삭제되었습니다.')
        return redirect('diary_list')
    return render(request, 'trips/diary_confirm_delete.html', {'diary': diary})


@login_required
def accommodation_list(request):
    accommodations = Accommodation.objects.all().order_by('area', 'name')
    context = {
        'accommodations': accommodations,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/accommodation_list.html', context)


@login_required
def accommodation_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('숙소 후보 등록은 관리자만 가능합니다.')
    if request.method == 'POST':
        data = _autofill_from_map_link(request.POST.copy())
        form = AccommodationForm(data, request.FILES)
        if form.is_valid():
            accommodation = form.save(commit=False)
            accommodation.created_by = request.user
            accommodation.save()
            messages.success(request, '숙소 후보가 등록되었습니다.')
            return redirect('accommodation_detail', pk=accommodation.pk)
    else:
        form = AccommodationForm()
    return render(request, 'trips/accommodation_form.html', {'form': form})


@login_required
def accommodation_detail(request, pk):
    accommodation = get_object_or_404(Accommodation, pk=pk)
    user_liked = accommodation.likes.filter(user=request.user).exists()
    comments = accommodation.comments.select_related('user').all()
    comment_form = AccommodationCommentForm()

    context = {
        'accommodation': accommodation,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/accommodation_detail.html', context)


@login_required
def accommodation_like_toggle(request, pk):
    if request.method != 'POST':
        return redirect('accommodation_detail', pk=pk)

    accommodation = get_object_or_404(Accommodation, pk=pk)
    like = AccommodationLike.objects.filter(user=request.user, accommodation=accommodation).first()
    if like:
        like.delete()
    else:
        AccommodationLike.objects.create(user=request.user, accommodation=accommodation)
    return redirect('accommodation_detail', pk=pk)


@login_required
def accommodation_comment_create(request, pk):
    accommodation = get_object_or_404(Accommodation, pk=pk)
    if request.method == 'POST':
        form = AccommodationCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.accommodation = accommodation
            comment.user = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
    return redirect('accommodation_detail', pk=pk)


@login_required
def accommodation_comment_delete(request, pk, comment_pk):
    comment = get_object_or_404(AccommodationComment, pk=comment_pk, accommodation_id=pk)
    if comment.user != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 댓글만 삭제할 수 있습니다.')
    if request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')
    return redirect('accommodation_detail', pk=pk)


@login_required
def rentalcar_list(request):
    options = RentalCarOption.objects.all()
    context = {
        'options': options,
        'is_admin_user': is_admin_user(request.user),
        'search_links': RENTALCAR_SEARCH_LINKS,
    }
    return render(request, 'trips/rentalcar_list.html', context)


@login_required
def rentalcar_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('렌터카 후보 등록은 관리자만 가능합니다.')
    if request.method == 'POST':
        form = RentalCarOptionForm(request.POST)
        if form.is_valid():
            option = form.save(commit=False)
            option.created_by = request.user
            option.save()
            messages.success(request, '렌터카 후보가 등록되었습니다.')
            return redirect('rentalcar_detail', pk=option.pk)
    else:
        form = RentalCarOptionForm()
    return render(request, 'trips/rentalcar_form.html', {'form': form})


@login_required
def rentalcar_detail(request, pk):
    option = get_object_or_404(RentalCarOption, pk=pk)
    comments = option.comments.select_related('user').all()
    comment_form = RentalCarCommentForm()

    context = {
        'option': option,
        'comments': comments,
        'comment_form': comment_form,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/rentalcar_detail.html', context)


@login_required
def rentalcar_comment_create(request, pk):
    option = get_object_or_404(RentalCarOption, pk=pk)
    if request.method == 'POST':
        form = RentalCarCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.rental_car_option = option
            comment.user = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
    return redirect('rentalcar_detail', pk=pk)


@login_required
def rentalcar_comment_delete(request, pk, comment_pk):
    comment = get_object_or_404(RentalCarComment, pk=comment_pk, rental_car_option_id=pk)
    if comment.user != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 댓글만 삭제할 수 있습니다.')
    if request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')
    return redirect('rentalcar_detail', pk=pk)


@login_required
def flight_list(request):
    options = FlightOption.objects.all()
    context = {
        'options': options,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/flight_list.html', context)


@login_required
def flight_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('항공편 후보 등록은 관리자만 가능합니다.')
    if request.method == 'POST':
        form = FlightOptionForm(request.POST)
        if form.is_valid():
            option = form.save(commit=False)
            option.created_by = request.user
            option.save()
            messages.success(request, '항공편 후보가 등록되었습니다.')
            return redirect('flight_detail', pk=option.pk)
    else:
        form = FlightOptionForm()
    return render(request, 'trips/flight_form.html', {'form': form})


@login_required
def flight_detail(request, pk):
    option = get_object_or_404(FlightOption, pk=pk)
    user_liked = option.likes.filter(user=request.user).exists()
    comments = option.comments.select_related('user').all()
    comment_form = FlightCommentForm()

    context = {
        'option': option,
        'user_liked': user_liked,
        'comments': comments,
        'comment_form': comment_form,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/flight_detail.html', context)


@login_required
def flight_like_toggle(request, pk):
    if request.method != 'POST':
        return redirect('flight_detail', pk=pk)

    option = get_object_or_404(FlightOption, pk=pk)
    like = FlightLike.objects.filter(user=request.user, flight_option=option).first()
    if like:
        like.delete()
    else:
        FlightLike.objects.create(user=request.user, flight_option=option)
    return redirect('flight_detail', pk=pk)


@login_required
def flight_comment_create(request, pk):
    option = get_object_or_404(FlightOption, pk=pk)
    if request.method == 'POST':
        form = FlightCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.flight_option = option
            comment.user = request.user
            comment.save()
            messages.success(request, '댓글이 등록되었습니다.')
    return redirect('flight_detail', pk=pk)


@login_required
def flight_comment_delete(request, pk, comment_pk):
    comment = get_object_or_404(FlightComment, pk=comment_pk, flight_option_id=pk)
    if comment.user != request.user and not is_admin_user(request.user):
        raise PermissionDenied('본인 댓글만 삭제할 수 있습니다.')
    if request.method == 'POST':
        comment.delete()
        messages.success(request, '댓글이 삭제되었습니다.')
    return redirect('flight_detail', pk=pk)


@login_required
def checklist(request):
    user_profile = getattr(request.user, 'profile', None)
    admin_view = is_admin_user(request.user)

    if request.method == 'POST':
        item = get_object_or_404(ChecklistItem, pk=request.POST.get('item_id'))
        can_toggle = admin_view or (user_profile and item.family_id == user_profile.family_id)
        if not can_toggle:
            raise PermissionDenied('본인 가족 준비물만 체크할 수 있습니다.')
        item.is_checked = not item.is_checked
        item.save()
        return redirect('checklist')

    if admin_view:
        items = ChecklistItem.objects.select_related('family').all()
    elif user_profile and user_profile.family_id:
        items = ChecklistItem.objects.filter(family=user_profile.family).all()
    else:
        items = ChecklistItem.objects.none()

    families = {}
    for item in items:
        families.setdefault(item.family, []).append(item)

    context = {'families': families.items()}
    return render(request, 'trips/checklist.html', context)


@login_required
def expense_list(request):
    expenses = Expense.objects.all()
    total = sum(expense.amount for expense in expenses)
    context = {'expenses': expenses, 'total': total}
    return render(request, 'trips/expense_list.html', context)


@login_required
def like_ranking(request):
    places = Place.objects.annotate(num_likes=Count('likes')).order_by('-num_likes', 'name')
    accommodations = Accommodation.objects.annotate(num_likes=Count('likes')).order_by('-num_likes', 'name')
    context = {'places': places, 'accommodations': accommodations}
    return render(request, 'trips/like_ranking.html', context)


@login_required
def notifications(request):
    profile = getattr(request.user, 'profile', None)
    since = profile.last_seen_comments_at if profile else None
    if since is None:
        since = timezone.now() - timezone.timedelta(days=1)

    place_comments = PlaceComment.objects.filter(created_at__gt=since).exclude(user=request.user).select_related('place', 'user')
    accommodation_comments = AccommodationComment.objects.filter(created_at__gt=since).exclude(user=request.user).select_related('accommodation', 'user')
    rentalcar_comments = RentalCarComment.objects.filter(created_at__gt=since).exclude(user=request.user).select_related('rental_car_option', 'user')
    flight_comments = FlightComment.objects.filter(created_at__gt=since).exclude(user=request.user).select_related('flight_option', 'user')

    recent_comments = sorted(
        chain(place_comments, accommodation_comments, rentalcar_comments, flight_comments),
        key=lambda c: c.created_at,
        reverse=True,
    )

    if profile:
        profile.last_seen_comments_at = timezone.now()
        profile.save(update_fields=['last_seen_comments_at'])

    return render(request, 'trips/notifications.html', {'recent_comments': recent_comments})


@login_required
def album(request):
    diaries = TravelDiary.objects.prefetch_related('photos').select_related('family', 'place').exclude(photos__isnull=True).distinct()

    family_filter = request.GET.get('family')
    place_filter = request.GET.get('place')
    if family_filter:
        diaries = diaries.filter(family_id=family_filter)
    if place_filter:
        diaries = diaries.filter(place_id=place_filter)

    photos = []
    for diary in diaries.order_by('-date'):
        for photo in diary.photos.all():
            photos.append({'photo': photo, 'diary': diary})

    context = {'photos': photos, 'places': Place.objects.all()}
    return render(request, 'trips/album.html', context)


@login_required
def poll_list(request):
    polls = Poll.objects.all()
    context = {'polls': polls, 'is_admin_user': is_admin_user(request.user)}
    return render(request, 'trips/poll_list.html', context)


@login_required
def poll_create(request):
    if not is_admin_user(request.user):
        raise PermissionDenied('투표 생성은 관리자만 가능합니다.')
    if request.method == 'POST':
        form = PollForm(request.POST)
        if form.is_valid():
            poll = form.save(commit=False)
            poll.created_by = request.user
            poll.save()
            for order, label in enumerate(form.cleaned_data['options_text']):
                PollOption.objects.create(poll=poll, label=label, order=order)
            messages.success(request, '투표가 생성되었습니다.')
            return redirect('poll_detail', pk=poll.pk)
    else:
        form = PollForm()
    return render(request, 'trips/poll_form.html', {'form': form})


@login_required
def poll_detail(request, pk):
    poll = get_object_or_404(Poll, pk=pk)
    options = list(poll.options.all())
    max_rank = len(options)

    if request.method == 'POST':
        if not poll.is_active:
            raise PermissionDenied('마감된 투표입니다.')
        selected_ranks = {}
        for option in options:
            rank_str = request.POST.get(f'rank_{option.pk}', '0')
            rank = int(rank_str) if rank_str.isdigit() else 0
            if rank > 0:
                selected_ranks[option.pk] = rank

        ranks_used = list(selected_ranks.values())
        if not ranks_used:
            messages.error(request, '최소 1개 이상 순위를 선택해 주세요.')
        elif len(ranks_used) != len(set(ranks_used)):
            messages.error(request, '순위는 중복 없이 선택해 주세요.')
        else:
            PollVote.objects.filter(poll=poll, user=request.user).delete()
            PollVote.objects.bulk_create([
                PollVote(poll=poll, option_id=option_pk, user=request.user, rank=rank)
                for option_pk, rank in selected_ranks.items()
            ])
            messages.success(request, '투표가 저장되었습니다.')
            return redirect('poll_detail', pk=poll.pk)

    my_votes = {v.option_id: v.rank for v in PollVote.objects.filter(poll=poll, user=request.user)}
    results = [
        {
            'option': option,
            'rank_counts': [option.rank_count(r) for r in range(1, max_rank + 1)],
            'total': option.votes.count(),
        }
        for option in options
    ]

    context = {
        'poll': poll,
        'options': options,
        'my_votes': my_votes,
        'max_rank': max_rank,
        'rank_range': range(1, max_rank + 1),
        'results': results,
        'voter_count': poll.voter_count,
        'is_admin_user': is_admin_user(request.user),
    }
    return render(request, 'trips/poll_detail.html', context)


@login_required
def poll_close(request, pk):
    if not is_admin_user(request.user):
        raise PermissionDenied('투표 마감/재개는 관리자만 가능합니다.')
    poll = get_object_or_404(Poll, pk=pk)
    if request.method == 'POST':
        poll.is_active = not poll.is_active
        poll.save()
        messages.success(request, '투표 상태가 변경되었습니다.')
    return redirect('poll_detail', pk=poll.pk)
