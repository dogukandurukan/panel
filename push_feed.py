# -*- coding: utf-8 -*-
"""
push_feed.py — Yoklama saatinde telefona web push bildirimi gönderir.

NEDEN GIST'TEN OKUYOR
---------------------
Abonelik uç noktası cihazı tanımlayan kalıcı bir adrestir ve bu repo herkese
açık. Bu yüzden panel, aboneliği repoya değil senkronun kullandığı GİZLİ gist'e
yazar (panel-push.json). Bu betik de oradan okur.

NE OKUR
-------
gist / panel-push.json : {vapidPublic, plan, subs:[{endpoint, keys:{p256dh,auth}}]}
gist / panel-data.json : panelin senkron verisi — "bu yoklama zaten
                         cevaplanmış mı" kontrolü için (d:yok:GG, d:sched:GG)

plan, index.html'deki SCHED + YOK tablolarından panel tarafından üretilir.
Program burada KOPYALANMAZ; tek kaynak index.html'de kalır.

ORTAM DEĞİŞKENLERİ (GitHub Actions secrets)
  PANEL_GIST_TOKEN : gist okuma izni olan token
  VAPID_PRIVATE    : panelin kurulum sırasında bir kez gösterdiği gizli anahtar
  CRON             : tetikleyen cron ifadesi (github.event.schedule) — hangi
                     dilim için kurulduğunu kesinleştirir, boşsa tahmine düşer
  TETIK            : github.event_name. 'workflow_dispatch' ya da
                     'repository_dispatch' ise dış zamanlayıcı (ya da elle
                     deneme) tetiklemiştir: saniyeler içinde gelir, tahmin ve
                     uzun uyku devre dışı kalır. ZORLA bunu da atlar.

Çalıştırma: python push_feed.py
"""
import datetime as dt
import json
import os
import sys
import time

import requests
from pywebpush import webpush, WebPushException

IST = dt.timezone(dt.timedelta(hours=3))
GITHUB_API = "https://api.github.com"
PUSH_FILE = "panel-push.json"
DATA_FILE = "panel-data.json"

# ZAMANLAMA — cron erken kalkar, betik dilim saatine kadar bekler
# ---------------------------------------------------------------
# GitHub Actions cron'u rutin olarak 30-40 dk gecikiyor (25 Ağustos: 18:30
# cron'u 19:06'da çalıştı). Pencereyi 120 dk'ya açmak bildirimin GELMESİNİ
# sağladı ama ZAMANINDA gelmesini sağlamadı: 12:15 antrenman hatırlatması
# 13:40'ta düşüyordu, ki o saatte hatırlatmanın anlamı kalmıyor.
#
# Çözüm iki parçalı:
#   1. Cron'lar dilimden ONCE_DK kadar ÖNCE kuruldu (push.yml).
#   2. Betik erken uyandıysa dilim saatine kadar UYUR, sonra gönderir.
# Böylece gecikmeyen bir koşuda bildirim erken değil TAM SAATİNDE düşer;
# gecikmiş bir koşuda ise uyku atlanır, bildirim hemen gider.
# Bedeli boşta bekleyen runner dakikası — depo public, Actions ücretsiz.
#
# GERI_DK 120'den 45'e İNDİ. 120 "her hâlükârda gelsin" içindi; artık cron
# 35 dk önden kalktığı için 45 dk'lık pay 80 dk'lık gerçek gecikmeyi karşılıyor.
# Daha fazla gecikmişse bildirim GÖNDERİLMİYOR: 1.5 saat geç gelen "başladın
# mı?" hatırlatma değil, gürültü.
#
# Pencere ayrıca bir sonraki dilim başlayınca kapanıyor — geç kalan bildirim
# asla sıradaki işin üstüne binmiyor.
# DIŞ ZAMANLAYICI (repository_dispatch)
# ------------------------------------
# GitHub'ın `schedule` tetikleyicisi en iyi çaba: 26 Ağustos'ta 17:55'e kurulu
# cron 19:06'da çalıştı — 71 dakika. 35 dakikalık erken pay bunu karşılamadı.
# Olay tabanlı tetikleyiciler çok daha hızlı, ama HEPSİ AYNI DEĞİL — ölçüldü:
#   workflow_dispatch  (actions/workflows/push.yml/dispatches) -> 2 saniye
#   repository_dispatch (repos/.../dispatches)                 -> 98 sn, 124 sn,
#       birkaç dakika; gönderilen dört tetiğin bir kısmı HİÇ koşu üretmedi
#       (API 204 dönüyor ama iş akışı başlamıyor).
# Bu yüzden dış zamanlayıcı workflow_dispatch uç noktasını çağırıyor.
# repository_dispatch de kabul ediliyor ama güvenilmez, yedek sayılmalı.
#
# ZAMANI ÖNEMLİ olan dilimler (spor + sabah rutini) dışarıdan tetikleniyor;
# gerisi (gitar/proje/yatış/kitap) cron'da kalıyor, orada 20-40 dk gecikme
# kullanıcı için önemsiz.
#
# Dış tetikte tahmin de uyku da yok: "şu anda başlayan dilim" aranıyor.
# Pencere dar tutuldu — dış servis zamanında geliyor, geniş pencereye gerek yok.
DIS_ONCE_DK = 3      # tetik dilimden bu kadar önce gelebilir
DIS_ONCE_RUTIN = 16  # 08:30 sabah rutini: en yakın tetik 08:15, dilim saatine kadar beklenir
DIS_GERI_DK = 8      # kuyruk + kurulum payı

