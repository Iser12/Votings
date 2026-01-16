from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, JsonResponse
# Create your views here.
def profile_link(request: HttpRequest):
    return render(request=request, template_name="profile.html")

def results_link(request: HttpRequest):
    polls = [
        {
            "name": "Выбор операционной системы",
            "description": "Linux vs Windows",
            "status": "Завершено",
            "result": "Победитель",
        }
    ]

    return render(request=request,template_name="result.html",context={"polls": polls})