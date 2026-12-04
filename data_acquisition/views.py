from django.shortcuts import render
from glaucoma_detection.views import detect_glaucoma


def upload_image(request):
    if request.method == 'POST':
        return detect_glaucoma(request)

    return render(request, 'upload.html')