ONCE_DK = 35        # cron'lar dilimden bu kadar önce kuruldu (push.yml ile AYNI olmalı)
GERI_DK = 45
ILERI_DK = ONCE_DK + 5   # erken kalkan cron pencereye girsin (5 dk cron sapma payı)

# VAPID 'sub' iddiası — iki kere tökezledi, ikisi de log'dan çıktı:
#   1. 'mailto:panel@localhost' → Apple 403 BadJwtToken. localhost geçerli bir
#      alan adı değil, Apple bunu doğruluyor.
#   2. 'https://...' → pywebpush kendi doğrulamasında reddetti: RFC 8292 https'e
#      izin verse de kütüphane ısrarla mailto: istiyor.
# Bu yüzden geçerli bir mailto şart. Depo herkese açık olduğundan kişisel
# e-posta buraya YAZILMAZ (1. kural): varsayılan kişisel olmayan bir adres,
# gerekirse VAPID_SUB secret'ıyla değiştirilir.
VAPID_SUB_VARSAYILAN = "mailto:panel@dogukandurukan.github.io"

# Bildirime dokununca panelin NERESİNE düşsün — yoklama türüne göre.
# "Antrenmana başladın mı?"ya dokunan kişi hangi hareketi kaç kg yapacağını
# arıyor; paneli açıp sayfanın başında bırakmak işe yaramıyordu.
# Yalnızca bu iki tür hedef taşıyor; kalanlar paneli olduğu gibi açıyor.
# Karşılığı index.html'deki BILDIRIM_HEDEF haritasında.
HEDEF_KART = {"spor": "#antrenman", "rutin": "#rutin"}


def gh(yol, token):
    r = requests.get(GITHUB_API + yol, timeout=25, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
    })
    r.raise_for_status()
    return r.json()


def gist_dosyalari(token):
    """Panelin gist'ini bulur ve iki dosyanın içeriğini döndürür.

    Teşhis: "panel-push.json bulunamadı" iki ayrı sebepten çıkabiliyor —
    ya telefondaki kurulum gist'e yazmamış, ya da token gist'leri göremiyor.
    Ayırmak için sayı basılıyor. DİKKAT: bu depo herkese açık, dolayısıyla
    Actions log'u da açık. Gist ADLARI yazılmaz, yalnızca sayı ve iki bilinen
    dosyanın varlığı yazılır.
    """
    liste = gh("/gists?per_page=100", token) or []
    veri_var = any(DATA_FILE in ((g or {}).get("files") or {}) for g in liste)
    push_var = any(PUSH_FILE in ((g or {}).get("files") or {}) for g in liste)
    print(f"teşhis: token {len(liste)} gist görüyor · "
          f"{DATA_FILE}: {'var' if veri_var else 'yok'} · "
          f"{PUSH_FILE}: {'var' if push_var else 'yok'}")

    for g in liste:
        files = (g or {}).get("files") or {}
        if PUSH_FILE not in files:
            continue
        push_ham, veri_ham = gist_oku(g["id"], token)
        GIST_ID[0] = g["id"]
        return push_ham, veri_ham
    return "", ""


GIST_ID = [None]     # gist_dosyalari bulduğu id'yi buraya bırakır (gönderim günlüğü yazmak için)


def gist_oku(gist_id, token):
    tam = gh("/gists/" + gist_id, token)          # liste içerikleri kırpabilir
    dosya = tam.get("files") or {}
    def oku(ad):
        f = dosya.get(ad) or {}
        if f.get("truncated") and f.get("raw_url"):
            return requests.get(f["raw_url"], timeout=25).text
        return f.get("content") or ""
    return oku(PUSH_FILE), oku(DATA_FILE)


def dakika(hhmm):
    s, d = hhmm.split(":")
    return int(s) * 60 + int(d)


def cron_dilimi(bugun, plan):
    """Bu koşuyu tetikleyen cron hangi dilim için kurulmuştu? (indeks ya da None)

    NEDEN: cron'lar ONCE_DK kadar önden kalkıyor, yani iki dilim birbirine
    ONCE_DK'dan yakınsa (23:00 ve 23:30 gibi) "şu ana en yakın dilim" tahmini
    iki koşuyu da aynı dilime yönlendirip bildirimi ikizleyebiliyor. GitHub
    `github.event.schedule` ile tetikleyen cron ifadesini veriyor; tahmin
    yerine onu kullanınca eşleşme kesin oluyor ve ikiz bildirim imkânsız.

    Elle çalıştırmada (workflow_dispatch) bu değişken boş; o zaman None döner
    ve eski "pencereye düşen en yakın dilim" mantığı devreye girer.
    """
    ifade = os.environ.get("CRON", "").strip()
    if not ifade:
        return None
    parca = ifade.split()
    if len(parca) < 2:
        return None
    try:
        dk_utc, sa_utc = int(parca[0]), int(parca[1])
    except ValueError:
        return None
    # cron UTC → TR (+3sa) → hedeflenen dilim (+ONCE_DK)
    hedef_dk = (sa_utc * 60 + dk_utc + 180 + ONCE_DK) % 1440
    for i, x in enumerate(bugun):
        if dakika(x[0]) == hedef_dk:
            return i
    # Bulunamadı. İki ayrı sebep var, karıştırılmasın:
    #   NORMAL — cron her gün kalkıyor ama o dilim bugün yok (12:15 antrenman
    #            cron'u Çarşamba da kalkar, Çarşamba "Dinlenme + uyku" ve
    #            yoklama sorulmaz). Sessiz geçilir.
    #   ARIZA  — dilim hiçbir günde yok, yani push.yml programdan ayrışmış.
    #            Bu sessiz kalırsa bildirim aylarca yanlış saatte gelir.
    if not any(dakika(x[0]) == hedef_dk for gun in plan.values() for x in (gun or [])):
        print(f"uyarı: '{ifade}' cron'u hiçbir gündeki dilime denk gelmiyor "
              "(push.yml ile index.html'deki program ayrışmış).")
        return "ARIZA"
    return "BUGUN_YOK"


