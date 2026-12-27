# -*- coding: utf-8 -*-
"""
gmail_ortak.py — basvuru_feed.py ve finans_feed.py'nin ortak Gmail okuması.

Yalnızca OKUR (gmail.readonly yeter): mail göndermez, silmez, okundu yapmaz.
"""
import base64
import html as html_mod
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor

TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/gmail/v1/users/me"

SATIR_RE = re.compile(r"(?i)<\s*(?:br|/p|/div|/tr|/td|/th|/h\d|/li|/table)\b[^>]*>")
GORUNMEZ_RE = re.compile("[\u034f\u200b-\u200f\u2060\ufeff\u00ad]")


def duz_metin(ham):
    """HTML ya da düz metin -> satırları korunan sade metin.
    Önce etiket silinir, sonra unescape; bazı mailler (Yemeksepeti) düz metnin
    içine kaçışlı tablo gömdüğü için bir tur daha etiket silinir."""
    t = re.sub(r"(?is)<(script|style|head)\b.*?</\1\s*>", " ", ham or "")
    for _ in range(2):
        t = SATIR_RE.sub("\n", t)
        t = re.sub(r"<[a-zA-Z/!][^>]*>", " ", t)
        t = html_mod.unescape(t)
    t = GORUNMEZ_RE.sub("", t).replace("\xa0", " ")
    satirlar = (re.sub(r"[ \t\r\f\v]+", " ", s).strip() for s in t.split("\n"))
    return "\n".join(s for s in satirlar if s)


def _coz(data):
    try:
        return base64.urlsafe_b64decode((data or "") + "===").decode("utf-8", "ignore")
    except ValueError:
        return ""


def _govdeler(parca, tur):
    out = []
    if parca.get("mimeType") == tur and (parca.get("body") or {}).get("data"):
        out.append(_coz(parca["body"]["data"]))
    for alt in parca.get("parts") or []:
        out += _govdeler(alt, tur)
    return out


def mail_coz(m):
    """Gmail API iletisi -> {id, konu, kimden, ts, metin, ham}."""
    p = m.get("payload") or {}
    bas = {h["name"].lower(): h["value"] for h in p.get("headers", [])}
    html = "\n".join(_govdeler(p, "text/html"))
    duz = "\n".join(_govdeler(p, "text/plain"))
    # Tutar ve ret metni çoğu mailde yalnız HTML sürümünde: önce o okunur.
    metin = duz_metin(html) if html else ""
    if len(metin) < 40:
        metin = duz_metin(duz)
    return {"id": m.get("id", ""), "konu": re.sub(r"\s+", " ", bas.get("subject", "")).strip(),
            "kimden": bas.get("from", ""), "ts": int(m.get("internalDate") or 0),
            "metin": metin, "ham": html + "\n" + duz}


def access_token():
    import requests
    r = requests.post(TOKEN_URL, data={
        "client_id": os.environ["GMAIL_CLIENT_ID"],
        "client_secret": os.environ["GMAIL_CLIENT_SECRET"],
        "refresh_token": os.environ["GMAIL_REFRESH_TOKEN"],
        "grant_type": "refresh_token"}, timeout=20)
    r.raise_for_status()
    return r.json()["access_token"]


def _al(url, h, par, deneme=6):
    """GET; Gmail'in kullanıcı başına hız sınırında (403/429) ve 5xx'te
    1-2-4-8-16 sn bekleyip yeniden dener. Kalıcı hata istisna fırlatır."""
    import requests
    for i in range(deneme):
        try:
            r = requests.get(url, headers=h, params=par, timeout=25)
            if r.status_code not in (403, 429) and r.status_code < 500:
                r.raise_for_status()
                return r.json()
            hata = requests.HTTPError(f"HTTP {r.status_code}")
        except (requests.ConnectionError, requests.Timeout) as e:
            hata = e
        if i < deneme - 1:
            time.sleep(2 ** i)
    raise hata


def oku(sorgu, en_cok):
    """Sorguya uyan mailler, eskiden yeniye. Dönen: (mailler, okunamayan sayısı).
    Liste ya da kimlik hatası istisna fırlatır; çağıran eski veriyi korur."""
    import requests
    h = {"Authorization": "Bearer " + access_token()}
    idler, sayfa = [], None
    while len(idler) < en_cok:
        par = {"q": sorgu, "maxResults": min(100, en_cok - len(idler))}
        if sayfa:
            par["pageToken"] = sayfa
        d = _al(API + "/messages", h, par)
        idler += [x["id"] for x in d.get("messages") or []]
        sayfa = d.get("nextPageToken")
        if not sayfa:
            break

    def getir(mid):
        try:
            return mail_coz(_al(f"{API}/messages/{mid}", h, {"format": "full"}))
        except requests.RequestException:
            return None

    with ThreadPoolExecutor(3) as ex:
        hepsi = list(ex.map(getir, idler))
    tam = sorted((m for m in hepsi if m), key=lambda m: m["ts"])
    eksik = len(hepsi) - len(tam)
    if eksik > max(2, len(hepsi) // 20):
        # Yarım liste, tam listenin üstüne yazılmasın.
        raise RuntimeError("çok sayıda mail okunamadı")
    return tam, eksik
