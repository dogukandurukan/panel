# -*- coding: utf-8 -*-
"""push_feed hatırlatma ayarları + akşam özeti — ağ gerektirmez.

    python3 -m unittest tests/test_push_hatirlatma.py -v

pywebpush/requests kurulu değilse sahte modül konur: burada hiçbir istek
atılmaz, gönderim ve gist yazımı testte yerine geçen fonksiyonlarla yakalanır.
Veriler uydurma test değerleridir (kişisel veri yok).
"""
import datetime as dt
import json
import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
for ad in ("requests", "pywebpush"):
    try:
        __import__(ad)
    except ImportError:
        m = types.ModuleType(ad)
        if ad == "pywebpush":
            m.webpush = lambda **k: None
            m.WebPushException = type("WebPushException", (Exception,), {})
        sys.modules[ad] = m

import push_feed as PF  # noqa: E402

GUN = "2026-12-02"                       # Çarşamba (JS getDay 3)


def sar(d):
    """Panel senkron biçimi: {"data":{k:{"v":"<json>","t":ms}}}"""
    return {"data": {k: {"v": json.dumps(v), "t": 1} for k, v in d.items()}}


def an(sa, dk):
    return dt.datetime(2026, 12, 2, sa, dk, tzinfo=PF.IST)


class DegerTest(unittest.TestCase):
    def test_sarmalayici_cozulur(self):
        v = sar({"d:yok:" + GUN: {"3": {"a": "ok"}}})
        self.assertEqual(PF.deger(v, "d:yok:" + GUN), {"3": {"a": "ok"}})
        self.assertTrue(PF.cevaplanmis(v, GUN, 3))
        self.assertFalse(PF.cevaplanmis(v, GUN, 4))

    def test_duz_deger_de_okunur(self):
        v = {"data": {"d:sched:" + GUN: {"5": True}}}
        self.assertTrue(PF.cevaplanmis(v, GUN, 5))

    def test_oneri_sarmalayicidan(self):
        import time
        v = sar({"d:oneri": {"t": time.time() * 1000, "list": [{"bas": "Su iç"}]}})
        self.assertEqual(PF.oneri_satiri(v), "Su iç")


class AyarTest(unittest.TestCase):
    def test_varsayilan_eski_davranis(self):
        a = PF.ayar_normal(None)
        self.assertEqual(a, PF.AYAR_VARSAYILAN)
        self.assertFalse(PF.sessizde(a, 3 * 60))
        self.assertIsNone(PF.engel(a, 600, ["x"] * 50, "y"))

    def test_bozuk_deger_kirpilir(self):
        a = PF.ayar_normal({"antOnceDk": "999", "aksam": "19:13", "ust": -4,
                            "sessizBas": "25:00", "sessizSon": "07:00"})
        self.assertEqual(a["antOnceDk"], 120)
        self.assertEqual(a["aksam"], "")
        self.assertEqual(a["ust"], 0)
        self.assertEqual(a["sessizBas"], "")

    def test_ayar_once_senkrondan(self):
        push = {"ayar": {"aksam": "20:00"}}
        v = sar({"d:hatAyar": {"aksam": "22:00"}})
        self.assertEqual(PF.ayar_oku(push, v)["aksam"], "22:00")
        self.assertEqual(PF.ayar_oku(push, {})["aksam"], "20:00")

    def test_sessiz_gece_yarisini_asar(self):
        a = PF.ayar_normal({"sessizBas": "23:00", "sessizSon": "07:30"})
        self.assertTrue(PF.sessizde(a, 23 * 60))
        self.assertTrue(PF.sessizde(a, 2 * 60))
        self.assertFalse(PF.sessizde(a, 7 * 60 + 30))
        self.assertFalse(PF.sessizde(a, 22 * 60 + 59))

    def test_sessiz_gun_ici(self):
        a = PF.ayar_normal({"sessizBas": "13:00", "sessizSon": "14:00"})
        self.assertTrue(PF.sessizde(a, 13 * 60 + 30))
        self.assertFalse(PF.sessizde(a, 14 * 60))

    def test_ust_sinir_ve_tekrar(self):
        a = PF.ayar_normal({"ust": 2})
        self.assertIsNone(PF.engel(a, 600, ["a"], "b"))
        self.assertIn("üst sınır", PF.engel(a, 600, ["a", "b"], "c"))
        self.assertIn("zaten", PF.engel(a, 600, ["a"], "a"))

    def test_gunluk_kayit_baska_gun_bos(self):
        push = {"gonderim": {"tarih": "2026-12-01", "liste": ["a", "b"]}}
        self.assertEqual(PF.gunluk_kayit(push, GUN), [])
        push["gonderim"]["tarih"] = GUN
        self.assertEqual(PF.gunluk_kayit(push, GUN), ["a", "b"])