def deger(veri, anahtar):
    """panel-data.json'daki bir anahtarın ÇÖZÜLMÜŞ değeri (yoksa None).

    Senkron biçimi {"data":{"d:x":{"v":"<JSON METNİ>","t":ms}}} — panelin
    localStorage'ı metin tutuyor, v de metin. 1 Ara'ya kadar bu fonksiyon yoktu
    ve cevaplanmis()/oneri_satiri() sarmalayıcıyı ({v,t}) okuyordu: "zaten
    işaretlenmiş" kontrolü hiç tutmuyordu, öneri hiç eklenmiyordu. Eski/elle
    yazılmış düz değerler de (sarmalayıcısız) kabul edilir.
    """
    d = (veri or {}).get("data") or {}
    r = d.get(anahtar)
    if isinstance(r, dict) and "v" in r and set(r.keys()) <= {"v", "t"}:
        r = r.get("v")
        if isinstance(r, str):
            try:
                return json.loads(r)
            except ValueError:
                return r
    return r


def cevaplanmis(veri, gun_anahtari, dilim):
    """Panelde bu dilim zaten işaretlenmişse bildirim gönderilmez."""
    yok = deger(veri, "d:yok:" + gun_anahtari) or {}
    if isinstance(yok, dict) and (str(dilim) in yok or dilim in yok):
        return True
    sched = deger(veri, "d:sched:" + gun_anahtari) or {}
    if not isinstance(sched, dict):
        return False
    return bool(sched.get(str(dilim)) or sched.get(dilim))


ONERI_TAZE_SAAT = 24


def oneri_satiri(veri):
    """Panelin yazdığı en öncelikli öneriyi döndürür; bayatsa boş string.

    Kurallar tarayıcıda çalışıyor (bkz. tasarım notu): panel açılmadan
    d:oneri güncellenmiyor. İki günlük bir öneriyi taze gibi göstermek
    "her gösterge gerçek veriye bağlı" kuralını çiğner, o yüzden 24 saatten
    eskisi bildirime hiç girmiyor.
    """
    try:
        o = deger(veri, "d:oneri") or {}
        liste = o.get("list") or []
        damga = o.get("t") or 0
        if not liste or not damga:
            return ""
        # Bozuk payload'da liste dict ya da diğer türde olabilir; önce tipini doğrula
        if not isinstance(liste, list) or len(liste) == 0:
            return ""
        ilk = liste[0]
        if not isinstance(ilk, dict):
            return ""
        yas_saat = (time.time() * 1000 - float(damga)) / 3600000
        if yas_saat > ONERI_TAZE_SAAT:
            return ""
        return str(ilk.get("bas") or "").strip()
    except (AttributeError, TypeError, ValueError, KeyError, IndexError):
        return ""


# ===== HATIRLATMA AYARLARI (1 Ara, mobil yenileme Aşama 5) =====
# Panelin Diğer ▸ Hatırlatmalar kartı d:hatAyar'a yazar; panel aynı ayarı
# panel-push.json'a 'ayar' olarak da koyar. Senkron verisi (d:hatAyar) daha
# taze olduğu için o önce okunur, yoksa push dosyasındaki 'ayar'.
#   antOnceDk : spor yoklaması dilimden kaç dk önce gitsin (0 = tam saatinde)
#   aksam     : akşam eksik kayıt özeti saati 'SS:DD' ('' = kapalı)
#   sessizBas / sessizSon : bu aralıkta HİÇBİR yoklama/özet gönderilmez
#   ust       : bir günde en fazla kaç bildirim (0 = sınırsız)
# Ayar hiç yoksa davranış eskisi gibidir: önce-dk 0, sessiz saat yok, sınır yok,
# akşam özeti KAPALI (kullanıcı açmadan yeni bildirim türü başlamasın).
AYAR_VARSAYILAN = {"antOnceDk": 0, "aksam": "", "sessizBas": "", "sessizSon": "", "ust": 0,
                   "uc": 1}   # uc: "Bugünün 3'ü" eksik kalırsa akşam hatırlat
# Akşam özeti push.yml'deki bu saatlere kurulu cron'larla gelir (dakika 1/31
# işaret: yoklama cron'ları 25/55'te). Panel de yalnızca bunları sunar.
OZET_SAATLERI = ("20:00", "20:30", "21:00", "21:30", "22:00", "22:30")
V27_BAS = "2027-01-04"   # index.html ile AYNI
UC_SAAT = "21:00"    # akşam özeti kapalıyken "Bugünün 3'ü" hatırlatma saati
AKSAM_BEKLE_DK = 155 # aksam.yml 20:00'de başlar, en geç özet 22:30
OZET_GEC_DK = 90     # özet bu kadar gecikirse gönderilmez (gece yarısına sarkmasın)


