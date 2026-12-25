"""高德地图 Web 服务。"""

import logging
import threading
from functools import lru_cache

import httpx

from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo

logger = logging.getLogger(__name__)


def normalize_city(city):
    return (city or "").split("-")[-1].strip().removeprefix("中国").strip()


def _in_city(row, code):
    actual = str(row.get("adcode") or "")
    if not code:
        return True
    if len(actual) != 6:
        return False
    if code in ("110000", "120000", "310000", "500000"):
        return actual[:2] == code[:2]
    return actual[:4] == code[:4] if code.endswith("00") else actual == code


def _location(row):
    try:
        longitude, latitude = map(float, row["location"].split(","))
        if -180 <= longitude <= 180 and -90 <= latitude <= 90 and (longitude or latitude):
            return Location(longitude=longitude, latitude=latitude)
    except (KeyError, ValueError, AttributeError):
        pass
    return None


class AmapService:
    def __init__(self):
        self.key = get_settings().vite_amap_web_key
        if not self.key:
            raise ValueError("请配置高德 Web 服务 Key")

    def _get(self, path, **params):
        try:
            response = httpx.get("https://restapi.amap.com/v3/" + path,
                                 params={"key": self.key, **params}, timeout=8, trust_env=False)
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError):
            raise RuntimeError(f"高德 {path} 请求失败") from None
        if data.get("status") != "1":
            logger.warning("高德 %s 返回 %s (%s)", path, data.get("info"), data.get("infocode"))
            raise RuntimeError(f"高德 {path} 查询失败 ({data.get('infocode')})")
        return data

    @lru_cache(maxsize=256)
    def city_code(self, city):
        if city.isdigit() and len(city) == 6:
            return city
        if city:
            for district in self._get("config/district", keywords=city, subdistrict=0).get("districts", []):
                code = str(district.get("adcode", ""))
                name = district.get("name", "")
                if (name == city or name == city + "市" or city.endswith(name) and name) and code.isdigit() and len(code) == 6:
                    return code
        raise ValueError("无法确定目标城市行政区划")

    def places(self, keywords, city, citylimit=True, types=""):
        code = self.city_code(normalize_city(city)) if city else ""
        params = {"keywords": keywords, "city": code, "citylimit": str(citylimit).lower(),
                  "offset": 15, "extensions": "all"}
        if types:
            params["types"] = types
        rows = self._get("place/text", **params).get("pois", [])
        return [row for row in rows if row.get("name") and (not citylimit or _in_city(row, code))]

    def search_poi(self, keywords, city, citylimit=True):
        result = []
        for row in self.places(keywords, city, citylimit):
            location = _location(row)
            if location and row.get("id"):
                result.append(POIInfo(id=row["id"], name=row["name"], location=location,
                                      address=row.get("address") or "", type=row.get("type") or "",
                                      tel=row.get("tel") or None))
        return result

    def get_weather(self, city):
        code = self.city_code(normalize_city(city))
        forecasts = self._get("weather/weatherInfo", city=code, extensions="all").get("forecasts", [])
        return [WeatherInfo(city=city, date=day["date"], day_weather=day["dayweather"],
                            night_weather=day.get("nightweather", ""), day_temp=day.get("daytemp", ""),
                            night_temp=day.get("nighttemp", ""), wind_direction=day.get("daywind", ""),
                            wind_power=day.get("daypower", ""))
                for forecast in forecasts if _in_city(forecast, code)
                for day in forecast.get("casts", []) if day.get("date") and day.get("dayweather")]

    def _place_location(self, address, city):
        matches = [row for row in self.places(address, city) if address in row["name"]]
        for row in sorted(matches, key=lambda item: item["name"] != address):
            location = _location(row)
            if location:
                return location
        return None

    def geocode(self, address, city=None, *, attraction=False):
        city = normalize_city(city)
        code = self.city_code(city) if city else ""
        if attraction and code:
            try:
                location = self._place_location(address, city)
                if location:
                    return location
            except RuntimeError:
                logger.debug("同城 POI 查询失败，尝试地址解析")
        try:
            rows = self._get("geocode/geo", address=address, city=code).get("geocodes", [])
        except RuntimeError:
            rows = []
        for row in rows:
            location = _location(row)
            if location and _in_city(row, code) and row.get("level") not in ("省", "市", "区县"):
                return location
        if code and not attraction:
            return self._place_location(address, city)
        return None

    def get_poi_detail(self, poi_id):
        rows = self._get("place/detail", id=poi_id).get("pois", [])
        return rows[0] if rows else {}

    def plan_route(self, origin_address, destination_address, origin_city=None,
                   destination_city=None, route_type="walking"):
        mode = {"walking": "walking", "driving": "driving", "transit": "transit/integrated"}[route_type]
        start = self.geocode(origin_address, origin_city)
        end = self.geocode(destination_address, destination_city or origin_city)
        if not start or not end:
            return {}
        params = {"origin": f"{start.longitude},{start.latitude}",
                  "destination": f"{end.longitude},{end.latitude}"}
        if route_type == "transit":
            params.update(city=normalize_city(origin_city), cityd=normalize_city(destination_city or origin_city))
        route = self._get("direction/" + mode, **params).get("route", {})
        paths = route.get("transits" if route_type == "transit" else "paths", [])
        return paths[0] if paths else {}


_amap_service = None
_amap_service_lock = threading.Lock()


def get_amap_service() -> AmapService:
    global _amap_service
    with _amap_service_lock:
        if _amap_service is None:
            _amap_service = AmapService()
        return _amap_service


def reset_amap_service() -> None:
    global _amap_service
    with _amap_service_lock:
        _amap_service = None