class EksikTest(unittest.TestCase):
    OZ = {"tarih": GUN, "ogun": [["Kahvaltı", 540, "yedi"], ["Öğle", 780, ""],
                                 ["Ara", 960, "atla"], ["Akşam", 1170, ""],
                                 ["Gece", 1350, ""]],
          "su": [1500, 3000], "ant": {"plan": 1, "bitti": 0, "atla": 0}}

    def test_kayitli_ogun_listelenmez(self):
        s = PF.eksik_kayitlar(self.OZ, GUN, 21 * 60, True)
        self.assertEqual(s[0], "2 öğün (Öğle, Akşam)")     # Gece saati gelmedi
        self.assertNotIn("Kahvaltı", " ".join(s))
        self.assertNotIn("Ara", " ".join(s))
        self.assertIn("su 1,5 / 3 L", s)
        self.assertIn("antrenman", s)

    def test_su_kucuk_miktar(self):
        oz = {"tarih": GUN, "su": [250, 3500]}
        self.assertEqual(PF.eksik_kayitlar(oz, GUN, 21 * 60, False), ["su 0,25 / 3,5 L"])

    def test_hepsi_tamam_bos(self):
        oz = {"tarih": GUN, "ogun": [["Öğle", 780, "yedi"]], "su": [3000, 3000],
              "ant": {"plan": 1, "bitti": 1}}
        self.assertEqual(PF.eksik_kayitlar(oz, GUN, 21 * 60, True), [])

    def test_atlanan_antrenman_eksik_degil(self):
        oz = {"tarih": GUN, "ant": {"plan": 1, "atla": 1}}
        self.assertEqual(PF.eksik_kayitlar(oz, GUN, 21 * 60, True), [])

    def test_bayat_ozet(self):
        oz = dict(self.OZ, tarih="2026-12-01")
        self.assertEqual(PF.eksik_kayitlar(oz, GUN, 21 * 60, True),
                         ["bugün panelde kayıt yok", "antrenman"])
        self.assertEqual(PF.eksik_kayitlar(None, GUN, 21 * 60, False),
                         ["bugün panelde kayıt yok"])

    def test_ozet_cron(self):
        self.assertEqual(PF.ozet_hedefi("1 18 * * *"), "21:00")
        self.assertEqual(PF.ozet_hedefi("31 19 * * *"), "22:30")
        self.assertIsNone(PF.ozet_hedefi("55 17 * * *"))
        self.assertIsNone(PF.ozet_hedefi(""))
        for s in PF.OZET_SAATLERI:              # push.yml ile ayrışmasın
            sa, dk = map(int, s.split(":"))
            t = (sa * 60 + dk - 180) % 1440
            ifade = f"{t % 60 + 1} {t // 60} * * *"
            self.assertEqual(PF.ozet_hedefi(ifade), s)
            with open(os.path.join(os.path.dirname(__file__), "..", ".github",
                                   "workflows", "push.yml"), encoding="utf-8") as f:
                yml = f.read()
            self.assertIn(f"cron: '{ifade}'", yml)


