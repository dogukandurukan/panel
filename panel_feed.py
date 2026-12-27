# -*- coding: utf-8 -*-
"""
panel_feed.py — borsa.py verisinden panel için borsa.json üretir.
MAIL GÖNDERMEZ. Mevcut mail botuna dokunmaz.
Çalıştırma: python panel_feed.py
"""
import json
import re
import datetime as dt
import urllib.request
import xml.etree.ElementTree as ET

import pandas as pd
import yfinance as yf

import borsa as B          # senin mevcut botun
import teknik as TK        # kural tabanlı teknik yorum (11 Kas)
import config as C         # senin mevcut ayarların

IST = dt.timezone(dt.timedelta(hours=3))

# --- Buraya istediğin ABD hisselerini yaz (5 tane) ---
US_WATCH = ["AAPL", "MSFT", "NVDA", "AMZN", "TSLA"]

# --- Dünya piyasaları: (yfinance kodu, panelde görünen ad) ---
# `world` alani DUNYA HABERI; bu ayri bir sey: endeks/emtia fiyatlari.
WORLD_IDX = [
    ("XU100.IS", "BIST 100"),
    ("^GSPC", "S&P 500"),
    ("^IXIC", "Nasdaq"),
    ("^GDAXI", "DAX"),
    ("BZ=F", "Brent"),
]

# Sparkline icin satir basina tutulan kapanis sayisi (~4.5 ay islem gunu).
HIST_GUN = 90


def _fmt(v):
    return f"{v:,.2f}" if v is not None and not pd.isna(v) else "—"


def _hist(df):
    """Sparkline serisi: son HIST_GUN kapanis + AYNI SIRADA tarihleri.
    Tarih sart: grafikte imlecin altindaki noktanin gunu yazilabilsin diye.
    Islem gunleri hafta sonu/tatil atladigi icin tarih dizisi hesaplanamiyor,
    saklanmasi gerekiyor. Veri yoksa alan hic yazilmaz — panel `hist`
    gormezse grafik cizmiyor (uydurma seri yok)."""
    if df is None or "Close" not in df:
        return None, None
    close = df["Close"].dropna().tail(HIST_GUN)
    if len(close) < 5:
        return None, None
    vals = [round(float(v), 2) for v in close]
    # "AA-GG": yil 90 gunluk pencerede gosterilmiyor, 7 bayt/nokta yeter.
    gunler = [d.strftime("%m-%d") for d in close.index]
    return vals, gunler


def _ind(m):
    """metrics() zaten hesapliyordu, panele hic tasinmamisti. Esikler burada
    kalsin diye etiketler borsa.py'nin kendi fonksiyonlarindan uretiliyor."""
    d = {"ma": B.ma_label(m), "rsiTxt": B.rsi_label(m["rsi"])}
    if not pd.isna(m["rsi"]):
        d["rsi"] = round(float(m["rsi"]), 1)
    if not pd.isna(m["volat"]):
        d["volat"] = round(float(m["volat"]), 1)
    if not pd.isna(m["vol_ratio"]) and m["vol_ratio"] > 0:
        d["volRatio"] = round(float(m["vol_ratio"]), 2)
    return d


def _teknik(df):
    """Kapanış + hacimden teknik yorum. Hacim boşsa kırılım teyitsiz sayılır."""
    if df is None or "Close" not in df:
        return None
    d = df.dropna(subset=["Close"])
    hacim = list(d["Volume"].fillna(0)) if "Volume" in d else None
    try:
        return TK.analiz(list(d["Close"]), hacim)
    except Exception as e:                 # tek kağıdın verisi bütün feed'i düşürmesin
        print(f"teknik analiz atlandı: {e}")
        return None


