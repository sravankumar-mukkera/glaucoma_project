import os
import logging
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'glaucoma_project.settings')

application = get_wsgi_application()
app = application

# Automated initial setup on Vercel serverless startup
if os.environ.get('VERCEL'):
    logger = logging.getLogger(__name__)
    try:
        from django.core.management import call_command
        call_command('migrate', interactive=False)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')
        if not User.objects.filter(username='doctor_test').exists():
            User.objects.create_user('doctor_test', 'doctor@test.com', 'doctor123')
    except Exception as e:
        logger.warning(f"Vercel startup migration notice: {e}")
