from django.http import HttpRequest
from django.shortcuts import render, redirect

from .models import Poll, PollOption


def edit_poll(request: HttpRequest):
    """Старая учебная форма создания Poll (оставил как было, но без лишнего)."""
    if request.method == "POST":
        title = (request.POST.get("title") or "").strip()
        description = (request.POST.get("description") or "").strip()
        poll_type = (request.POST.get("poll_type") or "").strip()
        start_date = request.POST.get("start_date") or None
        end_date = request.POST.get("end_date") or None
        options = request.POST.getlist("options[]")

        poll = Poll.objects.create(
            title=title,
            description=description,
            poll_type=poll_type,
            start_date=start_date,
            end_date=end_date,
        )

        for option in options:
            option = (option or "").strip()
            if option:
                PollOption.objects.create(poll=poll, text=option)

        return redirect("edit_poll")

    return render(request, "edit_poll.html")


def results_link(request: HttpRequest):
    """Демо-страница результатов (как в исходнике)."""
    polls = [
        {
            "name": "Выбор операционной системы",
            "description": "Linux vs Windows",
            "status": "Завершено",
            "result": "Победитель",
        }
    ]
    return render(request, "result.html", {"polls": polls})
