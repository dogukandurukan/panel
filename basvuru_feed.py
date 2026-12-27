# -*- coding: utf-8 -*-
"""
basvuru_feed.py — iş başvurularını kullanıcının kendi maillerinden çıkarır.

Başvuru onayı, ret ve görüşme daveti mailleri okunur; aynı başvurunun mailleri
tek satırda birleşir. Sonuç repoya DEĞİL gizli gist'e yazılır (d:basvurular);
panel İş Başvuruları kartında Sheet ve elle girilen kayıtlarla birleştirir.

LinkedIn'e istek atılmaz (CLAUDE.md 7. kural): yalnız gelen kutusundaki
LinkedIn mailleri okunur. Log herkese açık: şirket adı BASILMAZ, yalnız sayı.
"""
import datetime as dt
import json
import re

import check_rejections as R

GUN = 180
EN_COK = 600
IST = dt.timezone(dt.timedelta(hours=3))

SORGU = (
    "newer_than:{gun}d -in:chats -in:sent (from:jobs-noreply@linkedin.com OR "
    'subject:"your application" OR subject:"for applying" OR '
    'subject:"application received" OR subject:"application confirmation" OR '
    'subject:"received your application" OR subject:"application update" OR '
    'subject:bewerbung OR subject:başvurunuz OR subject:başvurun)'
)

# Başvuru GİBİ görünen ama olmayanlar: tamamlanmamış form, davet/reklam,
# başvuru sonrası form talebi, belediye kaydı. Üyelik/kulüp başvuruları
# IS_SOZU ile elenir: iş sözcüğü de işe alım göndereni de yoksa alınmaz.
ATLA_KONU = re.compile(
    r"complete your application|update needed|love to see your application|"
    r"opportunity|finish your application|application (?:was )?viewed|"
    r"çözüm merkezi|nolu|visa application|vize|credit card|kredi|kvkk", re.I)
ATLA_METIN = re.compile(
    r"will not be submitted until|beyan formu|join the conversation|"
    r"flagged your application as (?:being )?incomplete", re.I)
IS_SOZU = re.compile(
    r"\b(?:position|role|job|recruit\w*|hiring|careers?|candida\w+|talent|vacancy|interview|opportunity|applicants?|"
    r"stelle|pozisyon\w*|mülakat\w*|işe alım|özgeçmiş|kariyer|insan kaynakları)\b", re.I)

UC = r"\s*(?:[!.✨🎉*]+\s*)?$"
# (kalıp, grup sırası). s = şirket, p = pozisyon.
KONU = [
    re.compile(r"^(?P<p>.{4,90}?) [-–|] confirmation of your application" + UC, re.I),
    re.compile(r"your application was sent to (?P<s>.+?)" + UC, re.I),
    re.compile(r"application (?:to|for) (?:the )?(?P<p>.+) at (?P<s>.+?)" + UC, re.I),
    re.compile(r"for applying (?:for|to) (?:the )?(?P<p>.+) at (?P<s>.+?)" + UC, re.I),
    re.compile(r"for applying (?:to|at|with) (?P<s>.+?)" + UC, re.I),
    re.compile(r"application (?:to join|to|at|with) (?P<s>.+?)" + UC, re.I),
    re.compile(r"bewerbung bei (?P<s>.+?)" + UC, re.I),
    re.compile(r"^(?P<s>[^:]{2,50}?) [-–|] .*your application(?: as (?P<p>.+?))?(?: update)?" + UC, re.I),
    re.compile(r"application as (?P<p>.+?)" + UC, re.I),
    re.compile(r"bewerbung als (?P<p>.+?)" + UC, re.I),
]
ROL_SON = r"(?:position|role|job|opportunity|vacancy|opening)\b"
METIN_ROL = [
    re.compile(r'application (?:as|for) (?:the )?["“”„](?P<p>[^"“”\n]{3,90})["“”]', re.I),
    re.compile(r"applying to (?P<p>[^\n]{3,90}?) at ", re.I),
    re.compile(r"\b(?:for|in|to|as) (?:the |our |a )?(?:role of |position of )"
               r"(?P<p>[^\n.,!?]{3,90}?)(?= and | at |[.,!?\n]|$)", re.I),
    re.compile(r"\bopen position as (?P<p>[^\n.!?]{3,90}?)(?=[.!?\n]|$)", re.I),
    re.compile(r"\bthe position (?P<p>[^\n.,!?]{3,90}?) (?:has been|at |is )", re.I),
    re.compile(r"\b(?:for|in|to|regarding|as) (?:the |our |a )(?P<p>[^\n.!?]{3,90}?) " + ROL_SON, re.I),
]
# check_rejections'taki kalıplara ek: gerçek retlerde görülen, orada olmayanlar
EK_RET = ("unable to get to know everyone", "going to have to reject",
          "have to reject", "can not consider you", "not to proceed with your",
          "not to move forward with your", "has been filled", "we regret",
          "not to continue with your", "leider", "haben uns für andere",
          "not be able to offer you", "not able to offer you")
