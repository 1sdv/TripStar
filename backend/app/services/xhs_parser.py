"""小红书笔记数据解析，无网络依赖。"""

import math
import time
from dataclasses import dataclass


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _array(value):
    return value if isinstance(value, list) else []


def _number(value):
    raw = str(value).strip().lower().replace(",", "").rstrip("+")
    unit = raw[-1:]
    scale = {"万": 10000, "w": 10000, "k": 1000}.get(unit)
    try:
        count = float(raw[:-1] if scale else raw) * (scale or 1)
    except ValueError:
        return 0
    return count if math.isfinite(count) and count > 0 else 0


def _urls(image):
    if isinstance(image, str):
        yield image
    elif isinstance(image, dict):
        variants = _array(image.get("info_list") or image.get("infoList"))
        for variant in variants:
            if isinstance(variant, dict) and variant.get("image_scene") == "WB_DFT":
                yield variant.get("url")
        for key in ("url_default", "urlDefault", "url"):
            yield image.get(key)
        for variant in reversed(variants):
            if isinstance(variant, dict):
                yield variant.get("url")
        yield image.get("url_pre") or image.get("urlPre")


@dataclass(frozen=True)
class Note:
    title: str
    body: str
    images: tuple[str, ...]
    tags: tuple[str, ...]
    popularity: float
    published: float

    def rank(self, terms, now):
        text = " ".join((self.title, *self.tags, self.body)).casefold()
        hits = sum(term.casefold() in text for term in terms)
        age_days = (now - self.published) / 86400
        freshness = 1 / (1 + age_days / 180) if 0 < self.published <= now else 0
        return hits, freshness + self.popularity


def parse_note(item):
    card = item.get("note_card", item)
    if not isinstance(card, dict):
        card = {}
    stats = card.get("interact_info")
    if not isinstance(stats, dict):
        stats = card
    likes = _number(stats.get("liked_count"))
    saves = _number(stats.get("collected_count"))
    published = _number(card.get("time"))
    images = _array(card.get("image_list") or card.get("imageList"))
    sources = [*images, card.get("cover"), card.get("video_cover")]
    urls = (_text(url) for image in sources for url in _urls(image))
    tags = _array(card.get("tag_list") or card.get("tags"))
    return Note(
        title=_text(card.get("title")) or _text(card.get("display_title")),
        body=_text(card.get("desc")),
        images=tuple(dict.fromkeys(url for url in urls if url)),
        tags=tuple(_text(tag.get("name") if isinstance(tag, dict) else tag) for tag in tags),
        popularity=min(1, math.log10(1 + saves + likes / 4) / 5),
        published=published / 1000 if published > 1e11 else published,
    )


def ranked_items(items, keywords):
    unique = {}
    for item in _array(items):
        if not isinstance(item, dict) or item.get("model_type", "note") != "note":
            continue
        note_id = _text(item.get("id"))
        if note_id:
            unique.setdefault(note_id, item)
    terms = set(keywords.split())
    now = time.time()
    return sorted(unique.values(), key=lambda item: parse_note(item).rank(terms, now), reverse=True)
