# -*- coding: utf-8 -*-
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import panel_feed as P
except ImportError:
    P = None


@unittest.skipIf(P is None, "pandas/yfinance kurulu değil")
class SonIyi(unittest.TestCase):
    def test_bos_bolum_eski_tarihiyle_korunur(self):
        eski = {"updated": "2026-12-26 09:00", "news": ["x"], "tr": ["t"], "bolum": {"news": "2026-12-25 14:00"}}
        r = P.son_iyiyi_koru({"updated": "2026-12-27 09:00", "news": [], "tr": ["yeni"], "gold": None}, eski)
        self.assertEqual((r["news"], r["tr"]), (["x"], ["yeni"]))
        self.assertEqual(r["bolum"], {"news": "2026-12-25 14:00", "tr": "2026-12-27 09:00"})

    def test_onceki_dosya_yok(self):
        self.assertEqual(P.son_iyiyi_koru({"updated": "z", "news": []}, None)["bolum"], {})

    def test_ekonomi_tamamlar(self):
        ek = [{"t": f"📈 Başlık{i} konusu{i}", "link": ""} for i in range(8)]
        with mock.patch.object(P, "_harmanla", return_value=ek):
            self.assertEqual(len(P.fetch_ekonomi([])), 8)
            r = P.fetch_ekonomi([{"t": "hisse haberi", "link": "l"}])
        self.assertEqual((len(r), r[0]["link"]), (8, "l"))


if __name__ == "__main__":
    unittest.main()
