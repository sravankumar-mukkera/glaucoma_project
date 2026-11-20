from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from glaucoma_detection.views import detect_glaucoma

@login_required
def upload_image(request):
    if request.method == 'POST':
        return detect_glaucoma(request)

    return render(request, 'upload.html')
