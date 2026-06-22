import re
import urllib.request
from urllib.error import URLError
from urllib.parse import quote, unquote, urlparse

ALLOWED_HOSTS = ('google.com', 'goo.gl', 'google.co.kr', 'maps.app.goo.gl')

_PLACE_NAME_RE = re.compile(r'/maps/place/([^/@]+)')
_PRECISE_COORD_RE = re.compile(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)')
_AT_COORD_RE = re.compile(r'@(-?\d+\.\d+),(-?\d+\.\d+)')


def _is_allowed_host(url):
    host = urlparse(url).netloc.lower()
    return any(host == h or host.endswith('.' + h) for h in ALLOWED_HOSTS)


def resolve_google_maps_link(url, timeout=6):
    """구글맵 공유 링크(예: maps.app.goo.gl/... 또는 google.com/maps/place/...)를 풀어서
    장소명과 지도 임베드용 src를 추출한다. 실패하면 (None, None)을 돌려준다."""
    if not url or not _is_allowed_host(url):
        return None, None

    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=timeout)
        final_url = resp.geturl()
    except (URLError, OSError, ValueError):
        return None, None

    name = None
    name_match = _PLACE_NAME_RE.search(final_url)
    if name_match:
        name = unquote(name_match.group(1)).replace('+', ' ')

    coord_match = _PRECISE_COORD_RE.search(final_url) or _AT_COORD_RE.search(final_url)
    embed_src = None
    if coord_match:
        lat, lng = coord_match.group(1), coord_match.group(2)
        embed_src = f'https://maps.google.com/maps?q={lat},{lng}&z=16&output=embed'
    elif name:
        embed_src = f'https://maps.google.com/maps?q={quote(name)}&output=embed'

    return name, embed_src
