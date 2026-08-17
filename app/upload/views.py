from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.db import connection
from core.settings import DEBUG

try:
    from core.celery import app as celery_app
    CELERY_AVAILABLE = True
except Exception:
    CELERY_AVAILABLE = False
    celery_app = None


def check_celery_status():
    if not CELERY_AVAILABLE or celery_app is None:
        return False, "Celery not configured"
    try:
        inspector = celery_app.control.inspect()
        stats = inspector.stats()
        if stats:
            return True, f"Connected ({len(stats)} worker(s))"
        return False, "No workers available"
    except Exception as e:
        return False, f"Error: {str(e)}"


def image_upload(request):
    db_backend = connection.vendor
    db_name = connection.settings_dict['NAME']
    debug = True if DEBUG else False
    celery_ok, celery_msg = check_celery_status()
    context = {
        "debug": debug,
        "db_name": db_name,
        "db_backend": db_backend,
        "celery_ok": celery_ok,
        "celery_msg": celery_msg,
    }
    image_file = request.FILES.get("image_file")
    if request.method == "POST" and image_file:
        fs = FileSystemStorage()
        filename = fs.save(image_file.name, image_file)
        image_url = fs.url(filename)
        if image_url:
            context["image_url"] = image_url
    return render(request, "upload.html", context)
