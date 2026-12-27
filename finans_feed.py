# -*- coding: utf-8 -*-
"""
finans_feed.py — harcama fişlerini kullanıcının kendi maillerinden çıkarır.

Okunanlar: Apple / Stripe / PayTR / Booking fişleri, mağaza sipariş onayları,
HGS ekstresi, kredi kartı özeti (borç + son ödeme günü) ve başarısız ödeme
uyarıları. Sonuç repoya DEĞİL gizli gist'e yazılır (d:finans).

KURALLAR
 - Tutar yalnız mailde açıkça "toplam / ödenen" diye yazıyorsa alınır; tahmin yok.
 - Kart özeti harcama SAYILMAZ: içindeki alışverişlerin fişi ayrıca geliyor.
 - Döviz, mail TL karşılığını yazmıyorsa döviz olarak kalır, TL'ye katılmaz.
 - Log herkese açık: yalnız sayı basılır.
"""
import datetime as dt
import json
import re

GUN = 120
EN_COK = 400
IST = dt.timezone(dt.timedelta(hours=3))

SORGU = (
    "newer_than:{gun}d -in:chats -in:sent (from:no_reply@email.apple.com OR "
    'subject:"your receipt from" OR subject:"this is your receipt" OR '
    'from:paytr.com OR subject:"harcama raporu" OR subject:"hesap özeti" OR '
    'subject:"hgs ekstre" OR subject:"sipariş" OR subject:"siparişiniz" OR '
    'subject:"siparişin" OR subject:"thanks for your order" OR '
    'subject:"order confirmation" OR subject:"payment failed" OR '
    'subject:"payment method" OR subject:"ödeme işlemi başarısız" OR '
    'subject:"fatura sorunu" OR subject:"billing problem" OR '
    'subject:"ödeme bilgileriniz güncellendi" OR subject:"hesabı askıda")'
)

SAYI = r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?(?!\d)|\d+(?:[.,]\d{1,2})?"
PB = {"₺": "TRY", "TL": "TRY", "TRY": "TRY", "$": "USD", "US$": "USD", "USD": "USD",
      "€": "EUR", "EUR": "EUR", "£": "GBP", "GBP": "GBP"}
_PB = r"₺|TL|TRY|US\$|\$|USD|€|EUR|£|GBP"
TUTAR_RE = re.compile(
    rf"(?P<e>[-−+]\s*)?(?:(?P<p1>{_PB})\s*(?P<e2>[-−])?\s*(?P<n1>{SAYI})|(?P<n2>{SAYI})\s*(?P<p2>{_PB})(?![A-Za-z]))")


def sayi(s):
    """'1.284,00' ve '1,284.00' -> 1284.0. Son ayraç 1-2 hane ayırıyorsa ondalık."""
    s = re.sub(r"\s", "", s)
    e = re.search(r"[.,](\d{1,2})$", s)
    tam = re.sub(r"[.,]", "", s[:e.start()] if e else s)
    return float(tam + ("." + e.group(1) if e else ""))


def tutarlar(metin):
    out = []
    for e in TUTAR_RE.finditer(metin):
        eksi = (e.group("e") or "").strip() in ("-", "−") or bool(e.group("e2"))
        out.append((sayi(e.group("n1") or e.group("n2")) * (-1 if eksi else 1),
                    PB[e.group("p1") or e.group("p2")]))
    return out


TOPLAM_ETIKET = (
    r"genel toplam", r"ödenen (?:toplam )?tutar", r"ödenecek (?:toplam )?tutar",
    r"toplam tutar", r"amount paid(?: on [^\n₺$€£]{4,20})?", r"order total",
    r"total amount", r"toplam \(kdv dahil\)", r"sipariş toplamı", r"sipariş tutarı",
    r"(?:^|\n)\W*toplam", r"(?:^|\n)\W*total",
)


def toplam_bul(metin):
    """Etiketin hemen ardındaki tutar; öncelik sırası TOPLAM_ETIKET."""
    for et in TOPLAM_ETIKET:
        son = None
        for e in re.finditer(rf"(?i)(?:{et})[ \t:|*]*\n?[ \t:|*]*(?P<k>[^\n]{{0,40}})", metin):
            t = TUTAR_RE.match(e.group("k").lstrip(" |:*"))
            if t:
                son = tutarlar(t.group(0))[0]
        if son and son[0] > 0:
            return son
    return None