GORUSME = ("invite you to an interview", "invite you to a call",
           "invite you for an interview", "schedule an interview with you",
           "like to schedule a call", "like to schedule an interview",
           "mülakata davet", "görüşmeye davet", "einladung zum gespräch")
KOSUL = re.compile(r"\b(?:if|should|unless|in case|may|might|once|when|falls|wenn|eğer)\b", re.I)


def _temiz(s, n):
    s = re.sub(r"[*\"“”„]+", " ", s or "")
    return re.sub(r"\s+", " ", s).strip(" -–|,:;")[:n].strip()


def _sirket_temiz(s):
    """İki dilli konu ("X / Deine Bewerbung bei X"), borsa kodu, ATS adı ve
    "Kişi - Şirket" gönderen kalıbını şirket adına indirir."""
    s = re.sub(r"\*", " / ", s)
    s = re.split(r"\s+/\s+|\s+Vielen Dank\b|\s+Deine Bewerbung\b", s.strip(" /*"))[0]
    s = re.sub(r"\s*\((?:NASDAQ|NYSE|BIST)[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"(?i)\s+-\s+(?:personio|greenhouse|workable|lever|ashby)$", "", s)
    e = re.match(r"^([^\W\d_]+ [^\W\d_]+) - (.{3,})$", s)
    if e and R._kisi_adi_mi(e.group(1)):
        s = e.group(2)
    return _temiz(s, 60)


def _cumleler(metin):
    # HTML satırları cümleyi bölebiliyor: satır sonu cümle sonu sayılmaz.
    return re.split(r"(?<=[.!?])\s+", R._ac(re.sub(r"\s+", " ", metin)))


def durum_bul(m):
    # LinkedIn ret mailinin METNİNDE ret yazmayabiliyor; şablon adı kesin.
    if "application_rejected" in m["ham"]:
        return "Ret"
    for c in _cumleler(m["metin"][:6000]):
        if any(t in c for t in EK_RET) or any(t in c for t in R.REJECTION_TERMS):
            if not KOSUL.search(c) or re.search(r"unfortunately|leider|regret|maalesef", c):
                if not any(k in c for k in R.CONDITIONAL_CUES):
                    return "Ret"
    for c in _cumleler(m["metin"][:6000]):
        if any(t in c for t in GORUSME) and not KOSUL.search(c):
            return "Görüşme"
    return "Bekliyor"


def coz(m):
    """Mail -> {s, p, durum, gun, ts} ya da None (başvuru değil)."""
    konu = re.sub(r"^\s*(?:re|fwd?|ynt|aw)\s*:\s*", "", m["konu"], flags=re.I)
    konu = konu.strip(" *")
    if (ATLA_KONU.search(konu) or ATLA_METIN.search(m["metin"][:4000])):
        return None
    linkedin = "@linkedin.com" in m["kimden"].lower()
    s = p = ""
    for k in KONU:
        e = k.search(konu)
        if e:
            g = e.groupdict()
            s, p = g.get("s") or "", g.get("p") or ""
            break
    else:
        if linkedin:
            return None        # LinkedIn'in başka bir iş maili (öneri vb.)
        if not re.search(r"\b(?:application|applying|bewerbung|başvurun(?:uz)?)\b", konu, re.I):
            return None
    if not s and not linkedin:
        s = _gonderen_sirket(m["kimden"])
    if linkedin and not p:
        p = _linkedin_rol(m["metin"], s)
    if not p:
        for k in METIN_ROL:
            e = k.search(m["metin"][:2500].replace("\n", " "))
            if e and not re.search(r"\b(?:you|your|we|our|this|time|team(?! lead)|interest)\b", e.group("p"), re.I):
                p = e.group("p")
                break
    s = _sirket_temiz(s)
    p = _temiz(re.sub(r"(?i)\s+(?:role|position|job)$", "", _temiz(p, 100)), 90)
    p = re.sub(r" at [A-ZÇĞİÖŞÜ][^,]*$", "", p)
    if not s:
        return None
    # Türkçe/genel konularda iş bağlamı şart: "başvurunuz alındı" her kurumda var.
    if not linkedin and not any(k in m["kimden"].lower() for k in ATS_KOK) \
            and not IS_SOZU.search(m["metin"] + " " + konu + " " + re.sub(r"[@._-]", " ", m["kimden"])):
        return None
    if re.search(r"(?i)başvurun", konu) and not re.search(
            r"(?i)pozisyon|işe alım|kariyer|\baday\b|özgeçmiş|insan kaynakları", m["metin"]):
        return None
    gun = dt.datetime.fromtimestamp(m["ts"] / 1000, IST).strftime("%Y-%m-%d")
    return {"s": s, "p": p, "durum": durum_bul(m), "gun": gun, "ts": m["ts"]}


ATS_KOK = ("greenhouse", "workable", "ashbyhq", "lever", "recruitee", "personio",
           "smartrecruiters", "teamtailor", "myworkday", "icims", "jobvite")


def _gonderen_sirket(kimden):
    """Konuda şirket yoksa gönderenden. Personio'da firma adres kısmında."""
    e = re.search(r"([\w.+-]+?)-jobs@(?:[\w-]+\.)*personio\.", kimden, re.I)
    if e:
        return e.group(1).replace("-", " ")
    s = (R.sirket_cikar(kimden) or "").split("/")[0]
    s = re.sub(r"(?i)^.* from ", "", s)
    s = re.sub(r"\s*\([A-Z]{2}\)\s*$", "", s)
    return "" if any(k in s.lower() for k in ATS_KOK) else s


def _linkedin_rol(metin, sirket):
    """Onay mailinde rol, "sent to X" satırından sonraki ilk satır; altında
    yine şirket adı var — bu eşleşme yoksa rol uydurulmaz."""
    sat = [x for x in metin.split("\n") if x.strip()]
    for i in range(1, min(len(sat), 40)):
        if sat[i].strip().lower().startswith(sirket.lower()) and \
                "application" not in sat[i - 1].lower() and len(sat[i - 1]) < 100:
            return sat[i - 1].strip()
    return ""


SIRKET_SON = re.compile(
    r"\b(?:gmbh|inc|ltd|llc|ag|se|bv|corp|co|io|com|de|a ?ş|the|team|group|global)\b")


def _kucult(t):
    return (t or "").replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")


def sirket_anahtar(s):
    t = re.sub(r"[^\w]+", " ", _kucult(s))
    return re.sub(r"\s+", " ", SIRKET_SON.sub(" ", t)).strip() or t.strip()


def rol_anahtar(p):
    t = re.sub(r"\([^)]*\)", " ", _kucult(p))
    t = re.sub(r"\ball genders?\b|\b[mfwdx](?:/[mfwdx])+\b", " ", t)
    return re.sub(r"\s+", " ", re.sub(r"[^\w]+", " ", t)).strip()


def _ayni_sirket(a, b):
    if a == b:
        return True
    k, u = sorted((a, b), key=len)
    return len(k) >= 4 and (u + " ").startswith(k + " ")


def _ayni_rol(a, b):
    return a == b or (min(len(a), len(b)) >= 8 and (a in b or b in a))


def birlestir(olaylar):
    """Zaman sıralı mail olayları -> başvuru listesi (yeniden eskiye)."""
    out = []
    for o in sorted(olaylar, key=lambda x: x["ts"]):
        sa, ra = sirket_anahtar(o["s"]), rol_anahtar(o["p"])
        aday = [b for b in out if _ayni_sirket(b["_s"], sa)]
        es = None
        if ra:
            es = next((b for b in reversed(aday) if b["_r"] and _ayni_rol(b["_r"], ra)), None)
            # aynı başvurunun rol yazmayan maili: 3 gün içindeki onay ya da ret
            es = es or next((b for b in reversed(aday) if not b["_r"] and
                             (o["ts"] - b["_ts"] < 3 * 864e5 or o["durum"] == "Ret")), None)
        elif aday:
            acik = [b for b in aday if b["durum"] != "Ret"]
            if o["durum"] != "Bekliyor":
                es = acik[-1] if len(acik) == 1 else (aday[-1] if not acik else None)
                if es is None and len(acik) > 1:
                    es = acik[0]           # hangisi belirsiz: en eskisi kapanır
            elif o["ts"] - aday[-1]["_ts"] < 3 * 864e5:
                es = aday[-1]
        # Ret almış rol için 3 günden sonra gelen yeni onay = yeniden başvuru
        if es and es["durum"] == "Ret" and o["durum"] == "Bekliyor" \
                and o["ts"] - es["_son"] > 3 * 864e5:
            es = None
        if es:
            if not es["p"] and o["p"]:
                es["p"], es["_r"] = o["p"], ra
            if o["durum"] != "Bekliyor" and es["durum"] != "Ret":
                es["durum"], es["guncel"] = o["durum"], o["gun"]
            es["_son"] = o["ts"]
        else:
            out.append({"s": o["s"], "p": o["p"], "gun": o["gun"],
                        "durum": o["durum"], "guncel": o["gun"],
                        "_s": sa, "_r": ra, "_ts": o["ts"], "_son": o["ts"]})
    out.sort(key=lambda b: -b["_ts"])
    return [{k: v for k, v in b.items() if k[0] != "_"} for b in out]


def main():
    import gist_io
    import gmail_ortak as G
    try:
        mailler, eksik = G.oku(SORGU.format(gun=GUN), EN_COK)
    except Exception as e:
        # Yazma: gist'teki son iyi liste ve onun tarihi kalsın.
        print(f"basvuru: HATA {type(e).__name__} — önceki liste korundu")
        return 1
    olaylar = [x for x in map(coz, mailler) if x]
    liste = birlestir(olaylar)
    d = {"v": 1, "zaman": dt.datetime.now(IST).strftime("%Y-%m-%d %H:%M"),
         "gunSayisi": GUN, "liste": liste}
    print(gist_io.yaz("d:basvurular", json.dumps(d, ensure_ascii=False)))
    ret = sum(b["durum"] == "Ret" for b in liste)
    print(f"basvuru: {len(mailler)} mail okundu ({eksik} okunamadı), "
          f"{len(olaylar)} başvuru maili, {len(liste)} başvuru, {ret} ret")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
