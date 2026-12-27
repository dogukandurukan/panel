# -*- coding: utf-8 -*-
"""Uydurma şirketler; mail kalıpları gerçek sağlayıcıların biçiminde."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import basvuru_feed as B  # noqa: E402

GUN = 86400000


def m(konu, metin, kimden="no-reply@us.greenhouse-mail.io", gun=0, ham=""):
    return {"id": "x", "konu": konu, "kimden": kimden, "ts": 1790000000000 + gun * GUN,
            "metin": metin, "ham": ham or metin}


class Coz(unittest.TestCase):
    def dene(self, mail, s, p, durum):
        r = B.coz(mail)
        self.assertIsNotNone(r)
        self.assertEqual((r["s"], r["p"], r["durum"]), (s, p, durum))

    def test_linkedin_gonderildi(self):
        self.dene(m("Ada, your application was sent to Mavi Yol",
                    "Your application was sent to Mavi Yol\nData Lead (all genders)\nMavi Yol\nBerlin\n"
                    "View similar jobs\nData Analyst\nBaşka Firma\nIstanbul",
                    "LinkedIn <jobs-noreply@linkedin.com>"),
                  "Mavi Yol", "Data Lead (all genders)", "Bekliyor")

    def test_linkedin_ret_sablonu(self):
        self.dene(m("Your application to Data Lead (All Genders) at Mavi Yol", "Your update from Mavi Yol",
                    "LinkedIn <jobs-noreply@linkedin.com>", ham="lipi=email_jobs_application_rejected_01"),
                  "Mavi Yol", "Data Lead (All Genders)", "Ret")

    def test_ats_onay(self):
        self.dene(m("Thanks for applying to Kuzey", "Dear Ada, Thanks for applying to Analytics Engineer (m/f/d) at Kuzey. "
                    "We are now reviewing your application.", "Kuzey Recruitment Team <no-reply@ashbyhq.com>"),
                  "Kuzey", "Analytics Engineer (m/f/d)", "Bekliyor")
        self.dene(m("Thank you for applying for Senior Data Engineer at Kuzey!", "We received your application."),
                  "Kuzey", "Senior Data Engineer", "Bekliyor")
        self.dene(m("Thanks for applying to Kuzey", "Kuzey\nYour application for the ML Engineer | Remote job was submitted successfully."),
                  "Kuzey", "ML Engineer | Remote", "Bekliyor")

    def test_retler(self):
        for metin in ("Due to the large number of applicants, we are unfortunately unable to get to know everyone who is interested in a role.",
                      "Thank you for your interest in the Data role. We have decided not to proceed with your candidacy at this time.",
                      "Unfortunately, we have to inform you that the position Data Engineer has been filled.",
                      "We have considered many applicants and have concluded that we are going to have to reject your application."):
            self.assertEqual(B.coz(m("Your application at Kuzey", metin))["durum"], "Ret", metin)

    def test_kosullu_ret_degil(self):
        r = B.coz(m("Thank you for applying to Kuzey", "We received your application. "
                    "If you are not selected to move forward, keep an eye on our jobs page."))
        self.assertEqual(r["durum"], "Bekliyor")

    def test_gorusme(self):
        r = B.coz(m("Your application at Kuzey", "Good news about your application. We would like to invite you to an interview next week."))
        self.assertEqual(r["durum"], "Görüşme")
        r = B.coz(m("Your application at Kuzey", "If your profile fits the role, we will invite you to an interview."))
        self.assertEqual(r["durum"], "Bekliyor")

    def test_konu_tire_ve_almanca(self):
        self.dene(m("Kuzey - Your application as ML Engineer (m/f/x)", "Thank you for your application."),
                  "Kuzey", "ML Engineer (m/f/x)", "Bekliyor")
        self.assertEqual(B.coz(m("Vielen Dank für Deine Bewerbung bei Kuzey", "Your position application"))["s"], "Kuzey")
        self.dene(m("Deine Bewerbung als Data Engineer / Your application as Data Engineer", "your application position",
                    "kuzeyli <kuzeyli-jobs@m.personio.com>"), "kuzeyli", "Data Engineer", "Bekliyor")

    def test_sirket_adi_temizligi(self):
        for ham, b in (("Kuzey / Deine Bewerbung bei Kuzey", "Kuzey"), ("Kuzey * Vielen Dank für deine Bewerbung bei Kuzey", "Kuzey"),
                       ("Kuzey - Personio", "Kuzey"), ("Kuzey (NASDAQ: KZY)", "Kuzey"), ("Ada Yılmaz - kuzey.blue Global", "kuzey.blue Global"),
                       ("Emine – The Company", "Emine – The Company"), ("* Kuzey Analytics *", "Kuzey Analytics")):
            self.assertEqual(B._sirket_temiz(ham), b)

    def test_basvuru_olmayanlar(self):
        for konu, metin, kim in (
                ("Reminder: Complete your application to Kuzey", "it will not be submitted until you finalize it", "noreply@join.com"),
                ("Thanks for applying to Kulüp", "Our community is small. Your application is in review.", "Kulüp <notify@kulup.com>"),
                ("123 Nolu Çözüm Merkezi Başvurunuz Hakkında", "Başvuru formunuz", "x@belediye.gov.tr"),
                ("Kart başvurunuz alındı", "Başvurunuz değerlendiriliyor", "Banka <a@banka.com>"),
                ("Thank you for your application to Kuzey", "your application for Taraf Beyan Formu", "no-reply@hire.lever.co")):
            self.assertIsNone(B.coz(m(konu, metin, kim)), konu)


class Birlestir(unittest.TestCase):
    def o(self, s, p, durum, gun):
        return {"s": s, "p": p, "durum": durum, "gun": f"G{gun}", "ts": gun * GUN}

    def test_ayni_basvuru_tek_satir(self):
        r = B.birlestir([self.o("Kuzey", "Data Lead (all genders)", "Bekliyor", 1),
                         self.o("Kuzey GmbH", "", "Bekliyor", 1),
                         self.o("Kuzey", "Data Lead (All Genders)", "Ret", 20)])
        self.assertEqual(len(r), 1)
        self.assertEqual((r[0]["durum"], r[0]["gun"], r[0]["guncel"]), ("Ret", "G1", "G20"))

    def test_iki_rol_iki_basvuru(self):
        r = B.birlestir([self.o("Kuzey", "Data Lead", "Bekliyor", 1), self.o("Kuzey", "ML Engineer", "Bekliyor", 2),
                         self.o("Kuzey", "ML Engineer", "Ret", 9)])
        self.assertEqual({b["p"]: b["durum"] for b in r}, {"Data Lead": "Bekliyor", "ML Engineer": "Ret"})

    def test_yeniden_basvuru(self):
        r = B.birlestir([self.o("Kuzey", "Data Lead", "Ret", 1), self.o("Kuzey", "Data Lead", "Bekliyor", 60)])
        self.assertEqual([b["durum"] for b in r], ["Bekliyor", "Ret"])

    def test_sirket_benzerligi(self):
        self.assertTrue(B._ayni_sirket(B.sirket_anahtar("Emine Sleep"), B.sirket_anahtar("Emine")))
        self.assertFalse(B._ayni_sirket(B.sirket_anahtar("Star"), B.sirket_anahtar("Starling")))


if __name__ == "__main__":
    unittest.main()