AYLAR = {a: i % 12 + 1 for i, a in enumerate(
    "january february march april may june july august september october november december "
    "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split())}


def tarih_coz(s):
    """'19 Ocak 2027' / '19 January 2027' / '30.12.2026' -> YYYY-AA-GG."""
    e = re.search(r"(\d{1,2})[./](\d{1,2})[./](\d{4})", s or "")
    if e:
        return f"{e.group(3)}-{int(e.group(2)):02d}-{int(e.group(1)):02d}"
    e = re.search(r"(\d{1,2})\s+([^\W\d_]+)\s+(\d{4})", s or "")
    ay = AYLAR.get(e.group(2).replace("İ", "i").lower()) if e else None
    return f"{e.group(3)}-{ay:02d}-{int(e.group(1)):02d}" if ay else ""


def _gun(ts):
    return dt.datetime.fromtimestamp(ts / 1000, IST).strftime("%Y-%m-%d")


def _gonderen(kimden):
    ad = re.sub(r"<[^>]*>", "", kimden).strip().strip('"').strip()
    if not ad or "@" in ad:
        e = re.search(r"@(?:[\w-]+\.)*?([\w-]+)\.(?:com\.tr|[a-z]+)>?$", kimden.strip(), re.I)
        ad = e.group(1).capitalize() if e else "?"
    return re.sub(r"(?i)\s+(?:inc\.?|ltd\.?|team|llc)$", "", ad)[:40]


def _kayit(m, ad, tutar, pb, **ek):
    k = {"id": m["id"], "ad": ad[:60], "tutar": round(tutar, 2), "pb": pb, "gun": _gun(m["ts"])}
    k.update({a: b for a, b in ek.items() if b})
    return k


def apple(m):
    t = m["metin"]
    iade = bool(re.search(r"(?i)credit note|alacak dekontu|\(refund\)|\(para iadesi\)|iade faturası", t))
    # Ödenen tutar kart satırının ardından gelir; yoksa en büyük tutar.
    e = re.search(r"••••\s*\d{4}[^\n₺$€]*\n?([^\n]{1,40})", t)
    hepsi = tutarlar(e.group(1)) if e else []
    hepsi = hepsi or tutarlar(t)
    if not hepsi:
        return None
    tutar, pb = max(hepsi, key=lambda x: abs(x[0]))
    if not tutar:
        return None
    e = re.search(r"([^\n|(]{2,70}?)\s*\((?:Monthly|Yearly|Annual|Weekly|Aylık|Yıllık|Haftalık)\)", t)
    ad = re.sub(r"\s+", " ", e.group(1)).strip() if e else "Apple"
    if e and " " not in ad:                # "Kanal" / "Premium (Aylık)" ayrı satırlarda
        once = t[:e.start()].rstrip().split("\n")[-1].strip(" |")
        if 1 < len(once) <= 30 and not re.search(r"\d|@|:", once) and once.lower() not in ad.lower():
            ad = once + " " + ad
    ad = re.sub(r"^(\w+) (?=\1)", "", ad)               # "iCloud iCloud+ ..." -> "iCloud+ ..."
    if ad.lower().startswith("icloud+"):
        ad = "iCloud+"
    yen = re.search(r"(?i)(?:renews|yenileme:?)\s+([^\n|₺$€]{6,24})", t)
    return _kayit(m, ad, abs(tutar), pb, tur="iade" if iade or tutar < 0 else "abonelik" if e else "",
                  yenileme=tarih_coz(yen.group(1)) if yen else "")


def stripe(m):
    t = m["metin"]
    ad = re.sub(r"(?i)^.*receipt from\s+|\s+#[\d-]+\s*$", "", m["konu"])
    ad = re.sub(r"(?i),?\s+(?:inc|llc|ltd|limited|gmbh|pbc)\.?$", "", ad)
    e = re.search(r"(?i)charged\s+(₺\s*[\d.,]+)", t)     # kartın gerçekten çektiği TL
    s = tutarlar(e.group(1))[0] if e else toplam_bul(t)
    if not s or s[0] <= 0:
        return None
    tekrar = re.search(r"(?i)subscription|per (?:month|year|seat)|\w{3} \d+\s*[–-]\s*\w{3} \d+, \d{4}", t)
    return _kayit(m, ad, s[0], s[1], tur="abonelik" if tekrar else "")


def paytr(m):
    s = tutarlar(m["metin"])
    if not s:
        return None
    e = re.search(r"https?://(?:www\.)?([\w-]+)\.", m["metin"])
    ad = e.group(1).capitalize() if e else "PayTR"
    no = re.search(r"\((P\d+)\)", m["konu"])
    iade = re.search(r"(?i)iade dekontu", m["konu"] + m["metin"][:300])
    if not iade and not re.search(r"(?i)tamamlandı|onay", m["metin"]):
        return None
    return _kayit(m, ad, s[0][0], s[0][1], tur="iade" if iade else "", no=no and no.group(1))


def hgs(m):
    """Yalnız geçiş ücretleri (eksi satırlar); bakiye yüklemesi harcama değil."""
    out = {}
    for e in re.finditer(r"(\d{2}\.\d{2}\.\d{4}) \d{2}:\d{2}(?P<ic>(?:(?!\d{2}\.\d{2}\.\d{4} \d{2}:\d{2}).){0,200}?)"
                         r"[-−](?P<n>\d[\d.]*,\d{2})", m["metin"], re.S):
        if "+" in e.group("ic"):
            continue
        g = tarih_coz(e.group(1))
        b = out.setdefault(g[:7], [0.0, 0, g])
        b[0] += sayi(e.group("n"))
        b[1] += 1
        b[2] = max(b[2], g)
    return [{"id": m["id"] + "-" + ay, "ad": f"HGS ({n} geçiş)", "tutar": round(t, 2),
             "pb": "TRY", "gun": g, "tur": "hgs"} for ay, (t, n, g) in sorted(out.items())]


def kart(m):
    t = m["metin"]
    b = re.search(r"(?i)toplam borç tutarı[\s:|*]*([^\n]{1,30})", t)
    s = re.search(r"(?i)son ödeme tarihi[\s:|*]*([^\n]{1,30})", t)
    tt = tutarlar(b.group(1).strip(" |*")) if b else []
    son = tarih_coz(s.group(1)) if s else ""
    if not tt or not son:
        return None
    return {"borc": abs(tt[0][0]), "son": son, "gun": _gun(m["ts"])}


SIPARIS_VAR = re.compile(
    r"sipariş\w* (?:alındı|onaylandı|için teşekkür)|thanks for your order|order confirm|"
    r"numaralı siparişiniz onaylandı|this is your receipt|siparişiniz için teşekkür", re.I)
SIPARIS_YOK = re.compile(r"kargo|yola|teslim|gönderildi|tamamla|cart|complete your|pazaryeri", re.I)
IADE_BITTI = re.compile(r"iade\s*(?:işlemi|işleminiz|talebin)?\s*(?:gerçekleşti|onaylandı|tamamlandı)|iadesi onaylandı", re.I)
NO_RE = re.compile(r"(?:numaralı|sipariş n\w*[.:]?|order (?:no|number)\.?:?)\s*#?([\w-]{5,})|([\d]{5,})\s*numaralı", re.I)


def siparis_no(m):
    e = NO_RE.search(m["konu"] + "\n" + m["metin"][:3000])
    n = e and (e.group(2) or e.group(1))
    return n if n and re.search(r"\d", n) else ""


def siparis(m):
    s = toplam_bul(m["metin"])
    if not s:
        return None
    ad = _gonderen(m["kimden"])
    e = re.search(r"(?i)satıcı:\s*([^\n]{2,40})", m["metin"])
    if e and ad.lower() == "yemeksepeti":
        ad = "Yemeksepeti · " + e.group(1).strip()
    return _kayit(m, ad, s[0], s[1], no=siparis_no(m))


HIZMET = ("ChatGPT Plus", "YouTube Premium", "Netflix", "Spotify", "iCloud+")
SORUN = re.compile(r"payment failed|payment method now|ödeme işlemi başarısız|fatura sorunu|"
                   r"billing problem|hesabı askıda|payment (?:was )?(?:declined|unsuccessful)", re.I)


def hizmet_adi(m):
    t = (m["konu"] + " " + m["metin"][:1500] + " " + m["kimden"]).lower()
    return next((h for h in HIZMET if h.lower() in t), _gonderen(m["kimden"]))


def kategori(ad, tur):
    a = ad.lower()
    if tur == "hgs":
        return "Araba"
    if "yemeksepeti" in a or "getir" in a:
        return "Yeme-içme"
    if tur == "abonelik":
        return "Fatura"
    return "Diğer"


def topla(mailler):
    """Zaman sıralı mailler -> d:finans gövdesi (ağsız, test edilebilir)."""
    kay, sorun, kartlar, iadeler = [], {}, [], set()
    for m in mailler:
        kim, konu = m["kimden"].lower(), m["konu"]
        if SORUN.search(konu):
            ad = hizmet_adi(m)
            sorun[ad] = {"ad": ad, "gun": _gun(m["ts"])}
            continue
        if re.search(r"(?i)ödeme bilgileriniz güncellendi|payment (?:method|details) (?:was |has been )?updated", konu):
            sorun.pop(hizmet_adi(m), None)
            continue
        k = None
        if re.search(r"(?i)harcama raporu|hesap özeti|kart\w* ekstre", konu):
            c = kart(m)
            if c:
                kartlar.append(c)
        elif "hgs" in konu.lower():
            kay += hgs(m)
        elif "@email.apple.com" in kim:
            if re.search(r"(?i)receipt|makbuz", konu):
                k = apple(m)
        elif re.search(r"(?i)your receipt from", konu):
            k = stripe(m)
        elif "paytr.com" in kim:
            k = paytr(m)
        elif IADE_BITTI.search(konu):
            iadeler.add(siparis_no(m))
        elif SIPARIS_VAR.search(konu) and not SIPARIS_YOK.search(konu):
            k = siparis(m)
        if not k:
            continue
        # Aynı alışveriş hem ödeme kuruluşundan hem mağazadan gelir
        if k.get("tur") != "iade" and any(
                x["tutar"] == k["tutar"] and x["pb"] == k["pb"] and x.get("tur") != "iade"
                and abs((dt.date.fromisoformat(x["gun"]) - dt.date.fromisoformat(k["gun"])).days) <= 1
                and (x["ad"].lower()[:4] == k["ad"].lower()[:4]) for x in kay):
            continue
        kay.append(k)
        if k.get("tur") != "iade":
            for ad in [a for a in sorun if a.lower() in k["ad"].lower()]:
                sorun.pop(ad)              # sonradan ödeme geçmiş
    iadeler.discard("")
    for k in kay:
        k["kat"] = kategori(k["ad"], k.get("tur"))
        if k.get("no") in iadeler:
            k["iadeEdildi"] = True         # tutarı mailde yazmıyor; toplama katılmaz
    sinir = _gun(mailler[-1]["ts"] - 45 * 86400000) if mailler else ""
    # Aynı aboneliğin en son fişi; yenileme günü oradan
    abone = {}
    adlar = {k["ad"] for k in kay if k.get("tur") == "abonelik"}
    for k in kay:
        if not k.get("tur") and k["ad"] in adlar:   # bir ay fişte abonelik yazmayabiliyor
            k["tur"], k["kat"] = "abonelik", kategori(k["ad"], "abonelik")
        if k.get("tur") == "abonelik":
            abone[k["ad"]] = k
    return {"kayitlar": sorted(kay, key=lambda k: k["gun"], reverse=True),
            "kart": kartlar[-1] if kartlar else None,
            "sorunlar": sorted((s for s in sorun.values() if s["gun"] >= sinir),
                               key=lambda s: s["gun"], reverse=True),
            "abonelikler": [{a: k[a] for a in ("ad", "tutar", "pb", "gun", "yenileme") if a in k}
                            for k in abone.values()]}


def main():
    import gist_io
    import gmail_ortak as G
    try:
        mailler, eksik = G.oku(SORGU.format(gun=GUN), EN_COK)
    except Exception as e:
        print(f"finans: HATA {type(e).__name__} — önceki kayıt korundu")
        return 1
    d = topla(mailler)
    d.update(v=1, zaman=dt.datetime.now(IST).strftime("%Y-%m-%d %H:%M"), gunSayisi=GUN)
    print(gist_io.yaz("d:finans", json.dumps(d, ensure_ascii=False)))
    print(f"finans: {len(mailler)} mail okundu ({eksik} okunamadı), {len(d['kayitlar'])} kayıt, "
          f"{len(d['abonelikler'])} abonelik, {len(d['sorunlar'])} ödeme sorunu, "
          f"kart özeti {'var' if d['kart'] else 'yok'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
