import unittest
from unittest.mock import patch

import httpx

from app.services import amap_lookup, amap_service


class AmapLookupTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        settings = patch.object(amap_service, "get_settings")
        settings.start().return_value.vite_amap_web_key = "test-key"
        self.addCleanup(settings.stop)
        amap_service.reset_amap_service()
        self.addCleanup(amap_service.reset_amap_service)
        transport = patch.object(httpx, "get")
        self.get = transport.start()
        self.addCleanup(transport.stop)
        self.district = self.response(districts=[{"name": "杭州市", "adcode": "330100"}])

    @staticmethod
    def response(**data):
        return httpx.Response(200, request=httpx.Request("GET", "https://example.org"),
                              json={"status": "1", **data})

    async def test_weather_uses_adcode(self):
        self.get.side_effect = [self.district, self.response(forecasts=[
            {"adcode": "330100", "casts": [{"date": "2026-12-25", "dayweather": "晴"}]}])]
        self.assertIn("晴", await amap_lookup.lookup("中国杭州"))
        self.assertEqual(self.get.call_args_list[0].kwargs["params"]["keywords"], "杭州")
        self.assertEqual(self.get.call_args.kwargs["params"]["city"], "330100")

    async def test_hotel_filters_other_cities(self):
        self.get.side_effect = [self.district, self.response(pois=[
            {"name": "平潭酒店", "adcode": "350128"}, {"name": "杭州酒店", "adcode": "330106"}])]
        result = await amap_lookup.lookup("中国-杭州", "酒店")
        self.assertIn("杭州酒店", result)
        self.assertNotIn("平潭", result)
        self.assertEqual(self.get.call_args.kwargs["params"]["citylimit"], "true")

    async def test_geocode_falls_back_to_scoped_poi(self):
        self.get.side_effect = [self.district, self.response(status="0", info="ENGINE_RESPONSE_DATA_ERROR"),
                                self.response(pois=[{"name": "九溪烟树", "adcode": "330106",
                                                     "location": "120.11,30.2"}])]
        location = amap_service.get_amap_service().geocode("九溪烟树", "中国杭州")
        self.assertEqual(location.longitude, 120.11)

    async def test_attraction_prefers_exact_local_poi_without_geocoding(self):
        self.get.side_effect = [self.district, self.response(pois=[
            {"name": "九溪烟树", "adcode": "350128", "location": "119,25"},
            {"name": "九溪烟树停车场", "adcode": "330106", "location": "120,30"},
            {"name": "九溪烟树", "adcode": "330106", "location": "120.11,30.2"}])]
        location = amap_service.get_amap_service().geocode("九溪烟树", "中国杭州", attraction=True)
        self.assertEqual(location.longitude, 120.11)
        self.assertEqual(self.get.call_count, 2)
        self.assertTrue(self.get.call_args.args[0].endswith("/place/text"))

    async def test_missing_poi_uses_address(self):
        self.get.side_effect = [self.district, self.response(pois=[]),
                                self.response(geocodes=[{"adcode": "330106", "location": "120,30"}])]
        location = amap_service.get_amap_service().geocode("满陇桂雨", "杭州", attraction=True)
        self.assertEqual(location.latitude, 30)
        self.assertTrue(self.get.call_args.args[0].endswith("/geocode/geo"))

    async def test_unresolved_city_stops_search(self):
        self.get.return_value = self.response(districts=[])
        self.assertIn("待确认", await amap_lookup.lookup("未知", "酒店"))
        self.assertEqual(self.get.call_count, 1)