def _saat_mi(x):
    try:
        sa, dk = str(x).split(":")
        return 0 <= int(sa) <= 24 and 0 <= int(dk) < 60 and len(dk) == 2
    except (ValueError, AttributeError):
        return False


def ayar_normal(ham):
    """Eksik/bozuk alanı varsayılana çeker; dışarıdan gelen veriye güvenmez."""
    a = dict(AYAR_VARSAYILAN)
    if not isinstance(ham, dict):
        return a
    try:
        a["antOnceDk"] = max(0, min(120, int(ham.get("antOnceDk") or 0)))
    except (TypeError, ValueError):
        pass
    if ham.get("aksam") in OZET_SAATLERI:
        a["aksam"] = ham["aksam"]
    if _saat_mi(ham.get("sessizBas")) and _saat_mi(ham.get("sessizSon")) \
            and ham["sessizBas"] != ham["sessizSon"]:
        a["sessizBas"], a["sessizSon"] = ham["sessizBas"], ham["sessizSon"]
    if ham.get("uc") == 0:
        a["uc"] = 0
    try:
        a["ust"] = max(0, min(30, int(ham.get("ust") or 0)))
    except (TypeError, ValueError):
        pass
    return a


def ayar_oku(push, veri):
    v = deger(veri, "d:hatAyar")
    return ayar_normal(v if isinstance(v, dict) else (push or {}).get("ayar"))


def sessizde(ayar, su_an):
    """su_an (gün içi dakika) sessiz aralıkta mı? Aralık gece yarısını aşabilir
    (23:00-07:30). Başlangıç dahil, bitiş hariç."""
    if not ayar.get("sessizBas") or not ayar.get("sessizSon"):
        return False
    b, s = dakika(ayar["sessizBas"]) % 1440, dakika(ayar["sessizSon"]) % 1440
    if b < s:
        return b <= su_an < s
    return su_an >= b or su_an < s


def gunluk_kayit(push, gun_anahtari):
    """panel-push.json 'gonderim' alanı: bugün gönderilen bildirim etiketleri.
    Başka güne aitse boş sayılır."""
    g = (push or {}).get("gonderim") or {}
    if not isinstance(g, dict) or g.get("tarih") != gun_anahtari:
        return []
    return [str(x) for x in (g.get("liste") or [])]


def engel(ayar, su_an, liste, etiket):
    """Gönderimi engelleyen sebep (metin) ya da None."""
    if etiket in liste:
        return "bugün zaten gönderildi"
    if sessizde(ayar, su_an):
        return f"sessiz saat ({ayar['sessizBas']}-{ayar['sessizSon']})"
    if ayar.get("ust") and len(liste) >= ayar["ust"]:
        return f"günlük üst sınır doldu ({len(liste)}/{ayar['ust']})"
    return None


def gonderim_yaz(token, gun_anahtari, etiket):
    """Gönderilen bildirimi panel-push.json'a işler. Yazmadan hemen önce dosya
    yeniden okunur: panel arada planı tazelemiş olabilir, ezilmesin.
    Yazılamazsa (token salt okunur vs.) yalnızca log'a düşer — bildirim zaten
    gitmiştir; bedeli o gün sınır/ikizleme kontrolünün tutmaması."""
    if not GIST_ID[0]:
        return
    try:
        push_ham, _ = gist_oku(GIST_ID[0], token)
        push = json.loads(push_ham or "{}")
        liste = gunluk_kayit(push, gun_anahtari)
        if etiket not in liste:
            liste.append(etiket)
        push["gonderim"] = {"tarih": gun_anahtari, "liste": liste[-40:]}
        r = requests.patch(GITHUB_API + "/gists/" + GIST_ID[0], timeout=25, headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
        }, json={"files": {PUSH_FILE: {"content": json.dumps(push, ensure_ascii=False, indent=1)}}})
        r.raise_for_status()
        print(f"gönderim günlüğü: bugün {len(liste)} bildirim.")
    except Exception as e:
        print(f"gönderim günlüğü yazılamadı: {type(e).__name__}")


def eksik_kayitlar(oz, gun_anahtari, su_an, spor_var):
    """Akşam özeti satırları. Boş liste = eksik yok, bildirim gönderilmez.

    oz = panelin yazdığı d:gunOzet:
      {"tarih": "YYYY-AA-GG", "ogun": [[ad, dk|null, "yedi"|"atla"|""]],
       "su": [ml, hedefMl], "ant": {"plan": 0/1, "bitti": 0/1, "atla": 0/1}}
    KAYDEDİLMİŞ (yendi ya da atlandı) öğün listelenmez. Saati henüz gelmemiş
    öğün de eksik sayılmaz. Bugüne ait özet yoksa panel bugün hiç açılmamıştır:
    bu da gerçek bir bilgi (kayıt yok), uydurma değil.
    """
    if not isinstance(oz, dict) or oz.get("tarih") != gun_anahtari:
        return ["bugün panelde kayıt yok"] + (["antrenman"] if spor_var else [])
    out = []
    ogunler = []
    for o in oz.get("ogun") or []:
        if not isinstance(o, (list, tuple)) or len(o) < 3:
            continue
        ad, dk, durum = o[0], o[1], o[2]
        if durum in ("yedi", "atla"):
            continue
        if isinstance(dk, (int, float)) and dk > su_an:
            continue
        ogunler.append(str(ad))
    if ogunler:
        out.append(f"{len(ogunler)} öğün ({', '.join(ogunler)})")
    su = oz.get("su")
    if isinstance(su, (list, tuple)) and len(su) >= 2:
        try:
            ml, hedef = float(su[0]), float(su[1])
            if hedef > 0 and ml < hedef:
                f = lambda x: (f"{x / 1000:.2f}".rstrip("0").rstrip(".")).replace(".", ",")
                out.append(f"su {f(ml)} / {f(hedef)} L")
        except (TypeError, ValueError):
            pass
    a = oz.get("ant") or {}
    if isinstance(a, dict) and a.get("plan") and not a.get("bitti") and not a.get("atla"):
        out.append("antrenman")
    uc = uc_eksik(oz, gun_anahtari)
    if uc:
        out.append(f"günün planı ({', '.join(uc)})")
    return out


