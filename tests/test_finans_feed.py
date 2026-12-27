# -*- coding: utf-8 -*-
"""Uydurma kişi/mağaza ve tutarlar; yerleşim gerçek fişlerin biçiminde."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import finans_feed as F  # noqa: E402
import gmail_ortak as G  # noqa: E402

GUN = 86400000
T0 = 1796000000000   # 30 Kasım 2026


def m(konu, metin, kimden, gun=0, i="a"):
    return {"id": i + str(gun), "konu": konu, "kimden": kimden, "ts": T0 + gun * GUN, "metin": metin, "ham": metin}


APPLE = "Apple <no_reply@email.apple.com>"


class Sayilar(unittest.TestCase):
    def test_bicimler(self):
        for s, b in (("1.284,00", 1284), ("1,284.00", 1284), ("49.972,03", 49972.03), ("1881", 1881),
                     ("99,9", 99.9), ("12.345", 12345), ("7.20", 7.2)):
            self.assertAlmostEqual(F.sayi(s), b)

    def test_tutarlar(self):
        self.assertEqual(F.tutarlar("+1.500,25 TL"), [(1500.25, "TRY")])
        self.assertEqual(F.tutarlar("Adet 1 250,00 TL"), [(250, "TRY")])
        self.assertEqual(F.tutarlar("-₺49,90 ve € 394.17 ve TL1.001,08"),
                         [(-49.9, "TRY"), (394.17, "EUR"), (1001.08, "TRY")])
        self.assertEqual(F.tutarlar("1881 TLX 5 Temmuz"), [])

    def test_toplam_ara_toplami_almaz(self):
        self.assertEqual(F.toplam_bul("Ara Toplam\n₺100,00\nKargo\n₺20,00\nToplam\n₺120,00"), (120, "TRY"))
        self.assertEqual(F.toplam_bul("Sipariş Tutarı\n4.000,00 TL\nGENEL TOPLAM\n2.500,00 TL"), (2500, "TRY"))
        self.assertIsNone(F.toplam_bul("Toplam kalite 5 TL indirim"))


class Fisler(unittest.TestCase):
    def test_apple(self):
        k = F.topla([m("Apple makbuzunuz.", "Fatura\n18 Aralık 2026\niCloud\niCloud+\niCloud+ with 200 GB of storage (Aylık)\n"
                       "Yenileme: 19 Ocak 2027\n₺100,00\n%20 KDV dâhildir\n₺16,67\nAra Toplam\n₺83,33\nMastercard •••• 1111\n₺100,00", APPLE)])["kayitlar"][0]
        self.assertEqual((k["ad"], k["tutar"], k["tur"], k["yenileme"], k["kat"]),
                         ("iCloud+", 100, "abonelik", "2027-01-19", "Fatura"))

    def test_apple_ad_iki_satirda(self):
        d = F.topla([m("Don't lose YouTube Premium. Update your payment method now", "", "YouTube <n@youtube.com>", -1),
                     m("Apple makbuzunuz.", "Apple Hesabı:\na@b.c\nKanal\nPremium (Aylık)\n₺50,00", APPLE)])
        self.assertEqual(d["kayitlar"][0]["ad"], "Kanal Premium")
        self.assertEqual([s["ad"] for s in d["sorunlar"]], ["YouTube Premium"])

    def test_apple_iade(self):
        k = F.topla([m("Your receipt from Apple.", "Credit note\nKanal Premium (Monthly)\n-₺50,00\nSubtotal\n-₺41,67\n"
                       "Mastercard •••• 1111 (Refund)\n-₺50,00", APPLE)])["kayitlar"][0]
        self.assertEqual((k["tur"], k["tutar"]), ("iade", 50))

    def test_stripe_tl_karsiligi(self):
        k = F.topla([m("Your receipt from Kuzey Labs Inc. #1-2", "Receipt from Kuzey Labs Inc.\n$7.20\nPaid on November 30, 2026\n"
                       "Starter (per subscription)\nTotal\n$7.20\nAmount paid\n$7.20\nCharged ₺374.01 using 1 USD = 51.9457 TRY", "x@stripe.com")])["kayitlar"][0]
        self.assertEqual((k["ad"], k["tutar"], k["pb"], k["tur"]), ("Kuzey Labs", 374.01, "TRY", "abonelik"))

    def test_doviz_doviz_kalir(self):
        k = F.topla([m("This is your receipt", "Amount paid on Oct 22, 2026\n€ 394.17", "Otel.com <a@otel.com>")])["kayitlar"][0]
        self.assertEqual((k["tutar"], k["pb"]), (394.17, "EUR"))

    def test_paytr_ve_magaza_tek_sayilir(self):
        d = F.topla([m("Ödeme Bildirimi (P123)", "https://mavibutik.com/ sitesinden yapmış olduğunuz 5.000,00 TL (Tek Çekim) ödeme işleminiz tamamlandı.", "PayTR <bilgi@paytr.com>"),
                     m("61 numaralı siparişiniz onaylandı", "Toplam\n₺5.000,00", "Mavi Butik <i@mavibutik.com>", i="b"),
                     m("İade dekontu (P123)", "İade Dekontu 1200 TL tutarındaki iadeniz https://mavibutik.com", "PayTR Muhasebe <muhasebe@paytr.com>", 9)])
        self.assertEqual([(k["ad"], k["tutar"], k.get("tur")) for k in d["kayitlar"]],
                         [("Mavibutik", 1200, "iade"), ("Mavibutik", 5000, None)])

    def test_siparis_iade_ve_kargo(self):
        d = F.topla([m("Siparişin Alındı ✔️", "83390000 numaralı siparişin için teşekkür ederiz.\nGENEL TOPLAM\n2.900,00 TL", "Adım <n@adim.com.tr>"),
                     m("Siparişin Kargoya Verildi 📦", "GENEL TOPLAM\n2.900,00 TL", "Adım <n@adim.com.tr>", 1),
                     m("Siparişinin İptal/İade İşlemi Gerçekleşti", "83390000 numaralı siparişine ait iade", "Adım <n@adim.com.tr>", 4)])
        self.assertEqual(len(d["kayitlar"]), 1)
        self.assertTrue(d["kayitlar"][0]["iadeEdildi"])

    def test_yemeksepeti_kacisli_tablo(self):
        t = G.duz_metin("Satıcı:<br>Köfteci<br>&lt;tr&gt;&lt;td&gt;1 X&lt;/td&gt;&lt;td&gt;730,00 TL&lt;/td&gt;&lt;/tr&gt;<p>Kupon</p><p>-250,00 TL</p><p>Toplam</p><p>504,99 TL</p>")
        k = F.topla([m("Siparişiniz için teşekkür ederiz!", t, "Yemeksepeti <n@y.com>")])["kayitlar"][0]
        self.assertEqual((k["ad"], k["tutar"], k["kat"]), ("Yemeksepeti · Köfteci", 504.99, "Yeme-içme"))

    def test_hgs_yalniz_gecisler(self):
        d = F.topla([m("HGS EKSTRE BİLGİLENDİRME", "16.11.2026 - 15.12.2026 tarihleri\nHGS Bakiyesi: 900,00\n13.12.2026 06:09\nGeçiş\nKÖPRÜ\n-59,00\n"
                       "23.11.2026 06:08\nOtopark\n-220,00\n12.12.2026 12:07\nBakiye\nYükleme\n+500,00\n11.12.2026 06:05\nA\nB\n-49,00",
                       "Banka <a@banka.com.tr>")])
        self.assertEqual({k["gun"]: k["tutar"] for k in d["kayitlar"]}, {"2026-12-13": 108, "2026-11-23": 220})

    def test_kart_ozeti_harcama_degil(self):
        d = F.topla([m("Ticari Kart Harcama Raporu - Aralık", "Toplam Borç Tutarı:\n+1.234,50 TL\nSon Ödeme Tarihi:\n30.12.2026",
                       "Banka Kartlar <k@banka.com.tr>")])
        self.assertEqual((d["kart"]["borc"], d["kart"]["son"], d["kayitlar"]), (1234.5, "2026-12-30", []))


class Sorunlar(unittest.TestCase):
    def test_acik_ve_cozulmus(self):
        d = F.topla([m("Fatura Sorunu", "200 GB iCloud+ ₺100/ay", APPLE, 0),
                     m("Ödeme işlemi başarısız oldu", "Netflix", "Netflix <i@account.netflix.com>", 1),
                     m("Payment failed for Plus subscription", "ChatGPT Plus", "OpenAI <n@tm.openai.com>", 2),
                     m("Ödeme bilgileriniz güncellendi", "", "Netflix <i@account.netflix.com>", 3),
                     m("Apple makbuzunuz.", "iCloud+ with 200 GB (Aylık)\n₺100,00", APPLE, 4)])
        self.assertEqual([s["ad"] for s in d["sorunlar"]], ["ChatGPT Plus"])

    def test_eski_sorun_duser(self):
        d = F.topla([m("Payment failed", "ChatGPT Plus", "OpenAI <n@o.com>", 0), m("x", "", "y@z.com", 60)])
        self.assertEqual(d["sorunlar"], [])


if __name__ == "__main__":
    unittest.main()
