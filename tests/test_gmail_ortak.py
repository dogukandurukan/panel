# -*- coding: utf-8 -*-
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gmail_ortak as G  # noqa: E402

try:
    import requests
except ImportError:
    requests = None


class Y:
    def __init__(self, kod, govde=None):
        self.status_code, self.govde = kod, govde

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))

    def json(self):
        return self.govde


@unittest.skipIf(requests is None, "requests kurulu değil")
class Al(unittest.TestCase):
    def dene(self, yanitlar):
        with mock.patch("requests.get", side_effect=yanitlar) as g, mock.patch.object(G.time, "sleep") as u:
            try:
                return G._al("u", {}, {}), g.call_count, u.call_count
            except requests.HTTPError:
                return None, g.call_count, u.call_count

    def test_hiz_sinirinda_bekler(self):
        self.assertEqual(self.dene([Y(403), Y(429), Y(200, {"a": 1})]), ({"a": 1}, 3, 2))

    def test_kalici_hata(self):
        self.assertEqual(self.dene([Y(404)]), (None, 1, 0))
        self.assertEqual(self.dene([Y(429)] * 6), (None, 6, 5))

    def test_yarim_liste_yazilmaz(self):
        def al(url, h, par, deneme=6):
            if url.endswith("/messages"):
                return {"messages": [{"id": str(i)} for i in range(10)]}
            raise requests.HTTPError("x")
        with mock.patch.object(G, "_al", al), mock.patch.object(G, "access_token", return_value="t"):
            with self.assertRaises(RuntimeError):
                G.oku("q", 50)

    def oku(self, hatalar):
        """hatalar: {id: [istisna, ...]}, her denemede biri tüketilir."""
        def al(url, h, par, deneme=6):
            if url.endswith("/messages"):
                return {"messages": [{"id": str(i)} for i in range(10)]}
            mid = url.rsplit("/", 1)[1]
            if hatalar.get(mid):
                raise hatalar[mid].pop(0)
            return {"ts": int(mid)}
        with mock.patch.object(G, "_al", al), mock.patch.object(G, "access_token", return_value="t"), \
                mock.patch.object(G, "mail_coz", lambda x: x), mock.patch.object(G.time, "sleep"):
            return G.oku("q", 50)

    def test_eksik_mail_sonraki_turda_okunur(self):
        m, silinmis = self.oku({"3": [requests.HTTPError("429")] * 2})
        self.assertEqual(([x["ts"] for x in m], silinmis), (list(range(10)), 0))

    def test_tek_mail_bile_eksikse_yazilmaz(self):
        with self.assertRaises(RuntimeError):
            self.oku({"3": [requests.HTTPError("429")] * 3})

    def test_silinmis_mail_engellemez(self):
        m, silinmis = self.oku({"3": [requests.HTTPError("404", response=Y(404))]})
        self.assertEqual((len(m), silinmis), (9, 1))


if __name__ == "__main__":
    unittest.main()