def uc_eksik(oz, gun_anahtari):
    """"Bugünün 3'ü"nden bitmeyenler (panel d:gunOzet.uc'a yazar). Bugüne ait
    kayıt yoksa panel açılmamış, yani üçü de duruyor demektir. 2027
    programında Cuma akşamı ve Cumartesi serbest: hatırlatma gitmez."""
    if gun_anahtari >= V27_BAS and dt.date.fromisoformat(gun_anahtari).weekday() in (4, 5):
        return []
    if not isinstance(oz, dict) or oz.get("tarih") != gun_anahtari:
        return ["Almanca", "para dersi", "kültür"]
    l = oz.get("uc")
    return [str(x)[:20] for x in l[:3]] if isinstance(l, list) else []


def ozet_hedefi(ifade):
    """Akşam özeti cron'u mu? Dakikası 1 ya da 31 olan cron'lar özet içindir
    (push.yml). Dönüş: hedef saat 'SS:DD' (TR) ya da None."""
    parca = (ifade or "").split()
    if len(parca) < 2:
        return None
    try:
        dk, sa = int(parca[0]), int(parca[1])
    except ValueError:
        return None
    if dk not in (1, 31):
        return None
    t = (sa * 60 + dk - 1 + 180) % 1440
    return f"{t // 60:02d}:{t % 60:02d}"


def aksam_hedefi(ayar):
    """Akşam bildiriminin saati ya da None (ikisi de kapalı)."""
    return ayar["aksam"] or (UC_SAAT if ayar["uc"] else None)


def ozet_gonder(token, push, veri, subs, gizli, simdi, hedef, zorla=False):
    """Akşam eksik kayıt özeti. Ayardaki saat bu cron'un saatiyse gönderir."""
    ayar = ayar_oku(push, veri)
    if not zorla and aksam_hedefi(ayar) != hedef:
        print(f"akşam özeti: bu cron {hedef} için, ayar "
              f"{aksam_hedefi(ayar) or 'kapalı'} — gönderilmedi.")
        return 0
    su_an = simdi.hour * 60 + simdi.minute
    gec = (su_an - dakika(hedef)) % 1440
    if not zorla and gec > OZET_GEC_DK:
        print(f"akşam özeti: cron {gec} dk gecikti — gönderilmedi.")
        return 0
    gun = simdi.strftime("%Y-%m-%d")
    etiket = "ozet-" + gun
    if not zorla:
        neden = engel(ayar, su_an, gunluk_kayit(push, gun), etiket)
        if neden:
            print(f"akşam özeti: {neden} — gönderilmedi.")
            return 0
    plan = push.get("plan") or {}
    js_gun = (simdi.weekday() + 1) % 7
    bugun = plan.get("t:" + gun) if ("t:" + gun) in plan else plan.get(str(js_gun))
    spor_var = any(len(x) > 3 and x[3] == "spor" for x in (bugun or []))
    oz = deger(veri, "d:gunOzet")
    yalniz_uc = not ayar["aksam"] and ayar["uc"]
    satir = uc_eksik(oz, gun) if yalniz_uc else eksik_kayitlar(oz, gun, su_an, spor_var)
    if not satir:
        print("akşam özeti: eksik kayıt yok — gönderilmedi.")
        return 0
    govde = json.dumps({
        "title": "Günün planı bitmedi" if yalniz_uc else "Akşam özeti · eksik kayıt",
        "body": ("Kalan: " + ", ".join(satir)) if yalniz_uc else " · ".join(satir),
        "tag": etiket,
        "url": "./index.html#uc" if yalniz_uc else "./index.html#ozet",
        "icon": "icon-192.png",
    }, ensure_ascii=False)
    basarili, olu = hepsine_gonder(govde, subs, gizli, ttl=3600)
    print(f"akşam özeti ({len(satir)} madde) — {basarili}/{len(subs)} cihaza gönderildi."
          + (f" ölü abonelik: {len(olu)}" if olu else ""))
    if basarili:
        gonderim_yaz(token, gun, etiket)
    return 0


def aksam_kosusu(token, push, veri, gizli):
    """aksam.yml: 20:00'de başlar, ayardaki saate kadar bekler, kayıtları
    TAZE okuyup gönderir. GitHub schedule'ı bu saatlerde 2-5 saat gecikiyor."""
    hedef = aksam_hedefi(ayar_oku(push, veri))
    if not hedef:
        print("akşam: kapalı.")
        return 0
    simdi = dt.datetime.now(IST)
    bekle = dakika(hedef) * 60 - (simdi.hour * 3600 + simdi.minute * 60 + simdi.second)
    if bekle > AKSAM_BEKLE_DK * 60:
        print("akşam: hedefe çok var (ortam bekleme süresi kurulu değil mi?) — çıkıldı.")
        return 0
    if bekle > 0:
        time.sleep(bekle)
        try:
            push_ham, veri_ham = gist_dosyalari(token)
        except Exception as e:
            print(f"gist okunamadı: {type(e).__name__}")
            return 1
        push = json.loads(push_ham or "{}")
        veri = json.loads(veri_ham) if veri_ham else {}
    return ozet_gonder(token, push, veri, push.get("subs") or [], gizli,
                       dt.datetime.now(IST), hedef)


