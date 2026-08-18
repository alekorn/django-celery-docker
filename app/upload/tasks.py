from celery import shared_task


@shared_task
def test_task():
    return "beat is working"
