from django.contrib import admin

from .models import (
    Accommodation,
    AccommodationComment,
    AccommodationLike,
    ChecklistItem,
    DiaryPhoto,
    Expense,
    Family,
    Notice,
    Place,
    PlaceComment,
    PlaceLike,
    RentalCarComment,
    RentalCarOption,
    Schedule,
    TravelDiary,
    UserProfile,
)


@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ('name', 'adult_count', 'child_count', 'created_at')
    search_fields = ('name',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'family', 'role')
    list_filter = ('role', 'family')
    search_fields = ('user__username',)


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'area', 'child_friendly_level', 'is_selected', 'created_by', 'created_at')
    list_filter = ('category', 'area', 'child_friendly_level', 'rainy_day_available', 'is_selected')
    search_fields = ('name', 'area', 'description')


@admin.register(PlaceLike)
class PlaceLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'place', 'created_at')


@admin.register(PlaceComment)
class PlaceCommentAdmin(admin.ModelAdmin):
    list_display = ('place', 'user', 'content', 'created_at')
    search_fields = ('content',)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('day_number', 'date', 'time_label', 'title', 'place', 'rainy_day_backup')
    list_filter = ('day_number', 'rainy_day_backup')
    search_fields = ('title',)


@admin.register(Accommodation)
class AccommodationAdmin(admin.ModelAdmin):
    list_display = ('name', 'area', 'accommodation_type', 'price_per_night', 'total_price', 'created_by')
    list_filter = ('area', 'has_pool', 'has_breakfast', 'beach_access')
    search_fields = ('name', 'area', 'address')


@admin.register(AccommodationLike)
class AccommodationLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'accommodation', 'created_at')


@admin.register(AccommodationComment)
class AccommodationCommentAdmin(admin.ModelAdmin):
    list_display = ('accommodation', 'user', 'content', 'created_at')
    search_fields = ('content',)


@admin.register(RentalCarOption)
class RentalCarOptionAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'car_type', 'car_count', 'passenger_capacity', 'total_price', 'created_by')
    search_fields = ('company_name', 'car_type')


@admin.register(RentalCarComment)
class RentalCarCommentAdmin(admin.ModelAdmin):
    list_display = ('rental_car_option', 'user', 'content', 'created_at')
    search_fields = ('content',)


class DiaryPhotoInline(admin.TabularInline):
    model = DiaryPhoto
    extra = 1


@admin.register(TravelDiary)
class TravelDiaryAdmin(admin.ModelAdmin):
    list_display = ('title', 'date', 'author', 'family', 'place', 'created_at')
    list_filter = ('family', 'date')
    search_fields = ('title', 'content')
    inlines = [DiaryPhotoInline]


@admin.register(ChecklistItem)
class ChecklistItemAdmin(admin.ModelAdmin):
    list_display = ('family', 'item', 'is_checked')
    list_filter = ('family', 'is_checked')
    search_fields = ('item',)


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    search_fields = ('title', 'content')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'amount', 'payer', 'created_at')
    list_filter = ('category',)
    search_fields = ('title', 'payer')