def hepsine_gonder(govde, subs, gizli, ttl=1800):
    """JSON gövdeyi bütün aboneliklere yollar -> (başarılı, ölü). Yoklama ve
    borsa bildirimi (borsa_push.py) aynı yolu kullanır: VAPID iddiası ve
    ölü abonelik işleme tek yerde kalsın."""
    sub = os.environ.get("VAPID_SUB", "").strip() or VAPID_SUB_VARSAYILAN
    if not sub.startswith("mailto:"):
        sub = "mailto:" + sub
    vapid_claims = {"sub": sub}

    basarili, olu = 0, []
    for s in subs:
        try:
            webpush(
                subscription_info={"endpoint": s["endpoint"], "keys": s["keys"]},
                data=govde,
                vapid_private_key=gizli,
                vapid_claims=dict(vapid_claims),
                ttl=ttl,
            )
            basarili += 1
        except WebPushException as e:
            kod = getattr(e.response, "status_code", None)
            # 404/410: abonelik ölmüş (uygulama silinmiş, izin kaldırılmış)
            if kod in (404, 410):
                olu.append(s.get("endpoint", "")[:40])
            print(f"gönderilemedi ({kod}): {e}")
        except Exception as e:
            print(f"gönderilemedi: {e}")
    return basarili, olu


def gonder(saat, ad, dilim, tur, subs, gizli, gun_anahtari, oneri="", token="", once=0):
    """Yoklama bildirimi. Hem cron hem dış tetik buraya düşüyor.
    once > 0: antrenman hatırlatması dilimden önce gidiyor, soru değişir."""
    soru = f"{once} dk sonra" if once else "başladın mı?"
    govde = json.dumps({
        "title": ad,
        "body": f"{saat} · {soru}" + (f" · {oneri}" if oneri else ""),
        "tag": f"yok-{gun_anahtari}-{dilim}",
        "url": "./index.html" + HEDEF_KART.get(tur, ""),
        "icon": "icon-192.png",
    }, ensure_ascii=False)

    basarili, olu = hepsine_gonder(govde, subs, gizli)
    print(f"{ad} ({saat}) — {basarili}/{len(subs)} cihaza gönderildi."
          + (f" ölü abonelik: {len(olu)}" if olu else "")
          + (" · öneri eklendi" if oneri else ""))
    if basarili and token:
        gonderim_yaz(token, gun_anahtari, f"yok-{gun_anahtari}-{dilim}")
    return 0