def sinyaller(veri, piyasa, n=None):
    """Olası alım/satış etiketli kağıtlar, puanın mutlak değerine göre.
    Etiket mekanik kural toplamıdır, tavsiye değil (bkz. teknik.py)."""
    out = []
    for code, df in veri.items():
        a = _teknik(df)
        if not a or a["durum"] not in ("olasi_alim", "olasi_satis"):
            continue
        m = B.metrics(df)
        chg = m["day_chg"]
        out.append({"code": code, "piyasa": piyasa, "price": _fmt(m["last"]),
                    "chg": f"{'+' if chg >= 0 else ''}{chg:.2f}%", **a})
    out.sort(key=lambda x: (-abs(x["puan"]), x["code"]))
    return out[:n] if n else out


def _row(code, m, df=None, ad=None):
    chg = m["day_chg"]
    r = {
        "code": code,
        "price": _fmt(m["last"]),
        "chg": f"{'+' if chg >= 0 else ''}{chg:.2f}%",
        "avg1w": _fmt(m["avg_1w"]),
        "avg1m": _fmt(m["avg_1m"]),
    }
    if ad:
        r["name"] = ad
    h, hd = _hist(df)
    if h:
        r["hist"] = h
        r["histD"] = hd
    r["ind"] = _ind(m)
    t = _teknik(df)
    if t:
        r["teknik"] = t
    return r


def download_plain(codes):
    """ABD kodları için (.IS eki OLMADAN) günlük geçmiş indir."""
    if not codes:
        return {}
    raw = yf.download(codes, period="8mo", interval="1d", group_by="ticker",
                      auto_adjust=False, progress=False, threads=True)
    out = {}
    for c in codes:
        try:
            df = raw[c] if len(codes) > 1 else raw
            df = df.dropna(subset=["Close"])
            if not df.empty:
                out[c] = df
        except Exception:
            pass
    return out


def fetch_gold():
    """Gram altın (TL) ~ (ons altın USD / 31.1035) x USDTRY."""
    try:
        g = yf.download("GC=F", period="7d", interval="1d",
                        auto_adjust=False, progress=False)["Close"].squeeze().dropna()
        fx = yf.download("USDTRY=X", period="7d", interval="1d",
                         auto_adjust=False, progress=False)["Close"].squeeze().dropna()
        gram_last = float(g.iloc[-1]) / 31.1035 * float(fx.iloc[-1])
        gram_prev = float(g.iloc[-2]) / 31.1035 * float(fx.iloc[-2])
        chg = (gram_last / gram_prev - 1) * 100
        return {"price": f"{gram_last:,.2f}",
                "chg": f"{'+' if chg >= 0 else ''}{chg:.2f}%"}
    except Exception:
        return None


# ===== DÜNYA GÜNDEMİ =====
# Eskiden Google News Türkiye'nin GENEL akışı çekiliyordu; "Dünya Gündemi"
# başlığı altına FAST işlem limiti, kandil takvimi ve yurt içi asayiş düşüyordu.
# Kaynak yanlıştı: genel akış yerel manşet akışıdır. Artık doğrudan dış haber
# servislerinin dünya bölümleri okunuyor. Hepsi anahtarsız RSS.
WORLD_FEEDS = [
    # Dünya bölümleri — genel akış değil. Türkçe kaynakların genel akışı
    # yurt içi manşetle doluyor, o yüzden ağırlık dış servislerin world
    # bölümlerinde; Türkçe olanlar dengeyi kuruyor.
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("Guardian World", "https://www.theguardian.com/world/rss"),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("NPR World", "https://feeds.npr.org/1004/rss.xml"),
    # Türkiye gündemi artık kendi sütununda; dünya sütunu tamamen İngilizce
    # kaynaklara çekildi. Yan fayda: aynı olayın iki dilde iki kez listeye
    # girmesi (BBC "Ukrainian strikes" + Euronews TR "Ukrayna ... vurdu")
    # sorunu kendiliğinden kapandı — kelime örtüşmesi diller arası çalışmıyordu.
    ("Euronews", "https://www.euronews.com/rss?level=theme&name=news"),
    ("DW", "https://rss.dw.com/rdf/rss-en-world"),
]

