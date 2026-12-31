# WeatherSense

A weather dashboard built with Django. It shows current conditions, an 8-day forecast, the next 24 hours, air quality and simple clothing and sun advice, using the free [Open-Meteo](https://open-meteo.com/) API.

[Live demo](https://weather-forecast-yve7.onrender.com). It runs on free services, so the first load can be slow, and weather data is unavailable when the provider's request limit has been reached.

## What is not working yet

- **Live WebSocket updates:** the consumer and Celery tasks are in the code, but `channels-redis` and a WebSocket server library are missing from `requirements.txt`.
- **Severe weather alerts:** Open-Meteo has no alert feed, so the alert list is always empty.
- **Push notifications:** `firebase-admin` is not installed.
- **Translations:** languages are listed in settings, but there are no translation files.

## Tech stack

Django 6, Django REST Framework, Simple JWT, httpx, SQLite, WhiteNoise, Gunicorn with Uvicorn workers.

## Run locally

Needs Python 3.12 or newer.

```bash
git clone https://github.com/AeonNC/weather-forecast.git
cd weather-forecast/wf-fixed
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then set your own SECRET_KEY and set DEBUG=True
python manage.py migrate
python manage.py runserver
```

Open http://localhost:8000.

## Tests

```bash
python manage.py test apps
```

The tests replace the Open-Meteo calls with fake responses.

## Main endpoints

| Endpoint | Returns |
|---|---|
| `/api/weather/full/?lat=&lon=` | Current, daily, next 24 hours, air quality, advice |
| `/api/weather/search/?q=` | Places matching a name |
| `/api/weather/aqi/?lat=&lon=` | Air quality |
| `/api/auth/register/`, `/api/auth/login/` | Accounts (JWT) |
| `/api/locations/` | Saved locations |
| `/health/` | Health check |
