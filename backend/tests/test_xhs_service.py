"""Offline fixtures for TripStar's note and image processing."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services import xhs_service as service
from app.services.xhs_parser import parse_note, ranked_items


def result(*notes):
    return {"data": {"items": list(notes)}}


def note(identity, **fields):
    return {"model_type": "note", "id": identity, "note_card": fields}


class NoteTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.client.search_notes.return_value = result(note("one"))
        self.client.get_note_detail.return_value = result()
        client_patch = patch.object(service, "get_xhs_client", return_value=self.client)
        model_patch = patch.object(service, "get_llm")
        client_patch.start()
        self.addCleanup(client_patch.stop)
        self.llm = model_patch.start()
        self.addCleanup(model_patch.stop)

    def test_unauthorized_before_json_decode(self):
        response = Mock(status_code=401)
        with self.assertRaises(service.XHSCookieExpiredError):
            service._note_response(response)
        response.json.assert_not_called()

    def test_filter_deduplicate_before_limit(self):
        self.client.search_notes.return_value = result(
            None, {"model_type": "ad", "id": "ad"}, note(""), note("a"), note("a"),
            note("b"), note("c"), note("d"), note("e"))
        self.client.get_note_detail.side_effect = [
            result(note(key, desc=key * 2000)) for key in "abcd"]
        text = service._collect_text(self.client, "北京", "景点")
        self.assertEqual(self.client.get_note_detail.call_count, 4)
        self.assertIn("d" * 1500, text)
        self.assertNotIn("d" * 1501, text)

    def test_preferences_before_popularity(self):
        items = [note("a", title="亲子", interact_info={"liked_count": "5万"}),
                 note("b", title="亲子", tag_list=[{"name": "徒步"}])]
        self.assertEqual(ranked_items(items, "亲子 徒步")[0]["id"], "b")

    @patch("app.services.xhs_parser.time.time", return_value=1800000000)
    def test_freshness_and_saves(self, clock):
        items = [note("old", time=1600000000), note("new", time=1800000000000),
                 note("popular", time=1800000000, interact_info={"collected_count": "1.2万+"})]
        self.assertEqual([item["id"] for item in ranked_items(items, "")],
                         ["popular", "new", "old"])

    def test_empty_body_skips_model(self):
        self.client.get_note_detail.return_value = result(note("one", desc="  "))
        self.assertIn("未在", service.search_xhs_attractions("北京", "历史"))
        self.llm.assert_not_called()

    def test_auth_error_propagates(self):
        self.client.get_note_detail.side_effect = service.XHSCookieExpiredError()
        with self.assertRaises(service.XHSCookieExpiredError):
            service.search_xhs_attractions("北京", "历史")
        self.llm.assert_not_called()

    def test_unavailable_is_distinct_from_empty(self):
        self.client.get_note_detail.side_effect = service.requests.Timeout()
        with self.assertRaises(service.XHSFetchError):
            service.search_xhs_attractions("北京", "历史")

    def test_partial_results_and_duplicate_body(self):
        self.client.search_notes.return_value = result(note("a"), note("b", desc="长城"), note("c"))
        self.client.get_note_detail.side_effect = [
            service.requests.Timeout(), result(), result(note("c", desc="长城"))]
        self.assertEqual(service._collect_text(self.client, "北京", "景点").count("长城"), 1)

    def test_image_formats(self):
        self.assertEqual(parse_note({"imageList": [None, {"urlDefault": "a"}],
                                     "video_cover": "b"}).images, ("a", "b"))
        self.assertEqual(parse_note({"image_list": ["a", "a", "b"]}).images, ("a", "b"))

    def test_photo_fallback_and_cache(self):
        bad = "https://example.org/test"
        first = "https://img.xhscdn.com/first"
        second = "https://img.xhscdn.com/second"
        self.client.search_notes.return_value = result(
            note("a", image_list=[{"info_list": [{"url": bad}, {"url": first}]}]),
            note("b", cover={"url": second}))
        image = (b"image", "image/jpeg")
        with patch.object(service, "_download_image", side_effect=[
                service.XHSImageProxyError(), image]) as download, patch.object(
                service, "_write_image_cache") as write, patch.dict(service._photo_cache, clear=True):
            self.assertEqual(service.get_xhs_photo_sync("长城"), second)
            self.assertEqual(service.get_xhs_photo_sync("长城"), second)
            self.assertEqual([call.args[0] for call in download.call_args_list], [first, second])
            write.assert_called_once_with("kw:长城", *image)
            self.client.search_notes.assert_called_once()