# Türkiye gündemi. Ajans + kurumsal kaynaklar önde; magazin/SEO akışları
# _cop_mu süzgecine takılıyor (NTV "Şans Topu Sonuçları Sorgulama Ekranı"
# gibi başlıklar bu yüzden elenmek zorunda).
TR_FEEDS = [
    ("TRT Haber", "https://www.trthaber.com/sondakika.rss"),
    ("BBC Türkçe", "https://feeds.bbci.co.uk/turkce/rss.xml"),
    ("Habertürk", "https://www.haberturk.com/rss/gundem.xml"),
    ("NTV", "https://www.ntv.com.tr/gundem.rss"),
    ("CNN Türk", "https://www.cnnturk.com/feed/rss/turkiye/news"),
]
# Ekonomi akışı: Google News'in hisse araması bazı günler tümden boş dönüyor
# (26 Ara'da 0 başlık); "Piyasa & Şirket" bölümü o gün boş kalıyordu. Hisse
# haberleri önce gelir, kalan yerler buradan dolar.
EKONOMI_FEEDS = [
    ("Bloomberg HT", "https://www.bloomberght.com/rss"),
    ("TRT Ekonomi", "https://www.trthaber.com/ekonomi_articles.rss"),
    ("Dünya", "https://www.dunya.com/rss"),
    ("NTV Ekonomi", "https://www.ntv.com.tr/ekonomi.rss"),
]
# Tek kaynak listeyi doldurmasın
KAYNAK_BASI_MAX = 2

# Kaynak başına teşhis. Actions log'unun kuyruğu Python çıktısını kesebiliyor,
# bu yüzden teşhis borsa.json'a da yazılıyor: hangi kaynak kaç öğe verdi, kaçı
# elendi, ham başlık neydi. Panel bunu okumuyor; sorun ayıklamak için.
TESHIS = []

# Manşet gibi görünüp haber taşımayan kalıplar. Hisse akışında da aynı süzgeç
# çalışıyor: oradaki gürültü büyük ölçüde KAP bildirimi ve etiket yığını.
COP_KALIP = (
    "kandil", "burç", "hava durumu", "namaz vakti", "iftar", "sahur",
    "maç kaç kaç", "canlı anlatım", "puan durumu", "ne zaman, saat kaçta",
    "işte o anlar", "sosyal medya yıkıldı", "olay yarattı", "şoke etti",
    "bomba iddia", "son dakika haberi:", "tıkla öğren", "işte detaylar",
    "kaçıncı bölüm", "fragman", "çekiliş", "zam geldi mi",
    # Türkiye akışlarındaki SEO/loto gürültüsü
    "şans topu", "sayısal loto", "süper loto", "on numara", "sorgulama",
    "deprem mi oldu", "az önce deprem", "hangi kanalda", "canlı izle",
    "saat kaçta", "ne kadar oldu", "kaç para", "bilet fiyatları",
    "sonuçları açıklandı mı", "ne zaman?", "kim kazandı",
    # Euronews günde birkaç kez "Latest news bulletin | ... – Midday" başlığı
    # atıyor: haber değil, bültenin kendisi.
    "news bulletin", "haber bülteni",
)
# Hisse haberlerine özgü gürültü
COP_HISSE = ("hisse #", "#hisse", "game informer")


def _kucult(metin):
    """Türkçe güvenli küçültme.

    Python'un lower()'ı 'İ' harfini 'i' + birleşen nokta (U+0307) olarak
    çeviriyor; bu yüzden 'İlişkin' içeren bir başlıkta 'ilişkin' kalıbı
    eşleşmiyor ve süzgeç sessizce boşa çalışıyordu.
    """
    return (metin or "").replace("İ", "i").replace("I", "ı").lower()