def main():
    token = os.environ.get("PANEL_GIST_TOKEN", "").strip()
    gizli = os.environ.get("VAPID_PRIVATE", "").strip()
    # Hangisinin eksik olduğunu adıyla söyle: kurulum log'a tek bakışta anlaşılsın.
    eksik = [ad for ad, deger in (("PANEL_GIST_TOKEN", token),
                                  ("VAPID_PRIVATE", gizli)) if not deger]
    if eksik:
        print("secret tanımlı değil: " + ", ".join(eksik) + " — atlandı.")
        return 0

    try:
        push_ham, veri_ham = gist_dosyalari(token)
    except Exception as e:
        print(f"gist okunamadı: {e}")
        return 1
    if not push_ham:
        print("panel-push.json bulunamadı — panelden 'Telefon bildirimini kur' yapılmamış.")
        return 0

    push = json.loads(push_ham)
    veri = json.loads(veri_ham) if veri_ham else {}
    if os.environ.get("AKSAM", "").strip() == "1":
        return aksam_kosusu(token, push, veri, gizli)
    oneri = oneri_satiri(veri)
    subs = push.get("subs") or []
    plan = push.get("plan") or {}
    if not subs:
        print("kayıtlı cihaz yok.")
        return 0
    ayar = ayar_oku(push, veri)
    print(f"ayar: önce {ayar['antOnceDk']} dk · özet {ayar['aksam'] or 'kapalı'} · "
          f"sessiz {ayar['sessizBas'] or '-'}-{ayar['sessizSon'] or '-'} · "
          f"üst {ayar['ust'] or 'yok'}")

    # 403 BadJwtToken iki ayrı sebepten gelebiliyor: bozuk iddia ya da secret'taki
    # gizli anahtarın aboneliğin açık anahtarıyla eşleşmemesi. Ayırt etmek için
    # gizli anahtardan açık anahtarı türetip gist'tekiyle karşılaştır.
    kayitli = push.get("vapidPublic") or ""
    if kayitli:
        try:
            import base64
            from py_vapid import Vapid02
            from cryptography.hazmat.primitives import serialization
            ham = Vapid02.from_string(private_key=gizli).public_key.public_bytes(
                serialization.Encoding.X962,
                serialization.PublicFormat.UncompressedPoint)
            turetilen = base64.urlsafe_b64encode(ham).rstrip(b"=").decode()
            if turetilen == kayitli:
                print("anahtar kontrolü: secret abonelikle EŞLEŞİYOR.")
            else:
                print("anahtar kontrolü: EŞLEŞMİYOR — VAPID_PRIVATE secret'ı "
                      "aboneliğin açık anahtarına ait değil. Panelde bildirimi "
                      "kaldırıp yeniden kurmak ya da doğru gizli anahtarı "
                      "yazmak gerekiyor.")
        except Exception as e:
            print(f"anahtar kontrolü yapılamadı: {type(e).__name__}: {e}")

    simdi = dt.datetime.now(IST)
    zorla_ozet = os.environ.get("ZORLA", "").strip().lower() in ("1", "true", "yes")
    ozet_saat = ozet_hedefi(os.environ.get("CRON", ""))
    if os.environ.get("OZET", "").strip().lower() in ("1", "true", "yes"):
        # Elle deneme: ayardaki saat (kapalıysa şimdi) için, ZORLA ile pencere atlanır
        return ozet_gonder(token, push, veri, subs, gizli, simdi,
                           ayar["aksam"] or simdi.strftime("%H:%M"), zorla_ozet)
    if ozet_saat:
        return ozet_gonder(token, push, veri, subs, gizli, simdi, ozet_saat)
    # JS getDay(): Pazar 0 ... Cumartesi 6
    js_gun = (simdi.weekday() + 1) % 7
    # Tarihe bağlı ezme ('t:YYYY-AA-GG') haftagününü geçer. Panel bunları
    # yalnızca önümüzdeki 21 gün için yazıyor; yoksa haftagününe düşüyoruz.
    # Ayrı önek, eski bir planı okurken de bozulmamayı sağlıyor.
    tarih_anahtari = "t:" + simdi.strftime("%Y-%m-%d")
    # DİKKAT: "or" kullanılamaz. Muaf günün planı BOŞ LİSTE ve boş liste
    # Python'da falsy; "or" ile yazılsaydı muaf gün sessizce haftagünü
    # planına düşer ve bildirim yine giderdi.
    if tarih_anahtari in plan:
        bugun = plan[tarih_anahtari] or []
        print(f"o güne özel plan kullanıldı ({len(bugun)} dilim).")
    else:
        bugun = plan.get(str(js_gun)) or []
    if not bugun:
        print(f"bugün ({js_gun}) için yoklama dilimi yok.")
        return 0

    su_an = simdi.hour * 60 + simdi.minute
    # ZORLA: pencereyi ve "zaten işaretlenmiş" kontrolünü atlar. Zinciri
    # gerçek bir yoklama saatini beklemeden denemek için; günün en yakın
    # dilimini seçer.
    zorla = os.environ.get("ZORLA", "").strip().lower() in ("1", "true", "yes")
    def pencerede(i):
        bas = dakika(bugun[i][0])
        son = bas + GERI_DK
        if i + 1 < len(bugun):                 # sıradaki iş başlayınca kapan
            son = min(son, dakika(bugun[i + 1][0]))
        return bas - ILERI_DK <= su_an <= son

    tetik = os.environ.get("TETIK", "").strip()
    if tetik in ("workflow_dispatch", "repository_dispatch") and not zorla:
        # Dış zamanlayıcı: dakikası dakikasına geldiği için "şu anda başlayan
        # dilim" aranıyor. Dilimler birbirinden en az 30 dk uzak, bu dar
        # pencereye iki dilim birden düşemez.
        # Antrenman 'önce' ayarı: spor dilimi hem (saat - önce) hem saatin
        # kendisinde eşleşir. Dış zamanlayıcı yalnızca kurulu dakikalarda
        # tetikliyor (08:00/08:15/12:00/12:15); önce-saatinde tetik yoksa
        # bildirim eskisi gibi dilim saatinde gider. İkisi de varsa ikincisi
        # gönderim günlüğünden ('bugün zaten gönderildi') elenir.
        def hedef_dk(x):
            tur_ = x[3] if len(x) > 3 else ""
            once_ = ayar["antOnceDk"] if tur_ == "spor" else 0
            for t in ([dakika(x[0]) - once_] if once_ else []) + [dakika(x[0])]:
                if -(DIS_ONCE_RUTIN if tur_ == "rutin" else DIS_ONCE_DK) <= su_an - t <= DIS_GERI_DK:
                    return t
            return None
        adaylar = [x for x in bugun if hedef_dk(x) is not None]
        if not adaylar:
            print(f"{simdi:%H:%M} — dış tetik geldi ama şu an başlayan dilim yok "
                  "(zamanlayıcı bu dakika için kurulu olmayabilir).")
            return 0
        secilen = min(adaylar, key=lambda x: abs(su_an - hedef_dk(x)))
        saat, ad, dilim = secilen[0], secilen[1], secilen[2]
        tur = secilen[3] if len(secilen) > 3 else ""
        hedef_t = hedef_dk(secilen)
        once = max(0, dakika(saat) - hedef_t)
        gun_anahtari = simdi.strftime("%Y-%m-%d")
        if cevaplanmis(veri, gun_anahtari, dilim):
            print(f"{ad} ({saat}) zaten işaretlenmiş — bildirim gönderilmedi.")
            return 0
        neden = engel(ayar, su_an, gunluk_kayit(push, gun_anahtari),
                      f"yok-{gun_anahtari}-{dilim}")
        if neden:
            print(f"{ad} ({saat}) — {neden}, bildirim gönderilmedi.")
            return 0
        # Tetik dilimden birkaç dakika önce gelmişse dilim saatini bekle:
        # erken bildirim de geç bildirim kadar işe yaramaz.
        erken = hedef_t - su_an
        if erken > 0:
            print(f"{simdi:%H:%M} — dış tetik {erken} dk erken geldi, "
                  f"{hedef_t // 60:02d}:{hedef_t % 60:02d}'e kadar bekleniyor.")
            time.sleep(min(erken, DIS_ONCE_RUTIN) * 60)
        return gonder(saat, ad, dilim, tur, subs, gizli, gun_anahtari, oneri,
                      token, once)

    hedef = None if zorla else cron_dilimi(bugun, plan)
    if hedef == "BUGUN_YOK":
        # Bu cron her gün kalkıyor ama hedeflediği dilim bugün yok (12:15
        # antrenman cron'u Perşembe de kalkar, o gün antrenman yok).
        # TAHMİNE DÜŞÜLMEZ: 25 Ağustos'ta tam bu yüzden çift bildirim gitti —
        # 08:30 cron'u Çarşamba kalkıp "en yakın dilim" diye 08:00'i seçti ve
        # 08:00 cron'unun gönderdiğini ikinci kez gönderdi (08:40 + 08:58).
        print(f"{simdi:%H:%M} — bu cron'un dilimi bugün programda yok, "
              "yapılacak bir şey yok.")
        return 0
    if hedef == "ARIZA":
        # Saati programdan kalkmış cron (18:30, 21:30, 23:00 — 2027). Tahmin
        # başka dilimi yanlış saatte sorardı.
        return 0
    if hedef is not None:
        # Tetikleyen cron biliniyor: tahmin yok, dilim kesin.
        if not pencerede(hedef):
            gec = su_an - dakika(bugun[hedef][0])
            print(f"{simdi:%H:%M} — {bugun[hedef][0]} dilimi için kurulan cron "
                  f"{gec} dk gecikmeyle çalıştı; pencere ({GERI_DK} dk) kapanmış, "
                  "bildirim gönderilmedi. Bu saatte hatırlatmanın faydası yok.")
            return 0
        adaylar = [bugun[hedef]]
    else:
        adaylar = bugun if zorla else [x for i, x in enumerate(bugun) if pencerede(i)]
    if not adaylar:
        sonraki = [x[0] for x in bugun if dakika(x[0]) > su_an]
        print(f"{simdi:%H:%M} — penceredeki yoklama yok."
              + (f" Sıradaki dilim {sonraki[0]}." if sonraki else " Günün dilimleri bitti."))
        return 0
    # Birden fazlaysa şu ana en yakını.
    # Satır [saat, ad, dilim] ya da [saat, ad, dilim, tür]: tür panele sonradan
    # eklendi ve gist'teki plan ancak kullanıcı paneli açınca tazeleniyor,
    # o yüzden dördüncü alan OPSİYONEL okunuyor.
    secilen = min(adaylar, key=lambda x: abs(su_an - dakika(x[0])))
    saat, ad, dilim = secilen[0], secilen[1], secilen[2]
    tur = secilen[3] if len(secilen) > 3 else ""

    gun_anahtari = simdi.strftime("%Y-%m-%d")
    if zorla:
        print(f"ZORLA açık — pencere ve işaret kontrolü atlandı.")
    elif cevaplanmis(veri, gun_anahtari, dilim):
        print(f"{ad} ({saat}) zaten işaretlenmiş — bildirim gönderilmedi.")
        return 0
    else:
        # Sessiz saat, bildirim ANINA göre (uyku sonrası dilim saati) bakılır.
        neden = engel(ayar, max(su_an, dakika(saat)), gunluk_kayit(push, gun_anahtari),
                      f"yok-{gun_anahtari}-{dilim}")
        if neden:
            print(f"{ad} ({saat}) — {neden}, bildirim gönderilmedi.")
            return 0

    # --- dilim saatine kadar bekle -------------------------------------
    # Cron ONCE_DK önden kalkıyor. Gecikmediyse burada erkeniz; bildirimi
    # şimdi atmak "30 dk erken" demek olurdu, o yüzden dilim saatini bekliyoruz.
    # Gecikmişse bekle 0/negatif çıkar ve uyku hiç çalışmaz.
    bekle = dakika(saat) - su_an
    if zorla:
        bekle = 0
    if bekle > 0:
        # Emniyet kemeri: sapmış bir cron yüzünden saatlerce runner tutmayalım.
        bekle = min(bekle, ILERI_DK)
        print(f"{simdi:%H:%M} — {saat} dilimi için erken uyandık, "
              f"{bekle} dk beklenip tam saatinde gönderilecek.")
        time.sleep(bekle * 60)
        # Uyurken kullanıcı paneli açıp işi işaretlemiş olabilir: gist'i
        # yeniden okuyup son bir kez bak. Okunamazsa bildirimi yutma, gönder.
        try:
            _, veri_ham2 = gist_dosyalari(token)
            veri2 = json.loads(veri_ham2) if veri_ham2 else {}
            if cevaplanmis(veri2, gun_anahtari, dilim):
                print(f"{ad} ({saat}) beklerken işaretlendi — bildirim gönderilmedi.")
                return 0
        except Exception as e:
            print(f"uyku sonrası kontrol yapılamadı ({e}) — bildirim yine de gönderiliyor.")

    return gonder(saat, ad, dilim, tur, subs, gizli, gun_anahtari, oneri, token)


if __name__ == "__main__":
    sys.exit(main())
