from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import FormView

from core.utils import paginate
from .centrifugo import connection_token
from .forms import AnswerForm, AnswerLikeForm, CorrectAnswerForm, QuestionForm, QuestionLikeForm, SearchForm
from .models import ANSWERS_PER_PAGE, Answer, Question, Tag


def questions_list(request, template, questions, context=None):
    context = context or {}
    context["page"] = paginate(questions, request)
    return render(request, template, context)


def index(request):
    return questions_list(request, "questions/index.html", Question.objects.new(request.user))


def hot(request):
    return questions_list(request, "questions/hot.html", Question.objects.hot(request.user))


def tag(request, tag_name):
    tag = get_object_or_404(Tag, name=tag_name)
    return questions_list(request, "questions/tag.html", Question.objects.by_tag(tag, request.user), {"tag": tag})


def question_context(request, question_id, form):
    question = get_object_or_404(Question.objects.with_related(request.user), id=question_id)
    page = paginate(Answer.objects.for_question(question, request.user), request, per_page=ANSWERS_PER_PAGE)
    centrifugo = {"url": settings.CENTRIFUGO_WS_URL, "token": connection_token(request.user)}
    return {"question": question, "page": page, "form": form, "centrifugo": centrifugo}


def question(request, question_id):
    return render(request, "questions/question.html", question_context(request, question_id, AnswerForm()))


class AnswerCreateView(LoginRequiredMixin, FormView):
    form_class = AnswerForm
    template_name = "questions/question.html"

    def get(self, request, question_id):
        return redirect("question", question_id)

    def get_context_data(self, **kwargs):
        return question_context(self.request, self.kwargs["question_id"], kwargs["form"])

    def form_valid(self, form):
        question = get_object_or_404(Question, id=self.kwargs["question_id"])
        return redirect(form.save(self.request.user, question))


def answer_card(request, answer_id):
    answer = get_object_or_404(Answer.objects.select_related("author__profile", "question"), id=answer_id)
    return render(request, "questions/answer_card.html", {"answer": answer, "question": answer.question})


def search(request):
    form = SearchForm(request.GET)
    questions = Question.objects.search(form.cleaned_data["q"]) if form.is_valid() else []
    return JsonResponse({"results": [{"title": question.title, "url": question.get_absolute_url()} for question in questions]})


@login_required
def ask(request):
    form = QuestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        return redirect(form.save(request.user))
    return render(request, "questions/ask.html", {"form": form})


# общая обработка AJAX-запросов: проверка авторизации, валидация формы, JSON в ответ
def ajax_form_response(request, form_class):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Войдите, чтобы выполнить это действие."}, status=401)
    form = form_class(request.user, request.POST)
    if not form.is_valid():
        errors = [error for field_errors in form.errors.values() for error in field_errors]
        return JsonResponse({"error": " ".join(errors)}, status=400)
    return JsonResponse(form.save())


@require_POST
def question_like(request):
    return ajax_form_response(request, QuestionLikeForm)


@require_POST
def answer_like(request):
    return ajax_form_response(request, AnswerLikeForm)


@require_POST
def correct_answer(request):
    return ajax_form_response(request, CorrectAnswerForm)