def _cop_mu(baslik, ekstra=()):
    """Manşet gerçekten haber mi, tıklama yemi mi?"""
    d = _kucult(baslik)
    # Uzunluk eşiği 25 karakterdi ve "SASA'dan SPK başvurusu" gibi meşru
    # manşetleri eliyordu. Ölçü karakter değil kelime: iki kelimeden kısa
    # başlık haber değil, etiket yığınıdır.
    if len(d) < 12 or len(d.split()) < 3:
        return True
    if d.count("#") >= 2:                 # #ALARK #HISSE #HEDEF ...
        return True
    if sum(1 for c in baslik if c.isupper()) > len(baslik) * 0.6:
        return True                       # TAMAMI BÜYÜK HARF
    return any(k in d for k in COP_KALIP + tuple(ekstra))


def _kap_bildirimi(baslik):
    """KAP duyuruları haber değil, zorunlu bildirim. Tek bir cümleyi aramak
    yetmiyordu — biçim sabit: 'KAP *** ŞİRKET *** KOD *** <bildirim türü>'."""
    d = _kucult(baslik)
    return d.startswith("kap ") or "***" in baslik or "i̇lişkin bildirim" in d \
        or "ilişkin bildirim" in d or "özel durum açıklaması" in d


def _link_bul(it):
    """Haberin kendi adresi. RSS/RDF'te <link> METİN, Atom'da <link href="...">
    ÖZNİTELİK — ikisi de karşılanmalı. Atom'da birden çok <link> olur:
    rel="self" beslemenin kendisidir, haber rel="alternate" (ya da rel'siz)
    olandır. Bulunamazsa boş döner; panel o başlığı linksiz basar."""
    for etiket in ("link", "{http://purl.org/rss/1.0/}link"):
        e = it.find(etiket)
        if e is not None and e.text and e.text.strip():
            return e.text.strip()
    for e in it.findall("{http://www.w3.org/2005/Atom}link"):
        if e.get("rel", "alternate") == "alternate" and e.get("href"):
            return e.get("href").strip()
    g = it.find("guid")
    if g is not None and g.text and g.text.strip().startswith("http"):
        return g.text.strip()
    return ""


def _rss_basliklar(url, n, ad=""):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        ham = urllib.request.urlopen(req, timeout=12).read()
        root = ET.fromstring(ham)
    except Exception as e:
        TESHIS.append(f"{ad or url}: OKUNAMADI {type(e).__name__}: {str(e)[:70]}")
        return []
    # RSS 2.0 (item) ve RDF/RSS 1.0 (rdf:item) birlikte
    # RSS 2.0 (item), RDF/RSS 1.0 (rdf:item) ve Atom (entry) birlikte
    ogeler = (root.findall(".//item")
              or root.findall(".//{http://purl.org/rss/1.0/}item")
              or root.findall(".//{http://www.w3.org/2005/Atom}entry"))
    out, elendi, ilk_ham = [], 0, ""
    for it in ogeler:
        # DİKKAT: 'a or b' burada çalışmaz. ElementTree'de çocuğu olmayan bir
        # Element falsy sayılır, <title> de çocuksuzdur — 'or' onu atlayıp
        # None'a düşer ve HER kaynak sessizce boş döner. Açıkça None kontrolü.
        t = None
        for etiket in ("title",
                       "{http://purl.org/rss/1.0/}title",
                       "{http://www.w3.org/2005/Atom}title"):
            bulunan = it.find(etiket)
            if bulunan is not None and bulunan.text:
                t = bulunan
                break
        if t is None:
            continue
        baslik = " ".join(t.text.split())
        if not ilk_ham:
            ilk_ham = baslik
        if _cop_mu(baslik):
            elendi += 1
            continue
        out.append((baslik, _link_bul(it)))
        if len(out) >= n:
            break
    TESHIS.append(f"{ad or url}: {len(ogeler)} öğe / {len(out)} alındı / "
                  f"{elendi} elendi" + (f" | ilk: {ilk_ham[:60]}" if ilk_ham else ""))
    return out


def _benzer(a, b):
    """Aynı olayın iki kaynaktaki hâli: kelime örtüşmesi yüksekse tekrar sayılır."""
    ka = {w for w in _kucult(a).split() if len(w) > 4}
    kb = {w for w in _kucult(b).split() if len(w) > 4}
    if not ka or not kb:
        return False
    return len(ka & kb) / min(len(ka), len(kb)) > 0.6


