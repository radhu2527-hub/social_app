from celery import shared_task
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


@shared_task
def delete_expired_stories():
    """
    Periodic Celery task — deletes all stories whose expires_at has passed.
    Runs every 10 minutes via CELERY_BEAT_SCHEDULE in settings.py.
    """
    from .models import Story
    expired = Story.objects.filter(expires_at__lte=timezone.now())
    count   = expired.count()
    expired.delete()
    logger.info(f'[Stories] Deleted {count} expired stories.')
    return f'Deleted {count} expired stories'
