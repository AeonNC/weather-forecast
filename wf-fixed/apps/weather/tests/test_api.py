from datetime import datetime, timedelta, timezone
from unittest import mock

import httpx
from django.core.cache import cache
from django.test import SimpleTestCase

from apps.weather.services.openmeteo import OpenMeteoService
from apps.weather.views import upcoming_hours

FULL = '/api/weather/full/?lat=12.97&lon=77.59'


def fake_open_meteo(self, url, params):
    if 'air-quality' in url:
        return {'current': {'european_aqi': 35, 'pm2_5': 10}}
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    hours = [(start + timedelta(hours=i)).strftime('%Y-%m-%dT%H:%M') for i in range(72)]
    days = [(start + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(3)]
    return {
        'utc_offset_seconds': 0,
        'current': {'temperature_2m': 24.5, 'weather_code': 0, 'is_day': 1},
        'hourly': {'time': hours, 'temperature_2m': [20] * 72},
        'daily': {
            'time': days,
            'temperature_2m_max': [30] * 3,
            'temperature_2m_min': [18] * 3,
            'sunrise': [d + 'T06:30' for d in days],
            'sunset': [d + 'T18:00' for d in days],
        },
    }


def rate_limited(self, url, params):
    request = httpx.Request('GET', url)
    raise httpx.HTTPStatusError('429', request=request, response=httpx.Response(429, request=request))


class WeatherApiTests(SimpleTestCase):
    def setUp(self):
        cache.clear()

    @mock.patch.object(OpenMeteoService, '_get', fake_open_meteo)
    def test_full_endpoint(self):
        response = self.client.get(FULL)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['current']['temp'], 24.5)
        self.assertEqual(len(data['hourly']), 24)
        self.assertEqual(data['aqi']['aqi'], 2)

    @mock.patch.object(OpenMeteoService, '_get', rate_limited)
    def test_provider_limit_is_reported(self):
        response = self.client.get(FULL)
        self.assertEqual(response.status_code, 503)
        self.assertIn('limit', response.json()['error'])

    def test_missing_coordinates(self):
        self.assertEqual(self.client.get('/api/weather/full/').status_code, 400)

    def test_health(self):
        self.assertEqual(self.client.get('/health/').json(), {'status': 'ok'})


class UpcomingHoursTests(SimpleTestCase):
    def test_starts_at_current_local_hour(self):
        hourly = [{'dt': i * 3600} for i in range(48)]
        result = upcoming_hours(hourly, tz_offset=19800, now=10 * 3600)  # local 15:30
        self.assertEqual(result[0]['dt'], 15 * 3600)
        self.assertEqual(len(result), 24)