def fetch_world(n=6):
    return _harmanla(WORLD_FEEDS, n, "🌍")


def _harmanla(feeds, n, emoji):
    """Kaynak başına en fazla KAYNAK_BASI_MAX; dönüşümlü sırayla harmanlar."""
    kaynak = {ad: _rss_basliklar(url, KAYNAK_BASI_MAX, ad) for ad, url in feeds}
    out = []
    for tur in range(KAYNAK_BASI_MAX):
        for ad, _ in feeds:
            if tur >= len(kaynak.get(ad, [])):
                continue
            baslik, link = kaynak[ad][tur]
            if any(_benzer(baslik, b) for _, b, _l in out):
                continue
            out.append((ad, baslik, link))
            if len(out) >= n:
                break
        if len(out) >= n:
            break
    calisan = sorted({a for a, _b, _l in out})
    olu = [ad for ad, _ in feeds if not kaynak.get(ad)]
    ozet = (f"SONUÇ: {len(out)} haber · veren: {', '.join(calisan) or 'yok'}"
            + (f" · boş dönen: {', '.join(olu)}" if olu else ""))
    TESHIS.append(ozet)
    print("  " + ozet)
    # Panel geriye uyumlu: düz string de basar, {"t","link"} de.
    return [{"t": f"{emoji} {b}  ({a})", "link": l} for a, b, l in out]


def fetch_tr(n=6):
    return _harmanla(TR_FEEDS, n, "🇹🇷")


HISSE_MAX, HABER_MAX = 5, 8


def fetch_ekonomi(hisse, n=HABER_MAX):
    """Hisse haberlerini ekonomi akışıyla n'e tamamlar, benzer başlığı atar."""
    out = list(hisse[:HISSE_MAX])
    for h in _harmanla(EKONOMI_FEEDS, n, "📈"):
        if len(out) >= n:
            break
        if not any(_benzer(h["t"], o["t"]) for o in out):
            out.append(h)
    return out


# Kaynak boş dönerse önceki borsa.json'dan korunan bölümler.
KORUNAN = ("watch", "us", "world_idx", "gold", "news", "world", "tr")


def son_iyiyi_koru(yeni, eski):
    """Boş gelen bölümün yerine son dolu hâlini koyar; tarihi `bolum`da durur.
    Panel o tarihi gösterir, eski veri yeniymiş gibi görünmez (2. kural)."""
    eski = eski if isinstance(eski, dict) else {}
    eski_bolum = eski.get("bolum") or {}
    yeni["bolum"] = {}
    for k in KORUNAN:
        if yeni.get(k):
            yeni["bolum"][k] = yeni["updated"]
        elif eski.get(k):
            yeni[k] = eski[k]
            yeni["bolum"][k] = eski_bolum.get(k) or eski.get("updated", "")
    return yeni


