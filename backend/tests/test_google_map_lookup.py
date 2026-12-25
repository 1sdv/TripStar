import json
import unittest
from unittest.mock import patch

import httpx

from app.agents import trip_planner_agent as planner
from app.services.google_map_service import GoogleMapService


class GoogleLookupTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.agent = planner.MultiAgentTripPlanner.__new__(planner.MultiAgentTripPlanner)
        self.agent.map_provider = "google"
        self.service = GoogleMapService("test-key")
        self.addCleanup(self.service.close)
        provider = patch.object(planner, "get_google_map_service", return_value=self.service)
        provider.start()
        self.addCleanup(provider.stop)
        fallback = patch.object(planner, "lookup_amap", return_value="fallback")
        self.amap = fallback.start()
        self.addCleanup(fallback.stop)

    async def test_weather_uses_google_coordinates(self):
        geo = {"results": [{"geometry": {"location": {"lat": 35, "lng": 139}}}]}
        forecast = {"forecastDays": [{
            "displayDate": {"year": 2026, "month": 12, "day": 25},
            "daytimeForecast": {"weatherCondition": {"type": "CLEAR"}},
            "nighttimeForecast": {"weatherCondition": {"description": {"text": "多云"}}},
        }]}
        responses = [httpx.Response(200, json=data) for data in (geo, forecast)]
        with patch.object(self.service._client, "get", side_effect=responses) as get:
            day = json.loads(await self.agent._query_map("东京"))[0]
        self.assertEqual(day["day_weather"], "晴")
        self.assertEqual(day["night_weather"], "多云")
        self.assertEqual(get.call_args.kwargs["params"]["location.longitude"], 139)
        self.amap.assert_not_awaited()

    async def test_hotel_uses_places(self):
        place = {"id": "1", "displayName": {"text": "Tokyo Hotel"},
                 "location": {"latitude": 35, "longitude": 139}}
        response = httpx.Response(200, json={"places": [place]})
        with patch.object(self.service._client, "post", return_value=response) as post:
            hotels = json.loads(await self.agent._query_map("Tokyo", "business"))
        self.assertEqual(post.call_args.kwargs["json"]["textQuery"], "Tokyo business hotel")
        self.assertEqual(hotels[0]["name"], "Tokyo Hotel")
        self.amap.assert_not_awaited()

    async def test_empty_weather_falls_back(self):
        with patch.object(self.service, "get_weather", return_value=[]):
            self.assertEqual(await self.agent._query_map("杭州"), "fallback")
        self.amap.assert_awaited_once_with("杭州", None)

    def test_proxy_only_on_google_client(self):
        with patch("httpx.Client") as client:
            GoogleMapService("test-key", "http://localhost:7890")
        client.assert_called_once_with(timeout=15, trust_env=False, proxy="http://localhost:7890")