class AkisTest(unittest.TestCase):
    """main() uçtan uca: gist, saat ve gönderim sahte."""

    def calistir(self, simdi, push, veri, env):
        gonderilen, yazilan = [], []
        sahte_dt = types.SimpleNamespace(
            datetime=types.SimpleNamespace(now=lambda tz=None: simdi),
            timezone=dt.timezone, timedelta=dt.timedelta)
        ortam = {"PANEL_GIST_TOKEN": "test", "VAPID_PRIVATE": "test",
                 "CRON": "", "TETIK": "", "ZORLA": "", "OZET": "", "AKSAM": ""}
        ortam.update(env)
        with mock.patch.dict(os.environ, ortam), \
             mock.patch.object(PF, "dt", sahte_dt), \
             mock.patch.object(PF, "gist_dosyalari",
                               lambda t: (json.dumps(push), json.dumps(veri))), \
             mock.patch.object(PF, "hepsine_gonder",
                               lambda g, s, k, ttl=1800: (gonderilen.append(json.loads(g)) or (1, []))), \
             mock.patch.object(PF, "gonderim_yaz",
                               lambda t, g, e: yazilan.append(e)), \
             mock.patch.object(PF.time, "sleep", lambda s: None), \
             mock.patch("builtins.print"):
            PF.main()
        return gonderilen, yazilan

    PLAN = {"3": [["08:00", "Kürek", 0, "spor"], ["18:30", "Gitar", 6, "öğrenme"]],
            "4": [["12:15", "Antrenman", 3, "spor"]]}

    def push(self, **ek):
        p = {"subs": [{"endpoint": "https://push.test/x", "keys": {}}], "plan": self.PLAN}
        p.update(ek)
        return p

    def test_ozet_ayar_saatinde_gider(self):
        veri = sar({"d:hatAyar": {"aksam": "21:00"},
                    "d:gunOzet": {"tarih": GUN, "ogun": [["Öğle", 780, ""]], "su": [3000, 3000]}})
        g, y = self.calistir(an(21, 20), self.push(), veri, {"CRON": "1 18 * * *"})
        self.assertEqual(len(g), 1)
        self.assertEqual(g[0]["body"], "1 öğün (Öğle)")
        self.assertEqual(y, ["ozet-" + GUN])

    def test_ozet_baska_saat_gitmez(self):
        veri = sar({"d:hatAyar": {"aksam": "22:00"}})
        g, _ = self.calistir(an(21, 5), self.push(), veri, {"CRON": "1 18 * * *"})
        self.assertEqual(g, [])

    def test_ozet_kapali_gitmez(self):
        g, _ = self.calistir(an(21, 5), self.push(), sar({"d:hatAyar": {"uc": 0}}), {"CRON": "1 18 * * *"})
        self.assertEqual(g, [])

    def test_uc_hatirlatma(self):
        oz = {"tarih": GUN, "ogun": [["Öğle", 780, ""]], "uc": ["para dersi"]}
        g, y = self.calistir(an(21, 0), self.push(), sar({"d:gunOzet": oz}), {"AKSAM": "1"})
        self.assertEqual([(x["title"], x["body"], x["url"]) for x in g],
                         [("Günün planı bitmedi", "Kalan: para dersi", "./index.html#uc")])
        self.assertEqual(y, ["ozet-" + GUN])
        # bitmişse, kapalıysa, bugün gittiyse ve hedefe saatler varken sessiz
        for simdi, push, v in (
                (an(21, 0), self.push(), {"d:gunOzet": dict(oz, uc=[])}),
                (an(21, 0), self.push(), {"d:gunOzet": oz, "d:hatAyar": {"uc": 0}}),
                (an(21, 0), self.push(gonderim={"tarih": GUN, "liste": y}), {"d:gunOzet": oz}),
                (an(12, 0), self.push(), {"d:gunOzet": oz})):
            self.assertEqual(self.calistir(simdi, push, sar(v), {"AKSAM": "1"})[0], [])

    def test_uc_aksam_ozetine_eklenir(self):
        v = sar({"d:hatAyar": {"aksam": "21:30"},
                 "d:gunOzet": {"tarih": GUN, "su": [3000, 3000], "uc": ["Almanca", "kültür"]}})
        g, _ = self.calistir(an(21, 30), self.push(), v, {"AKSAM": "1"})
        self.assertEqual([x["body"] for x in g], ["günün planı (Almanca, kültür)"])

    def test_uc_panel_acilmadiysa(self):
        g, _ = self.calistir(an(21, 0), self.push(), {}, {"AKSAM": "1"})
        self.assertEqual(g[0]["body"], "Kalan: Almanca, para dersi, kültür")

    def test_2027_serbest_aksam(self):
        for gun, n in (("2027-01-08", 0), ("2027-01-09", 0), ("2027-01-10", 3), ("2027-01-01", 3)):
            self.assertEqual(len(PF.uc_eksik(None, gun)), n, gun)

    def test_2027_rutin_0815_tetigi(self):
        sim = dt.datetime(2027, 1, 4, 8, 15, tzinfo=PF.IST)
        p = self.push(plan={"1": [["08:30", "Sabah rutini", 0, "rutin"], ["12:15", "Antrenman", 2, "spor"]]})
        g, _ = self.calistir(sim, p, {}, {"TETIK": "workflow_dispatch"})
        self.assertEqual([x["title"] for x in g], ["Sabah rutini"])
        self.assertEqual(self.calistir(sim.replace(hour=12, minute=0), p, {}, {"TETIK": "workflow_dispatch"})[0], [])

    def test_kalkmis_dilimin_cronu_sessiz(self):
        sim = dt.datetime(2027, 1, 4, 19, 40, tzinfo=PF.IST)
        p = self.push(plan={"1": [["20:00", "Kişisel proje", 6, "üretim"]]})
        self.assertEqual(self.calistir(sim, p, {}, {"CRON": "55 14 * * *"})[0], [])
        self.assertEqual(len(self.calistir(sim, p, {}, {"CRON": "25 16 * * *"})[0]), 1)

    def test_ozet_ikinci_kez_gitmez(self):
        veri = sar({"d:hatAyar": {"aksam": "21:00"}})
        p = self.push(gonderim={"tarih": GUN, "liste": ["ozet-" + GUN]})
        g, _ = self.calistir(an(21, 5), p, veri, {"CRON": "1 18 * * *"})
        self.assertEqual(g, [])

    def test_ozet_eksik_yoksa_gitmez(self):
        veri = sar({"d:hatAyar": {"aksam": "21:00"},
                    "d:gunOzet": {"tarih": GUN, "ogun": [["Öğle", 780, "yedi"]], "su": [3000, 3000],
                                  "ant": {"plan": 1, "bitti": 1}}})
        g, _ = self.calistir(an(21, 5), self.push(), veri, {"CRON": "1 18 * * *"})
        self.assertEqual(g, [])

    def test_ozet_sessiz_saatte_gitmez(self):
        veri = sar({"d:hatAyar": {"aksam": "22:00", "sessizBas": "22:00", "sessizSon": "08:00"}})
        g, _ = self.calistir(an(22, 3), self.push(), veri, {"CRON": "1 19 * * *"})
        self.assertEqual(g, [])

    def test_dis_tetik_once_dk(self):
        """Perşembe 12:15 antrenman, ayar 15 dk önce: 12:00 tetiği gönderir."""
        sim = dt.datetime(2026, 12, 3, 12, 0, tzinfo=PF.IST)
        veri = sar({"d:hatAyar": {"antOnceDk": 15}})
        g, y = self.calistir(sim, self.push(), veri, {"TETIK": "workflow_dispatch"})
        self.assertEqual(len(g), 1)
        self.assertIn("15 dk sonra", g[0]["body"])
        self.assertEqual(y, ["yok-2026-12-03-3"])
        # 12:15 tetiği aynı dilimi tekrar göndermez (günlükte var)
        sim2 = dt.datetime(2026, 12, 3, 12, 15, tzinfo=PF.IST)
        p = self.push(gonderim={"tarih": "2026-12-03", "liste": y})
        g2, _ = self.calistir(sim2, p, veri, {"TETIK": "workflow_dispatch"})
        self.assertEqual(g2, [])

    def test_dis_tetik_once_tetik_yoksa_saatinde(self):
        """Önce-saatinde tetik gelmediyse dilim saatinde yine gider."""
        sim = dt.datetime(2026, 12, 3, 12, 15, tzinfo=PF.IST)
        veri = sar({"d:hatAyar": {"antOnceDk": 15}})
        g, _ = self.calistir(sim, self.push(), veri, {"TETIK": "workflow_dispatch"})
        self.assertEqual(len(g), 1)
        self.assertIn("başladın mı?", g[0]["body"])

    def test_isaretli_dilim_gitmez(self):
        sim = dt.datetime(2026, 12, 3, 12, 15, tzinfo=PF.IST)
        veri = sar({"d:yok:2026-12-03": {"3": {"a": "ok"}}})
        g, _ = self.calistir(sim, self.push(), veri, {"TETIK": "workflow_dispatch"})
        self.assertEqual(g, [])

    def test_ust_sinir(self):
        sim = dt.datetime(2026, 12, 3, 12, 15, tzinfo=PF.IST)
        veri = sar({"d:hatAyar": {"ust": 1}})
        p = self.push(gonderim={"tarih": "2026-12-03", "liste": ["borsa"]})
        g, _ = self.calistir(sim, p, veri, {"TETIK": "workflow_dispatch"})
        self.assertEqual(g, [])

    def test_ayarsiz_eski_davranis(self):
        sim = dt.datetime(2026, 12, 3, 12, 15, tzinfo=PF.IST)
        g, y = self.calistir(sim, self.push(), {}, {"TETIK": "workflow_dispatch"})
        self.assertEqual(len(g), 1)
        self.assertEqual(g[0]["body"], "12:15 · başladın mı?")


if __name__ == "__main__":
    unittest.main()
