from django.utils import timezone

from .models import AccommodationComment, FlightComment, PlaceComment, RentalCarComment


def unread_comment_count(request):
    user = request.user
    if not user.is_authenticated:
        return {}

    profile = getattr(user, 'profile', None)
    since = profile.last_seen_comments_at if profile else None
    if since is None:
        since = timezone.now() - timezone.timedelta(days=1)

    count = (
        PlaceComment.objects.filter(created_at__gt=since).exclude(user=user).count()
        + AccommodationComment.objects.filter(created_at__gt=since).exclude(user=user).count()
        + RentalCarComment.objects.filter(created_at__gt=since).exclude(user=user).count()
        + FlightComment.objects.filter(created_at__gt=since).exclude(user=user).count()
    )
    return {'unread_comment_count': count}
