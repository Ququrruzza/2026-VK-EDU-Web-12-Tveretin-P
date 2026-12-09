from celery import shared_task
from django.core.mail import send_mail
from django.urls import reverse

from .centrifugo import publish
from .models import Answer


@shared_task
def notify_question_author(answer_id):
    answer = Answer.objects.select_related("question__author", "author").get(id=answer_id)
    question = answer.question
    if not question.author.email:
        return
    send_mail(
        subject=f"Новый ответ на ваш вопрос: {question.title}",
        message=f"{answer.author.username} ответил на ваш вопрос \"{question.title}\":\n\n{answer.text}",
        from_email=None,
        recipient_list=[question.author.email],
    )


@shared_task
def publish_answer(answer_id):
    answer = Answer.objects.select_related("question").get(id=answer_id)
    publish(answer.question.realtime_channel(), {
        "answer_id": answer.id,
        "answers_count": answer.question.answers_count,
        "card_url": reverse("answer_card", args=[answer.id]),
    })