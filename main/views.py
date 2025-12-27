from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, JsonResponse
# Create your views here.
def profile_link(request: HttpRequest):
    return render(request=request, template_name="profile.html")