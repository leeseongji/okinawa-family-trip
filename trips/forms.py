from django import forms

from .models import (
    Accommodation,
    AccommodationComment,
    FlightComment,
    FlightOption,
    Place,
    PlaceComment,
    Poll,
    RentalCarComment,
    RentalCarOption,
    Schedule,
    TravelDiary,
)

COMMENT_WIDGET = forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': '댓글을 입력하세요'})


class PlaceCommentForm(forms.ModelForm):
    class Meta:
        model = PlaceComment
        fields = ['content']
        widgets = {'content': COMMENT_WIDGET}
        labels = {'content': ''}


class AccommodationCommentForm(forms.ModelForm):
    class Meta:
        model = AccommodationComment
        fields = ['content']
        widgets = {'content': COMMENT_WIDGET}
        labels = {'content': ''}


class RentalCarCommentForm(forms.ModelForm):
    class Meta:
        model = RentalCarComment
        fields = ['content']
        widgets = {'content': COMMENT_WIDGET}
        labels = {'content': ''}


MAP_LINK_WIDGET = forms.URLInput(attrs={
    'class': 'form-control',
    'placeholder': '구글맵에서 공유한 링크를 붙여넣으세요 (예: https://maps.app.goo.gl/...)',
})

MAP_EMBED_WIDGET = forms.Textarea(attrs={
    'class': 'form-control',
    'rows': 3,
    'placeholder': '자동 인식이 안 될 때만: 구글맵에서 공유 → 지도 퍼가기를 누르고 나온 <iframe ...></iframe> 코드를 붙여넣으세요.',
})


def validate_map_embed_html(value):
    if value and ('<iframe' not in value or 'google.com/maps' not in value):
        raise forms.ValidationError('구글맵 "지도 퍼가기"에서 복사한 <iframe> 코드를 붙여넣어 주세요.')


class PlaceForm(forms.ModelForm):
    map_link = forms.URLField(required=False, widget=MAP_LINK_WIDGET, label='구글맵 공유 링크')
    map_embed_html = forms.CharField(
        required=False, widget=MAP_EMBED_WIDGET, label='구글맵 퍼가기 코드 (수동)',
        validators=[validate_map_embed_html],
    )

    class Meta:
        model = Place
        fields = [
            'name', 'image', 'map_link', 'map_embed_html', 'description', 'category', 'area',
            'child_friendly_level', 'stroller_available', 'rainy_day_available',
            'expected_time', 'travel_burden', 'recommended_age',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '장소 이름 (링크를 넣으면 자동으로 채워집니다)'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'area': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '간단한 소개 (선택)'}),
            'child_friendly_level': forms.Select(attrs={'class': 'form-select'}),
            'expected_time': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '예: 2~3시간'}),
            'travel_burden': forms.Select(attrs={'class': 'form-select'}),
            'recommended_age': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'stroller_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'rainy_day_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class AccommodationForm(forms.ModelForm):
    map_link = forms.URLField(required=False, widget=MAP_LINK_WIDGET, label='구글맵 공유 링크')
    map_embed_html = forms.CharField(
        required=False, widget=MAP_EMBED_WIDGET, label='구글맵 퍼가기 코드 (수동)',
        validators=[validate_map_embed_html],
    )

    class Meta:
        model = Accommodation
        fields = [
            'name', 'image', 'map_link', 'map_embed_html', 'area', 'address', 'accommodation_type', 'room_count',
            'has_pool', 'has_breakfast', 'has_parking', 'has_laundry',
            'convenience_store_nearby', 'hospital_nearby', 'beach_access',
            'child_bed_available', 'price_per_night', 'total_price', 'booking_url',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '숙소 이름 (링크를 넣으면 자동으로 채워집니다)'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'area': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '주소 (선택, 참고용)'}),
            'accommodation_type': forms.TextInput(attrs={'class': 'form-control'}),
            'room_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'price_per_night': forms.NumberInput(attrs={'class': 'form-control'}),
            'total_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'booking_url': forms.URLInput(attrs={'class': 'form-control'}),
            'has_pool': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'has_breakfast': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'has_parking': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'has_laundry': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'convenience_store_nearby': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hospital_nearby': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'beach_access': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'child_bed_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class RentalCarOptionForm(forms.ModelForm):
    class Meta:
        model = RentalCarOption
        fields = [
            'company_name', 'car_type', 'car_count', 'passenger_capacity',
            'child_seat_count', 'junior_seat_count', 'pickup_location',
            'return_location', 'insurance_included', 'etc_included',
            'fuel_policy', 'total_price', 'booking_url',
        ]
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'car_type': forms.TextInput(attrs={'class': 'form-control'}),
            'car_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'passenger_capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'child_seat_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'junior_seat_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'pickup_location': forms.TextInput(attrs={'class': 'form-control'}),
            'return_location': forms.TextInput(attrs={'class': 'form-control'}),
            'fuel_policy': forms.TextInput(attrs={'class': 'form-control'}),
            'total_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'booking_url': forms.URLInput(attrs={'class': 'form-control'}),
            'insurance_included': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'etc_included': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['date', 'time', 'title', 'place', 'memo', 'child_note', 'rainy_day_backup']
        widgets = {
            'date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date',
                'min': '2026-09-11', 'max': '2026-09-14',
            }),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'place': forms.Select(attrs={'class': 'form-select'}),
            'memo': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'child_note': forms.TextInput(attrs={'class': 'form-control'}),
            'rainy_day_backup': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class PollForm(forms.ModelForm):
    options_text = forms.CharField(
        label='선택지',
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 5,
            'placeholder': '한 줄에 하나씩 선택지를 입력하세요.\n예)\n함께 타고 가기\n각자 가기 (마일리지 사용)',
        }),
        help_text='가족들이 1순위, 2순위... 순서를 정해서 투표합니다.',
    )

    class Meta:
        model = Poll
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '예: 항공편 - 같이 탈까요, 각자 탈까요?'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': '투표 설명 (선택)'}),
        }

    def clean_options_text(self):
        lines = [line.strip() for line in self.cleaned_data['options_text'].splitlines() if line.strip()]
        if len(lines) < 2:
            raise forms.ValidationError('선택지는 2개 이상 입력해 주세요.')
        return lines


class FlightOptionForm(forms.ModelForm):
    class Meta:
        model = FlightOption
        fields = [
            'airline', 'depart_time', 'arrive_time', 'duration',
            'return_airline', 'return_depart_time', 'return_arrive_time', 'return_duration',
            'price', 'booking_url',
        ]
        widgets = {
            'airline': forms.TextInput(attrs={'class': 'form-control'}),
            'depart_time': forms.TextInput(attrs={'class': 'form-control'}),
            'arrive_time': forms.TextInput(attrs={'class': 'form-control'}),
            'duration': forms.TextInput(attrs={'class': 'form-control'}),
            'return_airline': forms.TextInput(attrs={'class': 'form-control'}),
            'return_depart_time': forms.TextInput(attrs={'class': 'form-control'}),
            'return_arrive_time': forms.TextInput(attrs={'class': 'form-control'}),
            'return_duration': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'booking_url': forms.URLInput(attrs={'class': 'form-control'}),
        }


class FlightCommentForm(forms.ModelForm):
    class Meta:
        model = FlightComment
        fields = ['content']
        widgets = {'content': COMMENT_WIDGET}
        labels = {'content': ''}


class TravelDiaryForm(forms.ModelForm):
    class Meta:
        model = TravelDiary
        fields = ['title', 'date', 'family', 'place', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'family': forms.Select(attrs={'class': 'form-select'}),
            'place': forms.Select(attrs={'class': 'form-select'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
        }

