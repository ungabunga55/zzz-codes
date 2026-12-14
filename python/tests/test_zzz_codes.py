import io
import json
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import zzz_codes
from zzz_codes.__main__ import main

FIXTURE = json.loads((Path(__file__).parent / "fixture.json").read_text(encoding="utf-8"))


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def fake_urlopen(body=FIXTURE):
    calls = []

    def opener(request, timeout=None):
        calls.append(request)
        return FakeResponse(json.dumps(body).encode())

    opener.calls = calls
    return opener


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.data = zzz_codes.parse(FIXTURE)

    def test_counts_and_fields(self):
        self.assertEqual(len(self.data.active), len(FIXTURE["codes"]))
        self.assertEqual(len(self.data.expired), len(FIXTURE["expired"]))
        self.assertEqual(self.data.total_polychromes, FIXTURE["total_polychromes"])
        self.assertIsNotNone(self.data.updated_at)
        first, raw = self.data.active[0], FIXTURE["codes"][0]
        self.assertEqual(first.code, raw["code"])
        self.assertEqual(first.discovered_date, raw["discovered_date"])
        self.assertEqual(first.redeem_url, f"https://zenless.hoyoverse.com/redemption?code={raw['code']}")
        self.assertEqual(sum(c.polychromes for c in self.data.active), FIXTURE["total_polychromes"])
        for c in self.data.active:
            self.assertNotRegex(c.rewards, r",\s*×")

    def test_regions_and_verified(self):
        limited = [c for c in self.data.active if c.regions]
        self.assertEqual(len(limited), len([c for c in FIXTURE["codes"] if c.get("regions")]))
        verified = [c for c in self.data.active if c.verified]
        self.assertEqual(len(verified), len([c for c in FIXTURE["codes"] if c.get("verified")]))
        for c in limited:
            self.assertTrue(c.works_on(c.regions[0]))
            self.assertFalse(c.works_on("Nowhere"))

    def test_expired_null_dates(self):
        self.assertEqual(
            len([c for c in self.data.expired if c.expired_date is None]),
            len([c for c in FIXTURE["expired"] if not c["expired_date"]]),
        )

    def test_bad_answer(self):
        with self.assertRaises(ValueError):
            zzz_codes.parse({"nope": 1})
        self.assertEqual(zzz_codes.redeem_url("A B"), "https://zenless.hoyoverse.com/redemption?code=A%20B")


class FetchTests(unittest.TestCase):
    def setUp(self):
        zzz_codes.clear_cache()

    def test_cache_and_max_age(self):
        opener = fake_urlopen()
        with mock.patch("urllib.request.urlopen", opener):
            zzz_codes.get_codes()
            zzz_codes.get_codes()
            self.assertEqual(len(opener.calls), 1)
            zzz_codes.get_codes(max_age=0)
            self.assertEqual(len(opener.calls), 2)
        self.assertEqual(opener.calls[0].full_url, zzz_codes.API_URL)
        self.assertIn("zzz-codes-python", opener.calls[0].get_header("User-agent"))

    def test_region_filter(self):
        with mock.patch("urllib.request.urlopen", fake_urlopen()):
            everything = zzz_codes.get_active_codes()
            europe = zzz_codes.get_active_codes("Europe")
            elsewhere = [c for c in everything if c.regions and "Europe" not in c.regions]
            self.assertEqual(len(europe), len(everything) - len(elsewhere))
            self.assertEqual(len(zzz_codes.get_expired_codes()), len(FIXTURE["expired"]))

    def test_cli(self):
        with mock.patch("urllib.request.urlopen", fake_urlopen()):
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main([]), 0)
            self.assertIn(FIXTURE["codes"][0]["code"], out.getvalue())
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(main(["--json", "--expired"]), 0)
            self.assertEqual(len(json.loads(out.getvalue())), len(FIXTURE["expired"]))

    @unittest.skipUnless(os.environ.get("ZZZ_CODES_LIVE"), "set ZZZ_CODES_LIVE=1 to call the real API")
    def test_live(self):
        data = zzz_codes.get_codes(max_age=0)
        self.assertGreater(len(data.expired), 50)


if __name__ == "__main__":
    unittest.main()
