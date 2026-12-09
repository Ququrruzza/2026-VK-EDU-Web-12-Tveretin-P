from django.conf import settings
from django.core.cache import cache

from .tasks import best_members, popular_tags


def sidebar(request):
    return {
        "popular_tags": cache.get_or_set("popular_tags", popular_tags, settings.SIDEBAR_CACHE_TIMEOUT),
        "best_members": cache.get_or_set("best_members", best_members, settings.SIDEBAR_CACHE_TIMEOUT),
    }