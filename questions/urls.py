from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("hot/", views.hot, name="hot"),
    path("tag/<str:tag_name>/", views.tag, name="tag"),
    path("question/<int:question_id>/", views.question, name="question"),
    path("question/<int:question_id>/answer/", views.AnswerCreateView.as_view(), name="answer"),
    path("answer/<int:answer_id>/card/", views.answer_card, name="answer_card"),
    path("ask/", views.ask, name="ask"),
    path("search/", views.search, name="search"),
    path("question/like/", views.question_like, name="question_like"),
    path("answer/like/", views.answer_like, name="answer_like"),
    path("answer/correct/", views.correct_answer, name="correct_answer"),
]