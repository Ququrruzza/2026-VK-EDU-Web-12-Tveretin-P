# AskPupkin
## ДЗ 1 - статическая вёрстка
Верстка сделана на чистом HTML + Bootstrap 5.3.8. Вся статика хранится локально - без CDN

## ДЗ 2 - views, шаблоны, пагинация
Страницы отдаются через Django views, шаблоны наследуются от base.html, есть пагинация и Docker

## ДЗ 3 - база данных
Сделаны модели, админка и команда для заполнения базы тестовыми данными

## ДЗ 4 - авторизация и формы
Вход, выход, регистрация и редактирование профиля с загрузкой аватарки. Формы добавления вопроса и ответа. Лайки/дизлайки и отметка правильного ответа работают через AJAX

## ДЗ 5 - дополнительные функции
- Redis: кэш Django (DB 0), брокер Celery (DB 1), расписание celerybeat через redbeat и результаты задач (DB 2)
- Правая колонка (популярные теги за 3 месяца, лучшие пользователи за неделю) берётся из кэша. Кэш пересчитывают две периодические Celery-задачи, расписание в CELERY_BEAT_SCHEDULE в settings.py. Если кэша нет, данные берутся из БД и кладутся в кэш
- Автору вопроса приходит письмо о новом ответе (Celery-задача, SMTP-сервер maildev)
- Новые ответы появляются на странице вопроса без перезагрузки через Centrifugo. Публикация в Centrifugo идёт из Celery-задачи
- Поиск в шапке: полнотекстовый поиск PostgreSQL по заголовку и тексту вопроса (GIN-индекс по сохранённому tsvector), подсказки появляются по мере ввода с debounce 300 мс

### Как запустить
Сначала создайте файлы с переменными окружения из примера:
```
cp .env.example .env.local
cp .env.example .env.docker
```
В .env.docker поменяйте хосты сервисов на имена контейнеров:
```
DB_HOST=db
REDIS_HOST=redis
EMAIL_HOST=maildev
CENTRIFUGO_API_URL=http://centrifugo:8000/api
```
В обоих файлах задайте одинаковые SECRET_KEY, CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY и CENTRIFUGO_HTTP_API_KEY. Сгенерировать значение можно так:
```
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Через Docker:
```bash
docker compose up --build -d
docker compose exec web python manage.py fill_db 10000
docker compose exec web python manage.py createsuperuser
```

Поднимаются сервисы: web (Django), db (PostgreSQL), redis, celery (worker), celerybeat, centrifugo, maildev

После изменения Python-кода перезапустите воркер, он не подхватывает изменения сам:
```bash
docker compose restart celery celerybeat
```

Локально:
```bash
python -m venv venv
venv\Scripts\activate          (на Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py fill_db 100
python manage.py createsuperuser
python manage.py runserver
celery -A application worker -l info    (на Windows: celery -A application worker -l info --pool=solo)
celery -A application beat -l info
```
Для локального запуска нужны PostgreSQL, Redis, Centrifugo и maildev, адреса берутся из .env.local

Адреса:
- http://127.0.0.1:8000/ - сайт, http://127.0.0.1:8000/admin/ - админка
- http://127.0.0.1:1080/ - maildev, здесь видны отправленные письма
- ws://localhost:8001/connection/websocket - Centrifugo

python manage.py fill_db [ratio] : Добавляет пользователей - ratio, тегов - ratio, вопросов - ratio * 10, ответов - ratio * 100, оценок - ratio * 200. Пароль у всех созданных пользователей - password

### Роуты
- `/` - главная, список новых вопросов
- `/hot/` - популярные вопросы
- `/tag/<tag_name>/` - вопросы по тегу
- `/question/<question_id>/` - вопрос с ответами
- `/question/<question_id>/answer/` - добавление ответа (POST, форма на странице вопроса)
- `/ask/` - задать вопрос
- `/login/` - вход
- `/signup/` - регистрация
- `/logout/` - выход
- `/profile/` - настройки профиля (тут юзер залогинен)
- `/admin/` - админка

AJAX (POST, ответ в JSON):
- `/question/like/` - лайк/дизлайк вопроса, параметры question, value (1 или -1)
- `/answer/like/` - лайк/дизлайк ответа, параметры answer, value
- `/answer/correct/` - отметить правильный ответ (только автор вопроса), параметры question, answer

AJAX (GET):
- `/search/?q=...` - поисковые подсказки, ответ в JSON
- `/answer/<answer_id>/card/` - HTML карточки ответа, её подгружает страница вопроса при получении сообщения от Centrifugo

### Структура
```
.
├── Dockerfile
├── README.md
├── application
│   ├── __init__.py
│   ├── asgi.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── centrifugo
│   └── config.json
├── core
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── context_processors.py
│   ├── forms.py
│   ├── migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_avatar_upload_to.py
│   │   └── __init__.py
│   ├── models.py
│   ├── static
│   │   └── core
│   │       ├── css
│   │       │   ├── bootstrap.min.css
│   │       │   └── style.css
│   │       ├── img
│   │       │   ├── avatar-1.jpg
│   │       │   └── favicon.png
│   │       └── js
│   │           ├── bootstrap.js
│   │           └── main.js
│   ├── tasks.py
│   ├── templates
│   │   └── core
│   │       ├── avatar.html
│   │       ├── base.html
│   │       ├── form_errors.html
│   │       ├── form_field.html
│   │       ├── login.html
│   │       ├── paginator.html
│   │       ├── profile.html
│   │       └── signup.html
│   ├── tests.py
│   ├── urls.py
│   ├── utils.py
│   └── views.py
├── docker-compose.yml
├── manage.py
├── media
├── questions
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── centrifugo.py
│   ├── forms.py
│   ├── management
│   │   ├── __init__.py
│   │   └── commands
│   │       ├── __init__.py
│   │       └── fill_db.py
│   ├── migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_question_search_vector_question_question_search_idx.py
│   │   └── __init__.py
│   ├── models.py
│   ├── static
│   │   └── questions
│   │       └── js
│   │           ├── centrifuge.js
│   │           └── question.js
│   ├── tasks.py
│   ├── templates
│   │   └── questions
│   │       ├── answer_card.html
│   │       ├── ask.html
│   │       ├── hot.html
│   │       ├── index.html
│   │       ├── question.html
│   │       ├── question_card.html
│   │       ├── rating.html
│   │       └── tag.html
│   ├── tests.py
│   ├── urls.py
│   └── views.py
└── requirements.txt

22 directories, 66 files
```