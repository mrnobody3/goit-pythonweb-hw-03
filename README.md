# FullStack Web Development — HW3

Простий веб-додаток на `http.server` з маршрутизацією, обробкою форми, збереженням повідомлень у JSON-файл та шаблонізацією Jinja2.

## Можливості

- Маршрутизація для `index.html` та `message.html`
- Обробка статичних ресурсів: `style.css`, `logo.png`
- POST-форма на `/message` зберігає повідомлення у `storage/data.json` з ключем `datetime.now()`
- Сторінка `/read` — Jinja2-шаблон зі списком усіх повідомлень
- 404 Not Found повертає `error.html`
- Сервер працює на порту **3000**

## Структура

```
.
├── main.py              # веб-сервер
├── index.html           # головна сторінка
├── message.html         # сторінка з формою
├── error.html           # сторінка 404
├── style.css            # стилі
├── logo.png             # лого
├── templates/
│   └── read.html        # Jinja2-шаблон для /read
├── storage/
│   └── data.json        # збережені повідомлення
├── requirements.txt
└── Dockerfile
```

## Запуск локально

Потрібен Python 3.10+.

```bash
pip install -r requirements.txt
python main.py
```

Сервер буде доступний на <http://localhost:3000>.

## Маршрути

| Маршрут                   | Метод    | Опис                                      |
| ------------------------- | -------- | ----------------------------------------- |
| `/` або `/index.html`     | GET      | Головна сторінка                          |
| `/message.html`           | GET      | Сторінка з формою                         |
| `/read`                   | GET      | Список усіх повідомлень (Jinja2)          |
| `/message`                | POST     | Прийом форми, запис у `storage/data.json` |
| `/style.css`, `/logo.png` | GET      | Статичні ресурси                          |
| будь-що інше              | GET/POST | `error.html` зі статусом 404              |

## Формат `storage/data.json`

```json
{
  "2022-10-29 20:20:58.020261": {
    "username": "krabaton",
    "message": "First message"
  },
  "2022-10-29 20:21:11.812177": {
    "username": "Krabat",
    "message": "Second message"
  }
}
```

## Запуск у Docker

Збірка образу:

```bash
docker build -t simple-http-server .
```

Запуск контейнера зі збереженням даних у локальному `storage/` через bind-mount volume:

```bash
docker run -p 3000:3000 -v $(pwd)/storage:/app/storage simple-http-server
```

Або з використанням іменованого volume:

```bash
docker volume create hw3-storage
docker run -p 3000:3000 -v hw3-storage:/app/storage simple-http-server
```

У `Dockerfile` директорія `/app/storage` оголошена як `VOLUME`, тож файл `data.json` зберігається поза контейнером і не втрачається при його видаленні або повторному запуску.