def build():
    codes = list(dict.fromkeys(
        [h[0] for h in C.HOLDINGS] + list(C.WATCHLIST) + list(C.UNIVERSE)))
    data = B.download(codes)

    watch = (B.pick_dynamic_watchlist(data)
             if getattr(C, "DYNAMIC_WATCHLIST", False) else list(C.WATCHLIST))

    # BIST izleme listesi (+ ortalamalar)
    watch_rows = [_row(code, B.metrics(data[code]), data[code])
                  for code in watch if code in data]

    # ABD hisseleri
    usdata = download_plain(US_WATCH)
    us_rows = [_row(code, B.metrics(usdata[code]), usdata[code])
               for code in US_WATCH if code in usdata]

    # Dünya piyasaları (endeks + emtia)
    idxdata = download_plain([c for c, _ in WORLD_IDX])
    idx_rows = [_row(code, B.metrics(idxdata[code]), idxdata[code], ad)
                for code, ad in WORLD_IDX if code in idxdata]

    # Haberler
    mentioned = B.pick_dynamic_watchlist(data, n=99, per_cat=C.TOP_N)
    news_codes = [h[0] for h in C.HOLDINGS] + list(watch) + mentioned
    news_items, seen = [], set()
    hisse_ham, hisse_elenen = [], 0
    for code in news_codes:
        if code in seen:
            continue
        seen.add(code)
        for title, src, rel, link in B.fetch_news(
                code, getattr(C, "NEWS_PER_STOCK", 2),
                getattr(C, "NEWS_MAX_AGE_DAYS", 3)):
            # Hisse akışı etiket yığını ve KAP bildirimiyle doluyordu
            hisse_ham.append(title[:70])
            if _cop_mu(title, COP_HISSE) or _kap_bildirimi(title):
                hisse_elenen += 1
                continue
            emoji, _ = B.news_tone(title)
            news_items.append({
                "t": f"{emoji} {title}" + (f"  ({src})" if src else ""),
                "link": link or "",
            })
        if len(news_items) >= 8:
            break

    dunya = fetch_world(6)
    turkiye = fetch_tr(6)

    # Sinyal taraması: BIST evreninin tamamı (veri zaten indirildi) + ABD listesi
    bist_sinyal = sinyaller({c: data[c] for c in C.UNIVERSE if c in data}, "BIST")
    us_sinyal = sinyaller(usdata, "ABD")
    sinyal = (bist_sinyal + us_sinyal)
    sinyal.sort(key=lambda x: (-abs(x["puan"]), x["code"]))

    return {
        "updated": dt.datetime.now(IST).strftime("%Y-%m-%d %H:%M"),
        "sinyaller": sinyal[:8],
        "sinyalTarama": {"bist": len([c for c in C.UNIVERSE if c in data]),
                         "abd": len(usdata), "bulunan": len(sinyal)},
        "watch": watch_rows,
        "us": us_rows,
        "world_idx": idx_rows,
        "gold": fetch_gold(),
        "news": fetch_ekonomi(news_items),
        "world": dunya,
        "tr": turkiye,
        "_teshis": {
            "dunya": TESHIS,
            "hisse": f"{len(hisse_ham)} başlık geldi, {hisse_elenen} elendi",
            "hisse_ham": hisse_ham[:6],
        },
    }


if __name__ == "__main__":
    try:
        with open("borsa.json", encoding="utf-8") as f:
            onceki = json.load(f)
    except (OSError, ValueError):
        onceki = {}
    d = son_iyiyi_koru(build(), onceki)
    eskiyen = [k for k, t in d["bolum"].items() if t != d["updated"]]
    if eskiyen:
        print("kaynak boş, son iyi veri korundu: " + ", ".join(eskiyen))
    metin = json.dumps(d, ensure_ascii=False, indent=2)
    # indent=2 `hist`/`histD` icindeki her ogeyi ayri satira aliyor: dosya
    # 7 katina cikiyor. Sayi ve KISA metin (tarih) dizileri tek satira
    # toplaniyor; haber basliklari 12 karakter sinirinin disinda kaliyor.
    oge = r'(?:-?\d+(?:\.\d+)?|"[^"\\]{0,12}")'
    metin = re.sub(r"\[\s+((?:" + oge + r",\s+)+" + oge + r")\s+\]",
                   lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", metin)
    with open("borsa.json", "w", encoding="utf-8") as f:
        f.write(metin + "\n")
    seri = sum(1 for r in d["watch"] + d["us"] + d["world_idx"] if r.get("hist"))
    print(f"sinyal: {d['sinyalTarama']} · " + ", ".join(
        f"{x['code']} {x['ad']} ({x['puan']:+d})" for x in d["sinyaller"]))
    print(f"borsa.json: {len(d['watch'])} BIST, {len(d['us'])} ABD, "
          f"{len(d['world_idx'])} endeks, {seri} seri, "
          f"altın={'var' if d['gold'] else 'yok'}, {len(d['news'])} haber, "
          f"{len(d['world'])} dünya, {len(d['tr'])} Türkiye")
