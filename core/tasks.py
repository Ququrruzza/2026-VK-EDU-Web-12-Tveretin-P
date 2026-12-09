from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from questions.models import Tag

from .models import Profile


def popular_tags():
    return list(Tag.objects.popular())


def best_members():
    return list(Profile.objects.best())


@shared_task
def update_popular_tags():
    cache.set("popular_tags", popular_tags(), settings.SIDEBAR_CACHE_TIMEOUT)


@shared_task
def update_best_members():
    cache.set("best_members", best_members(), settings.SIDEBAR_CACHE_TIMEOUT)