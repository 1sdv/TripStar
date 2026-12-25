"""行程规划使用的高德 REST 查询。"""

import asyncio
import json
import logging

from .amap_service import get_amap_service

logger = logging.getLogger(__name__)


def _lookup(city, accommodation):
    service = get_amap_service()
    if accommodation is None:
        return [day.model_dump() for day in service.get_weather(city)]
    keywords = accommodation.strip() or "酒店"
    if "酒店" not in keywords:
        keywords += "酒店"
    hotels = service.places(keywords, city, types="100000")
    fields = ("name", "address", "location", "type", "adname", "biz_ext")
    return [{field: hotel[field] for field in fields if field in hotel} for hotel in hotels[:8]]


async def lookup(city: str, accommodation: str | None = None) -> str:
    label = "天气" if accommodation is None else "酒店"
    try:
        rows = await asyncio.to_thread(_lookup, city, accommodation)
        if rows:
            return json.dumps(rows, ensure_ascii=False)
    except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as error:
        logger.warning("高德 REST %s 不可用 (%s)", label, type(error).__name__)
    return f"{city}暂无已核实的{label}数据，请标注待确认，不要编造。"
