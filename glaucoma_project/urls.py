from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static
from data_acquisition.views import upload_image

urlpatterns = [
    # Root opens screening page directly without requiring login
    path('', upload_image, name='home'),
    path('admin_dashboard/', lambda request: redirect('/admin/')),

    # Django built-in admin
    path('admin/', admin.site.urls),

    # Authentication & Accounts
    path('login/', include('accounts.urls')),

    # Dashboards & Management
    path('dashboard/', include('dashboard.urls')),
    path('panel/', include('glaucoma_detection.admin_urls')),

    # Screening & Clinical Workflow
    path('upload/', include('data_acquisition.urls')),
    path('detect/', include('glaucoma_detection.urls')),
    path('report/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
