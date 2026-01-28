# api_yatube

REST API для учебного проекта Yatube: публикации, группы и комментарии.
Доступ к API защищён токеном (DRF TokenAuthentication).

## Стек
- Python
- Django
- Django REST Framework
- DRF Token Auth
- Pytest (автотесты)

## Возможности
- Получение токена по логину/паролю
- Работа с постами: список, создание, получение по id, обновление, удаление
- Работа с группами: только чтение (список и получение по id)
- Работа с комментариями к посту: список, создание, получение по id, обновление, удаление
- Права доступа:
  - все эндпоинты (кроме получения токена) доступны только авторизованным пользователям
  - изменять/удалять посты и комментарии может только автор

## Структура проекта

```text
api-yatube/
├─ api/
│  ├─ serializers.py
│  ├─ urls.py
│  └─ views.py
├─ posts/
│  └─ models.py
├─ tests/
│  └─ ...
├─ yatube_api/
│  ├─ settings.py
│  └─ urls.py
├─ manage.py
└─ README.md
```

## Установка и запуск

### 1) Клонирование и виртуальное окружение
```bash
git clone https://github.com/azulqilin/api-yatube.git
cd api-yatube
python -m venv venv
```
Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```
### 2) Установка зависимостей
```bash
pip install -r requirements.txt
```
### 3) Миграции
```bash
python manage.py migrate
```
### 4) Создание суперпользователя
```bash
python manage.py createsuperuser
```
### 5) Запуск сервера
```bash
python manage.py runserver
```

## Эндпоинты

### Posts
- **GET** `/api/v1/posts/` — список постов
- **POST** `/api/v1/posts/` — создать пост *(author проставляется автоматически)*
- **GET** `/api/v1/posts/{id}/` — получить пост
- **PUT / PATCH** `/api/v1/posts/{id}/` — обновить пост *(только автор)*
- **DELETE** `/api/v1/posts/{id}/` — удалить пост *(только автор)*

### Groups (только чтение)
- **GET** `/api/v1/groups/` — список групп
- **GET** `/api/v1/groups/{id}/` — получить группу

### Comments (вложенные)
- **GET** `/api/v1/posts/{post_id}/comments/` — список комментариев к посту
- **POST** `/api/v1/posts/{post_id}/comments/` — создать комментарий *(author/post проставляются автоматически)*
- **GET** `/api/v1/posts/{post_id}/comments/{id}/` — получить комментарий
- **PUT / PATCH** `/api/v1/posts/{post_id}/comments/{id}/` — обновить комментарий *(только автор)*
- **DELETE** `/api/v1/posts/{post_id}/comments/{id}/` — удалить комментарий *(только автор)*

## Формат данных (пример)

### Пример ответа поста
```json
{
  "id": 1,
  "text": "Текст поста",
  "pub_date": "2026-01-15T19:02:04.658265Z",
  "author": "username",
  "image": null,
  "group": null
}
```
### Пример ответа комментария
```json
{
  "id": 1,
  "text": "Текст комментария",
  "author": "username",
  "created": "2026-01-15T22:54:02.451874Z",
  "post": 1
}
```
## Тестирование

Запуск автотестов:
```bash
pytest
```

## Автор
Алина Мильто
🔗 [GitHub](https://github.com/azulqilin)
📧 azul.qilin@gmail.com
