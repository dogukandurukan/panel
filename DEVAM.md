# Panel — devir notu · 16 Eylül 2026

Kalıcı kurallar `CLAUDE.md`'de (repo public, uydurma gösterge yok, tek dosya,
iki tema, LinkedIn otomasyonu yok). **Bu dosya: panel bugün ne durumda, sırada
ne var, neye dokunulmayacak.** Oturum oturum anlatı git geçmişinde — commit
mesajları ayrıntılı, `git log --oneline` ile bak.

**Kullanıcı paneli 31 Ağustos 2026'da ciddi kullanmaya başladı.** Artık
geliştirme değil, gerçek veri var. Deneme kaydı bırakma, bırakırsan temizle.

## ⏳ TARİHİ GEÇECEK ŞEYLER — önce buna bak

| Ne | Ne zaman | Yapılacak |
|---|---|---|
| **Kültür derinliği** | **6 Ekim** | Dört listede 44'er kayıt var, sonrası boş. Listeler artık **`kultur.json`**'da (16 Eyl'de taşındı) — yeni derinlik oraya yazılır, `index.html` büyümez. |

**Sakatlık uyarlaması 12 Eylül'de BİTTİ** (11 Eyl'de kullanıcı bildirdi).
15-22 Eylül kayıtları `EX_OVR`'dan silindi, 15 Eylül Salı'dan itibaren normal
`WK` işliyor. Geçmiş günler (10-12 Eyl) duruyor — silinseydi o günlerin
tikleri yanlış programla eşleşirdi. Kalıpları geri gerekirse:
`git show 237feca^:index.html` (KOSU_CORE, LOWER_MAKINE).

**Sağlık kuralı (9 Eyl'de eklendi, duruyor):** programı etkileyen KISIT
yazılır, sebebi yazılmaz. Depo herkese açık; sağlık bilgisi 1. kuralın
yasakladığı kişisel verinin en hassas türü ve git geçmişi kalıcı.

---

## 0g. 28 ARALIK — Antrenman çubuğu

- Alt çubuğun iPhone'da yukarı kayması: seans ekranında kaydırma `.wrap`'e alındı.
  29 Ara ekran görüntüsünde alt çubuk yerindeydi; üst sekme şeridi 10 px aşağı
  yapışıyordu, üst dolgu kaldırıldı ve başlık seansta gizlendi.
- Çubukta "Sonraki" satırı; dokununca kalan hareketler listesi açılır.
- Sağlık › Genel › Bakım: satırlarda "Nasıl" (cilt sabah/akşam, çene ve boyun, ayak
  bileği adımları, `BAKIM_NASIL`). Ada göre eşleşir, kayıt biçimi değişmedi.

## 0f. 27 ARALIK — Derin dersler ve parolalı not yedeği

- AI: 17 ders (3'ü adımlı proje), derslerde örnek, sık hatalar, 4 soru. Danışmanlık
  bölümüne keşif görüşmesi ve teklif eklendi.
- Gitar: 13 ders, adım adım çalışma; akor şekli, vuruş, süre, metronom, hız kaydı.
- Inner World › Notlar: isteğe bağlı parolalı yedek. Parola kaybolursa yedek açılmaz;
  yazıların açık olduğu cihazdan yeni parola konabilir.
- Gerçek telefonda denenmedi: metronom sesi (sessiz mod susturur) ve iPhone'da şifreleme.
- Sırada olabilir (onay ister): aynı derinlik İngilizce ve DJ için.

## 0e. 27 ARALIK — V2, Aşama 5 (son aşama)

- Gelişim › Inner World: haftanın sorusu, temalar, notlar, dosyaya alma.
- Bugün › Doremi satırı: dünün özeti; dokununca günün odağı, öneri, hafta.
- V2 planı bitti. Açık fikirler (onay ister): Doremi'ye
  yapay zekâ, dersleri günün planına almak, yeni ders içeriği.

## 0d. 27 ARALIK — V2, Aşama 4

- Gelişim artık Genel ile açılır: sıradaki ders, haftanın planı, ilerleme.
- Kültür: Keşfet / Kitap / Film / Müzik / Deneyim. Eski kartlar türüne göre
  ilgili bölmede (`KU_KART`), hiçbiri silinmedi.
- Dersler 6 (AI) ile 18 hafta (diğerleri) yeter; sonra yeni içerik gerekir.

## 0c. 27 ARALIK — V2, Aşama 3

- Sağlık artık Genel ile başlar (antrenman gününde menü yine Antrenman'ı açar):
  haftanın 3 halkası, ölçümler, bakım listesi, isteğe bağlı sayaç, yarışlar.
- Para: Genel, Harcama (eski kart aynen), Bütçe. Tutarları kullanıcı girer.

## 0b. 27 ARALIK — V2, Aşama 2

- Projeler sekmesi Hafta ekranıyla açılır: tarihli program, günün görevleri,
  kayıtlardan dolan en fazla 6 hafta hedefi. Proje kartlarında görev halkası.
- 2027: 9 sayaç, 1 Ocak'tan itibaren sayar.

## 0a. 27 ARALIK — V2, Aşama 1

- Menü: Bugün / Projeler / Sağlık / Gelişim / Diğer. Eski `antrenman` ve
  `beslenme` adları `TAB_ESKI` ile Sağlık'ın alt sekmesine gider.
- Bugün: selam + 3 sayı, yeşil Sıradaki kartı, 5 satırlık plan; gerisi kapalı
  bölümlerde. Hiçbir kart silinmedi.
- 4 Ocak 2027 programı tarihli. `push.yml`'de 18:30, 21:30 ve 23:00 cron'ları
  4 Ocak'tan sonra boşa çalışır (sessiz çıkar), sonra silinebilir.
- 08:30 sabah rutini bildirimi 08:15 dış tetiğiyle gelir (`DIS_ONCE_RUTIN`).
- Sonraki aşamalar kullanıcının ayrı onayını bekliyor.

## 0. 14 ARALIK — operasyon merkezi, Phase 1

- **Görev ve proje:** her kayıt kendi anahtarında — `d:g:<id>`, `d:p:<id>`,
  `d:opsAyar` (günlük kapasite, haftanın gününe göre proje). Senkron anahtar
  başına çalıştığı için iki cihaz aynı anda ekleyebilir. Kayıt silinmez:
  görev iptal edilir, proje arşivlenir.
- **Proje adı, plan, iş bilgisi REPOYA GİRMEZ** (kod, test, commit, bu dosya).
  Plan özel bir JSON'dan Projeler ▸ Düzen ve aktarım ile alınır.
- Saf mantık `OPS-SAF` bloğunda (`opsAyristir` kural tabanlı Türkçe ayrıştırıcı,
  `opsGunPlanla`, `opsIceAktar`), test `tests/js/ops.test.mjs`. Geriye bakan
  regex kullanma: eski iOS Safari bütün script'i düşürür.
- Eski `d:tasks` listesi yeni sisteme TAŞINMAZ (kullanıcı istemedi): ekranda
  gösterilmez, kayıt silinmez.
- **Senkron:** `syncPush` önce okuyup birleştiriyor (eskiden uzaktaki yeni kaydı
  ezebiliyordu). Yalnızca görev/proje değiştiyse sayfa yenilenmez.
- **E-posta yaz** (`opsMailAc`): taslak görevde `eposta` alanında. Öneri şablon
  (`opsMailOner`), yapay zekâ değil. Panel göndermez; `mailto:` ile mail
  uygulamasını açar. "Gönderdim" → yanıt bekliyor + 5 gün sonra `takip`.
- **Günüm** (`opsSaatCiz`): `d:gun:<tarih>` saat saat plan; saati olan görevler
  kopyalanmadan gösterilir, haftalık programdan doldurulabilir.
- **Ortak kaynak (Phase 2):** girişim görevlerinin tek kaynağı özel bir depodaki
  GitHub Issues (`d:opsAyar.depo`). Biçim `opsGhOku`/`opsGhYaz`; kurallar o
  deponun AGENTS.md'sinde, değişirse ikisi birlikte değişir. `d:gh` = cihazın
  önbelleği + gönderim sırası (SYNC_SKIP). Önce çekilir sonra gönderilir; aynı
  alan iki yerde değiştiyse kullanıcıya sorulur. Bağlanınca eski `d:g:` kopyası
  gösterilmez, silinmez (eşleşme `Kimlik` satırıyla).
- **GitHub'a gitmeyenler:** kişisel projeler, kişi/iletişim (`d:gx:<id>`), e-posta
  metni (`d:eposta`, senkrona da girmez, yalnız o cihaz).
- Ajan yorumları `KARAR|RAPOR|ENGEL (Ad): …` proje geçmişine düşer; projenin
  geneli `tur:gunluk` etiketli Issue'da.
- **Antrenman akışı (15 Ara):** sabit alt çubukta tek ana düğme = sıradaki adım
  (seti kaydet → sıradaki harekete geç → bitir) + dinlenme sayacı. Dinlenme
  süresi harekete göre (`dinlenVarsayilan`), kullanıcının seçtiği `d:dinlen`.
  Unutulan seans son setin saatiyle biter (`bitisSaati`), Bugün hatırlatır.
- **Sırada:** 3 Gmail taslağı + takvim (girişli küçük sunucuyla; anahtar hâlâ
  tarayıcıda), 4 brifing, 5 finans.

---

## 0a. 10 KASIM — antrenman seçimi + alt sekmeler

- **Antrenman türü güne göre seçilebilir.** `d:antSec` {tarih:tür} (senkronlu);
  `ANT_TUR` upper/lower/pull/push/legs/aktivite/off → `WK` kaydı. Öncelik:
  muaf > seçim > `EX_OVR` > haftagünü (`gunProg`, `progEzme`). Antrenman
  kartında tür düğmeleri, 14 gün listesinde her güne seçici. Sabah rutini de
  türü izliyor (`MORNING_TUR`, `morningBugun`); etiket listeden türüyor.
- **Alt sekmeler.** Bugün ▸ Kalan · Program · Yapılacak · Harcama · Yoklama
  (Şimdi + Sıradaki üstte sabit; Kalan kartı .pinned'e taşındı); Takip ▸
  Antrenman · İlerleme · Sağlık · Para · Öğrenme; Keşif ▸ Kariyer · Gelen ·
  Piyasa · Gündem · Kültür. `ALT_SEKME` CSS seçicileriyle eşler. Gizleme
  **`.alt-gizli` sınıfıyla** — `hidden` DEĞİL, çünkü kart yönetimi
  (`kartCfg.gizli`) kartların hidden'ını her çizimde yeniden yazıyor. Seçim
  cihaz başına `d:altSekme` (SYNC_SKIP). `tabAc` gizli alt sekmedeki karta
  giderken onu da açar. Yeni grup/kart eklersen `ALT_SEKME`'ye yaz.
- **HUD teması açıldı** (kullanıcı "çok siyah" dedi): lacivert-gri yüzeyler.

## 0c. 11 KASIM — teknik sinyaller

Kullanıcı tradermonty/claude-trading-skills'i gösterdi; emir vermiyor, ABD +
ücretli API ağırlıklı. `technical-analyst` yaklaşımı **kural tabanlı** olarak
uyarlandı (kullanıcı seçti; model yok, ANTHROPIC_API_KEY gerekmez).
- `teknik.py` — trend (20/50 ort.), kesişim (son 3 gün), 20 gün zirve/dip
  kırılımı (hacim ≥1.5× teyit), RSI (trendin tersine puan vermez). Puan ≥2
  'olası alım', ≤-2 'olası satış'. Testler `tests/test_teknik.py`.
- `panel_feed.py` — BIST evreni (36) + ABD (5) taranır → borsa.json
  `sinyaller` (≤8) + `sinyalTarama`; izleme satırlarına `teknik`.
- `borsa_push.py` — feed.yml'nin son adımı (continue-on-error), hafta içi
  09:00/14:00 özet push; `push_feed.hepsine_gonder` ortak. `#borsa` →
  Keşif › Piyasa › Teknik Sinyaller kartı. Elle test: feed'i `zorla` ile çalıştır.
- **Tavsiye değil** ibaresi kartta ve bildirimde duruyor — kaldırma.
- Otomatik emir YOK (kullanıcıyla konuşuldu: BIST'te bireysel API yok, repo public).
- **Zamanlama:** GitHub schedule borsa-feed'i geciktiriyor/atlıyor (11 Kas hiç
  çalışmadı; ilk gerçek push elle tetikle 15:05'te 1/1 cihaza gitti).
  Çözüm kullanıcıya iş bırakmadan: cron-job.org push.yml'yi zaten 08:00/08:15/
  12:00/12:15'te tetikliyor; push.yml'nin 'borsa feed'i zamanla' adımı 08:15
  ve 12:15 tetiğinde feed.yml'yi `hedef=09:00/14:00` ile başlatıyor (GITHUB_TOKEN,
  actions: write), feed checkout'tan önce o saate kadar uyuyor. Schedule
  koşusu veri günceller, push ATMAZ. cron-job.org saatleri değişirse
  push.yml'deki 0810-0830 / 1210-1230 pencerelerini güncelle.

## 0. SIRADA NE VAR (24 Eyl)

**Kullanıcı bekliyor: bir iş.**

1. ✅ **LinkedIn uyarı ilanları doğrulandı (24 Eyl).** Kullanıcı panelde baktı:
   bilgiler geliyor, ilanlar düzgün. Sapma görürse dönecek; düzeltme yeri
   `ilanlari_ayikla` / `sirket_konum` (+ tests/test_linkedin_feed.py).
2. **Jooble anahtarı.** Entegrasyon hazır ve test edildi; kullanıcı
   jooble.org'dan ücretsiz anahtarı alıp `JOOBLE_API_KEY` secret'ı olarak
   ekleyecek, sonra jobs-feed elle çalıştırılacak. Anahtar gelene kadar TR
   kovası yalnızca LinkedIn ilanlarıyla dolar.

**Sonraki adım fikirleri (kullanıcı onayı bekler):** Jooble sorgularını
(`JOOBLE_SORGULAR`) gelen sonuçlara göre ayarlamak; LinkedIn ilanlarının
Türkiye dışı olanlarını da (Berlin vb.) ilgili kovaya koymak; gmail-feed
sıklığını düşürmek (şu an 5×/gün, LinkedIn ayrıştırması da o koşularda).

**Bekleyen eski işler:** bulk/cut faz anahtarı (§2 C1), harcama kategorileri
(C2), yürüyüş/adım Kestirmesi (kullanıcı kuracak), kültür derinliği 6 Ekim.

---

## 0b. MOBİL YENİDEN TASARIM (16 Eyl)

Konsept görseli hedef alınarak kabuk değişti. **Aşağıdaki §1'deki "iki sekme /
sabit şerit" anlatımı ESKİ yerleşimdir**; kartların kendisi, id'leri ve
render'ları aynı, yalnızca yerleri değişti.

- **Üç bölüm:** `#tabBugun` / `#tabTakip` / `#tabKesif` (`tabGec('bugun'|'takip'|'kesif')`).
  Mobilde (<760 px) alt menü + safe-area, masaüstünde üstte yapışkan sekme.
  Açılış HER ZAMAN Bugün; `d:tab` yazılıyor ama okunmuyor. Eski 'spor'/'dunya'
  değerleri takip/kesif'e çevriliyor.
- **Bugün:** Şimdi / Sıradaki / Bugün kalan / bağlamsal öneriler (`renderBugun`,
  `bugunTazele`). Yeni veri YOK: SLOTS + gunSched + d:yok + d:sched + d:tasks.
  Altında eski sabit şeridin kartları (Program, Yapılacaklar, Harcadıkların, Yoklama).
- **Takip:** Sağlık (`gridSaglik`) · Performans (`gridPerf`) · İlerleme · Para ·
  Kariyer · Öğrenme. **Keşif:** Gelen kutusu · Piyasalar (`gridPiyasa`) · Gündem ·
  Kültür · İş ilanları. Ajan Telemetrisi → Kartlar düğmesiyle açılan `#sistemBox`.
- **Kart sırası:** `GRIDLER` artık grup gridleri. Yeni gridin kaydı yoksa eski
  `d:kartlar.sira.gridSpor/gridDunya` birleşik sırası uygulanıyor (yeniden yazılmıyor).
- **Hızlı Kayıt** (`+ Kayıt`, `qkAc(ekran)`): tek yazma yolları ayrıştırıldı —
  `harcamaEkle`, `bwKaydet`, `suAyarla`, `uykuKaydet`, `ogunPorsiyon`,
  `basvuruEkle`. Kart da sheet de bunları çağırıyor; **yeni kayıt eklerken
  paralel yazma yolu açma.**
- **Antrenman Modu:** `sess.on` iken `renderSess` tam ekran `#ssTam`'a çiziyor.
  Kayıt mantığı aynı (`sessSetKaydet`). Son set 8 sn geri alınabilir
  (`sessGeriAl`: d:sess, d:wtlog, d:ex, d:prog, d:vol önceki hâline).
- **sSet sırası değişti:** önce yerel yazım, sonra `touchKey` (try içinde) —
  senkron hatası kaydı engellemesin.
- **Tokenlar:** `--surface-0/1/2 --text-primary/secondary --accent --on-accent
  --success --warning --danger --focus-ring`. Eski `--paper --card --ink --muted
  --up --down` bunların alias'ı; HUD yalnızca semantik tokenları eziyor. Cyan
  parlama yalnızca `.card.aktif`.
- **Mobilde input font-size 16px!important** (iOS zoom). Büyük sayı kutuları
  (`.ss-num`, `.qk-tutar input`) ayrıca ezildi — yeni büyük input eklersen aynısı.

**16 Eyl akşam, kullanıcı isteğiyle:** (1) Bugün'deki "Almanca çalış" artık
popup: `qkAc('almanca')` Takip'teki `#quizBox` ve `#germanList` DÜĞÜMLERİNİ
sheet'e taşıyor, kapanınca geri koyuyor (`qkDugumTasi`/`qkDugumleriGeriKoy`) —
ikinci quiz yok. (2) Keşif'in en üstünde **Kariyer**: İş Başvuruları + Bugünün
3 İşi (başvurular Takip'ten çıktı). (3) Gelen Kutusu kısaldı: sayaçlar tek
küçük satır, açıkta yalnızca insan mailleri; iş/bildirim/bülten/kapatılan
"Diğer mailler" altında (`d:acik.gmailDiger`, varsayılan kapalı). (4) Kültür
yine BEŞ AYRI KART (`gridKultur`, her kartta kendi "Başka"sı) — 15 Eyl'deki
tek kart/sekme kararı kullanıcı tarafından geri alındı; `d:kultTab` artık
okunmuyor. Eski `gizli.kultur` yeni dört karta bellekte yayılıyor. Tema
olduğu gibi kalıyor (kullanıcı onayı).

**Veri durumu rozeti (16 Eyl gece):** `veriDurumu(dataK, 'guncel'|'eski'|'hata'|'yok', ek)`.
Rozet YALNIZCA sorun varken görünür, kartın `data-veri` özniteliği her durumu
taşır. Bağlı kartlar: izleme + gundem (borsa.json, eski > 26 sa), isler
(jobs.json, eski > 30 sa, 404 = "yok", ağ hatasında eldeki liste silinmiyor),
doviz (kur API), gmail (> 6 sa), basvuru (JSONP; 20 sn'de cevap yoksa hata),
telemetri. Eşikler `VD_ESIK_DK`. Yeni feed kartı eklersen aynı çağrıyı ekle.
**Bugün kalan, Sıradaki'deki dilimleri tekrar yazmıyor** (`siradakiDilimler()`
ortak; sayaç toplamı yine hepsini sayıyor, "+N iş Sıradaki kartında" notu var).

**Kültür listeleri `kultur.json`'da (16 Eyl gece).** FACTS 236 · FILMS 133 ·
ARTISTS 92 · BOOKS 110 · HISTORY 26; sıra ve alanlar aynı, rotasyon değişmedi.
`kulturYukle()`: önce `d:kultur` önbelleği (SYNC_SKIP'te, `sSet` DEĞİL
localStorage'a doğrudan — mtime/senkron tetiklemesin), sonra
`fetch('kultur.json',{cache:'no-cache'})`. Liste boşken kartlar iskelet,
alınamazsa "Alınamadı" rozeti. `index.html` 620 → 471 KB. **Dosyada her öğe tek
satır** — elle eklerken JSON geçerliliğini `python3 -m json.tool kultur.json`
ile kontrol et.

**Antrenman kısayolları (16 Eyl gece):** Şimdi kartında SPOR dilimi için
düğme **Başla** (cevap "başladın mı? evet" demek; ağırlık gününde Antrenman
Modu'nu açar), cevaplanınca "Başladın · SS:DD", seans açıksa "Antrenman moduna
dön". Hızlı Kayıt menüsünün İLK seçeneği **Antrenman**: günün programı, set
ilerlemesi, başla/devam (`sessBaslat`) ve "Bugün yapamadım" (`exYapamadim`).
iPhone notu: ekran kilitliyken dinlenme uyarısı gelmez, Safari titreşim
desteklemez — kullanıcıya söylendi.

**Günün İşleri v2 (21 Eyl).** `jobs_feed.py` yeniden yazıldı, testler
`tests/test_jobs_feed.py` (ağsız, 15 test). Kotalar `QUOTA` {tr 5, de 3, nl 1,
uk 1}, yedek `RESERVE`. Kesin filtre (rol/başlık dışlama, Almanca ilan, ileri
Almanca ŞARTI — "plus" diyen kalır, yayın > 45 gün) → kova (TR: İstanbul
onsite/hybrid > TR remote > Worldwide/Europe/EMEA; bölge ilanı açıklamada
ABD/EU/UK ikamet-izin kısıtı varsa TR'ye girmez) → `fit_score` (+`fit_reason`)
→ sıralama (yeni > önceki günlerden kalan; DE'de Berlin önce). ML/DS rolü ancak
≥2 beceri eşleşirse. Tekrar politikası: `history` {id: first_seen, last_seen,
status}; 14 gün sonra `expired`, kaynakta görünmeyen aday olmaz, 30 gün
görünmeyen kayıt silinir; eski `seen` URL'leri `url:` önekli expired olarak
taşındı. `jobs.json` v2: `items` (seçilen ≤10) + `reserve` + `stats` +
`history`; eski alanlar (url, skills, score, posted) duruyor. Panel: `isSecimi()`
kullanıcı süzgeci (bugün başvurulan yerinde kalır), `d:jobsHidden` (senkronlu),
`d:isSekme` (SYNC_SKIP). Focus: başlık 3×, terim başına en fazla 3, "ai"/"model"
tek başına ML seçtirmez. **Kaynak gerçeği (21 Eyl ölçümü):** Arbeitnow ~1300
ilan, NL ve TR 0; Remotive public API parametreleri yok sayıp ~18 ilan veriyor
→ TR ve NL kotaları çoğu gün dolmayacak. Yeni kaynak kullanıcı onayı bekliyor.

**LINKEDIN UYARI MAİLLERİ (23 Eyl).** `linkedin_feed.py` — LinkedIn'e istek
YOK; kullanıcının iş uyarısı mailleri Gmail'den okunup (gmail-feed workflow'una
üçüncü adım olarak eklendi, aynı secret'lar) ilanlar gizli gist'e
`d:linkedinIsler` yazılıyor. Panel `linkedinYukle()` ile okuyup Türkiye
bölümünde feed ilanlarının ÖNÜNDE gösteriyor (rank negatif). İlan metni
gelmediği için puan/beceri yok; kaynak "LinkedIn uyarısı". Cover letter odağı
başlıktan (`liOdak`). Yalnızca konumu/uyarısı Türkiye olanlar alınır (`LI_TR`).
**Tuzak:** JS'te `toLocaleLowerCase('tr')` 'I'yı 'ı' yapıyor — "Istanbul" ve
"BI" eşleşmiyordu; `trKucuk()` önce I/İ'yi 'i'ye çeviriyor. Ayrıştırıcı testi
`tests/test_linkedin_feed.py` (ağsız). Gerçek mail şablonuyla HENÜZ
denenmedi — kullanıcı uyarıları kurunca Actions logundaki "N uyarı maili
okundu, M ilan çıkarıldı" satırına bakılacak.

**JOOBLE HAZIR, ANAHTAR BEKLİYOR (23 Eyl).** Türkiye kovasının tek gerçekçi
kaynağı. `from_jooble()` yazıldı ve test edildi; POST `https://jooble.org/api/{key}`
gövde `{"keywords": …, "location": "Türkiye"}`, 6 sorgu (data engineer, data
analyst, business intelligence, veri analisti, veri mühendisi, power bi), aralarında
2 sn. **Anahtar YALNIZCA `JOOBLE_API_KEY` secret'ında**; `jobs-feed.yml`'de run
adımına `env:` ile veriliyor, repoya/panele girmez. Anahtar yoksa ya da geçersizse
kaynak sessizce atlanıyor, feed normal çalışıyor (ikisi de denendi). Türkçe başlıklar
artık tanınıyor (veri analisti/mühendisi, iş zekası, raporlama uzmanı; stajyer,
satış, pazarlama, direktör elenir). Kullanıcı anahtarı sonra ekleyecek — eklenince
TR kovası kendiliğinden dolar, kodda değişiklik gerekmez.
**Ölçüm (23 Eyl):** anahtarsız 5 kaynakta 1741 ilan var, Türkiye'yi anan 2 tanesi
veri rolü bile değil. Türkiye 0 bu yüzden.

**23 Eyl, ÜÇÜNCÜ tur — TÜRKİYE = GERÇEK TÜRKİYE İLANI.** Kullanıcı LinkedIn
ekran görüntüsüyle geldi (Istanbul/Türkiye Remote, Istanbul Hybrid ilanları) ve
"dünya çapında remote getirdin" dedi. Karar: **Worldwide/Europe/EMEA remote
ilanlar TAMAMEN çıkarıldı** (ne TR'ye ne başka kovaya girerler; eleme sebebi
"dünya geneli remote (Türkiye ilanı değil)"). TR kademeleri: 1 Türkiye remote ·
2 İstanbul hibrit · 3 İstanbul onsite. "Turkey" listeleyen ama metninde başka
ülke izin/ikamet şartı olan ilan da elenir. **Sonuç: mevcut dört anahtarsız
kaynakta Türkiye ilanı YOK, kova her gün 0 kalacak** — kullanıcı bunu bilerek
kabul etti, Jooble (anahtar + Secret) sonraki oturuma bırakıldı. Bunu tekrar
"eksik" sanıp bölge remote'ları geri EKLEME.

**23 Eyl, ikinci tur (kullanıcı isteği).** TR kotası **3**, sıralama **REMOTE
ÖNCELİKLİ**: kademe 1 Türkiye remote · 2 Worldwide/Europe/EMEA remote (TR'den
başvurulabilen) · 3 İstanbul hibrit · 4 İstanbul onsite. TR kovasında ML/DS
eşiği 1 beceri (diğer kovalarda 2) — arz çok dar. Dördüncü kaynak:
**WeWorkRemotely** RSS (tek istek; kategori akışları 301, genel akış süzülüyor;
`region` alanı bölge veriyor). İlk koşuda TR 0 → 2 (Toptal Worldwide + Lemon.io
Europe). NL hâlâ 0: anahtarsız kaynaklarda Hollanda ilanı yok.

**23 Eyl düzeltmeleri.** (1) **Türkiye günlerce boş kaldı**: eski `seen`
listesinden taşınan ilanlar `expired` yazılıyordu, yani eski sistemde bir kez
görünmüş her ilan kalıcı eleniyordu ve TR'ye uyan tek tük ilan hep oradan
çıkıyordu. Artık göç günü `first_seen` sayılıyor, normal 14 günlük pencere
işliyor (`gecmis_tasi`). İlk denemede TR 0 → 1 oldu. (2) **NL ve UK kotası 1 → 3**
(`QUOTA`, `RESERVE`), panelde Yurtdışı toplamı 9. (3) **Yeni anahtarsız
kaynaklar:** Himalayas (`locationRestrictions` ilanın hangi ülkelerle sınırlı
olduğunu AÇIKÇA veriyor; sayfa başına 20 kayıt, cursor, 12 sayfa) ve Remote OK
(tek istek; API şartı gereği kaynak adı + ilana bağlantı gösteriliyor).
**Ölçüm (23 Eyl):** Himalayas ve Remote OK `search`/`category` parametrelerini
YOK SAYIYOR (Remotive gibi); son ~400 ilanda veri rolü 2-3 tane ve çoğu ABD
kısıtlı. İkisi de bugün seçime ilan vermedi — kotayı asıl Arbeitnow dolduruyor.
**İstanbul onsite/hybrid ilanı hiçbir anahtarsız kaynakta yok**; TR kotası için
sıradaki adım Jooble/Adzuna (anahtar + GitHub Secret, kullanıcı onayı bekliyor).
(4) Keşif › Kariyer'de **Günün İşleri artık İş Başvuruları'nın üstünde**.

**Açık uçlar:** Gerçek iPhone'da safe-area/klavye/titreşim doğrulanmadı.
`design-references/` klasörü yerelde, repoda değil.

## 1. Panel bugün ne durumda

`index.html` ~530 KB, tek dosya, bağımlılık yok. **İKİ SEKME** (tek sayfa çok
uzamıştı). Kartların kendisi sekmenin içinde. Sekme seçimi `d:tab`, tema gibi
CİHAZA özel (`SYNC_SKIP`'te).

**KART SAYISI KULLANIMI DÜŞÜRDÜ (15 Eyl).** Kullanıcı "panel kalabalık ve
karışık gelmeye başladı, kullanımım düştü" dedi; o gün 26 kart vardı. İki şey
yapıldı, ikisi de kart SİLMEDEN:

- **Kartlar ekranı** (başlıktaki `Kartlar` düğmesi): 22 kart üç grupta
  listeleniyor, her satırda göster-gizle tiki, grid içindekilerde `↑ ↓`.
  Seçim `d:kartlar` = `{gizli:{id:1}, sira:{gridId:[id,...]}}`, **`SYNC_SKIP`'te
  DEĞİL** — gizlenen kart telefonda da gizli olmalı. Gizlemek VERİ SİLMİYOR.
  Kart kimlikleri `data-k` ile ELLE yazıldı: başlıktan türetmek Yoklama'da
  kayardı (başlığı gün içinde değişiyor) ve kullanıcının gizlemesi kaybolurdu.
  Gizli kart **DOM'dan çıkarılmıyor**, yalnızca `hidden`: render'lar
  `getElementById` ile içini buluyor, koparılsa geri açıldığında bayat
  gelirdi. `gridDizBir` gizliyi ölçüme sokmuyor, 1. sütuna park ediyor.
  Sıra yalnızca iki gridin İÇİNDE değişiyor (sabit şerit ve tam genişlik
  şeritleri yerinde; `.stack` sarmalayıcısı sırayı taşımayı ayrı iş yapardı).
- **Kültür kartı**: Bilgi + Tarihten + Film + Sanatçı + Kitap beş ayrı karttı,
  tek kartta beş bölme oldu (`KULT` tablosu). Bölme id'leri (`factList`,
  `histBox`, `filmBox`, `artBox`, `bookBox`) ve render fonksiyonları
  DEĞİŞMEDİ — kabuk değişti, kültür listelerine dokunulmadı. Tek `Başka`
  düğmesi açık bölmeye soruyor (adımlar bölmeye göre farklı: bilgi/tarihten 4,
  film/sanatçı/kitap 2). Seçili bölme `d:kultTab`, CİHAZA özel (`SYNC_SKIP`'te).
  Bölme değişince kart boyu değişiyor: `gridDizBir('gridDunya')` çağrılıyor.

Kart sayısı 26 → **22**. Bakmadığını kullanıcı kendi kapatacak: **hangi kartın
gereksiz olduğunu panel tahmin etmiyor**, bu bilinçli.

**KATLANIR BÖLÜMLER (15 Eyl, ikinci tur).** Kart sayısı azaldı ama kartların
İÇİ uzundu. `<button class="katla" data-kat="ID">` + altındaki kutu:
varsayılan KAPALI, açtığın açık kalıyor. Durum `d:acik` = `{id:1}`,
`SYNC_SKIP`'te DEĞİL (kart gizlemeyle aynı sınıf). Açılışta `katlaUygula()`
dizilimden ÖNCE çalışıyor, `katlaDegistir()` sonrasında `gridDiz()` çağırıyor —
kart boyu değişiyor, sütunlar yeniden dengeleniyor.

| Bölüm | Kart | Açıkta kalan |
|---|---|---|
| `dovizDetay` (dünya piyasaları + uyarı notu) | Döviz & Piyasalar | Dolar, Euro, Pound, Gram Altın |
| `usList` (ABD hisseleri) | İzleme Listesi | BIST + günün hareketi |
| `gundemDetay` (üç sütun başlık) | Bugün Ne Oluyor | yalnızca başlık satırı |
| `paraDetay` (gün gün döküm + kategori dağılımı + kayıtlar) | Harcama & Kazanç | özet sayılar, grafik, giriş satırı |

**Bölümün adını DÜĞME yazıyor**: `renderUS` ve `renderWorldIdx` içindeki
`.wtitle` başlıkları bu yüzden kaldırıldı, yoksa aynı ad iki kez çıkardı.
Yeni katlanır bölüm eklerken aynısına dikkat et.

**KARİYER KARTINA ÖZET KONDU, AYNI GÜN KALDIRILDI (15 Eyl).** Bugünün 3 İşi
kartının sağına başvuru özeti (toplam / bekliyor / ret) eklendi; kullanıcı
görünce "çıkar" dedi — ilan listesi tam genişlikte okunuyor ve sayılar zaten
hemen altındaki İş Başvuruları kartında. **Yeniden önerme.** Geriye kalan:
`basvuruSayilari()` / `basvuruSatirlari()` ayrıştırması duruyor, sayım tek
yerden geliyor.

**ÖNERİ BANDI** (`#oneriBox` — sabit şeridin de sekmelerin de üstünde):
Dokuz kurallık deterministik motor (`ONERI` tablosu). Kurallar aşağıdaki
kartların verisinden türüyor, yeni anahtar istemiyor; `d:oneriKapali` her
öneriyi `[×]` ile 7 gün susturuyor. **Hiçbir kural tetiklenmezse bant
`hidden`** — boşluk bile bırakmıyor. Sonuç `d:oneri`'ye yazılıyor, senkron
gist'e taşıyor, `push_feed.py` 24 saatten tazeyse bildirimin gövdesine
tek satır ekliyor.

| Kural | Alan | Neye bakıyor |
|---|---|---|
| `kcal-hukum` | spor | `hdHukum()` — Haftalık Değerlendirme'nin hükmü, [Uygula] düğmesiyle |
| `protein-dusuk` | spor | 7 günlük protein açığı (en az 4 gün kaydı) |
| `hareket-tikandi` | spor | `takiliSeans()` ≥ 3 olan program hareketleri |
| `tonaj-dusus` | spor | `d:vol` 2 hafta üst üste düşüyor |
| `zorlanma` | spor | Seans kapanışı (`d:sess:*.his`): aynı bölge 2+ kez ya da 2+ "çok zor" |
| `kategori-sicrama` | para | Kategori, geçen ayın **aynı gün penceresine** göre %60+ ve ≥₺500 |
| `ay-sonu-acik` | para | Değişken gider tempo + kalan sabit gider > gelir |
| `basvuru-tempo` | is | Son 7 gün, önceki 7 günün yarısından az |
| `donus-yok` | is | 21 günde ≥10 başvuru ve **hiç** ret/dönüş eşleşmesi yok |

**MUAF GÜN ve 14 GÜNLÜK PLAN** (9 Eyl): Antrenman kartındaki `14 gün ↓`
düğmesi önümüzdeki iki haftayı listeliyor ve her satırda `muaf` düğmesi var.
Muaf gün `d:off` anahtarında (tek anahtar, `{tarih:1}`) tutuluyor.
Muaf günde: `gunProg` MUAF_GUN döndürüyor (alışkanlıklar 'skip', seri
kırılmıyor), `gunSched` takip edilen işleri boşaltıyor (yoklama yok,
bildirim yok), `hdTopla` günü tamamen atlıyor (tatilde tutturulmayan
kalori haftanın hükmünü bozmuyor). Takip edilmeyen işler (İş, Yemek)
ekranda duruyor.

**SABİT ŞERİT** (`.pinned` — sekmeden bağımsız, hep görünür):

| Kart | Veri |
|---|---|
| Günün Programı — **← → ile gün gezinme** | `SCHED` + `d:sched:TARİH`, görünüm ezmesi `d:schedOvr:TARİH` |
| Bugün Yapılacaklar | `d:tasks` |
| ↳ **Bugün Harcadıkların** (aynı sütunda, `.stack`) | `d:money:YYYY-AA`, bugünün `out` kayıtları |
| Yoklama — başlık duruma göre değişir | `YOK` + `d:yok:TARİH` |

**GÜN GEZİNME (11 Eyl):** Günün Programı başlığındaki `←` `→` ±30 gün
geziyor, `bugün` düğmesi geri getiriyor. Başka gün **SALT OKUNUR** — tik
`d:sched:BUGÜN`'e, düzenleme `d:schedOvr:BUGÜN`'e yazıyor, yarının satırını
tiklemek bugünün kaydını bozardı. Gezinilen günün altında o günün antrenmanı
(başlık + hareket listesi) ve `bu günü muaf yap` düğmesi var. Gezinilen gün
`schedGun` değişkeninde, CİHAZA BİLE yazılmıyor: sayfa yenilenince bugüne
dönüyor, "hangi gündeydim" şaşkınlığı olmasın.

Yoklama **iki durumlu**: dilim sürüyorsa "Şu An Ne Yapıyorsun?", bittiyse
"Bugünü Kapat". Otomatik "atladı" işaretlemesi YOK — uydurma veri seriyi bozar.

**Sekme 1 — Spor & Sağlık** (`#tabSpor` / `#gridSpor`):

| Kart | Veri |
|---|---|
| Sabah Rutini + Koşu | `MORNING_*` + `d:morning:TARİH`, `d:runkm:TARİH` |
| Bugünün Antrenmanı — **`Bugün yapamadım`** | `WK` (+ `EX_OVR` tek gün ezmesi) + `d:ex`, `d:sess`, `d:prog`, `d:vol` |
| Kaldırılan Ağırlık | `d:wtlog` |
| Alışkanlık Serileri | mevcut tiklerden türetilir |
| Uyku Takibi | `d:sleepLog` |
| Kilo Takibi | `d:bw` |
| Bugünün Yemekleri | `MP` + `d:meals:TARİH`, hedef `d:targets` |
| **Haftalık Değerlendirme** — şerit, en altta | yukarıdakilerin son 7 günü |

**Sekme 2 — Gündem, Kültür & İş** (`#tabDunya` / `#gridDunya` + şeritler):

| Kart | Veri |
|---|---|
| Gelen Kutusu | **gizli gist** `d:gmail` |
| **Kültür** — tek kart, beş bölme (Bilgi \| Tarihten \| Film \| Sanatçı \| Kitap) | gömülü listeler + `facts.json` |
| Döviz & Piyasalar · İzleme Listesi | `borsa.json` |
| Bugün Ne Oluyor (Dünya \| Türkiye \| Piyasa) — şerit | `borsa.json`, başlıklar **linkli** |
| Almanca (kelime \| quiz \| gramer) — şerit | gömülü havuz + `d:dequiz`, `d:deWrong` |
| Bugünün 3 İşi — şerit | `jobs.json` |
| İş Başvuruları — şerit | Sheet (gviz/JSONP) + `d:myApps` + `d:retler` + `d:retElle` |
| Harcama & Kazanç — şerit | `d:money:YYYY-AA` + gün gün döküm |
| Ajan Telemetrisi — şerit, en altta | api.github.com, anahtarsız |

**`Bugün yapamadım` (11 Eyl):** Atlamayı işaretlemenin tek yolu Yoklama
kartının içindeki `Atladım`dı, kullanıcı bulamadı — antrenmanı düşünürken
baktığı yer Antrenman kartı. Düğme `d:yok`'a AYNI kaydı yazıyor (ayrı anahtar
açılmadı), ikinci basış geri alıyor. Hangi dilime yazılacağını `antSlotIdx()`
buluyor: 'Antrenman' ile başlayan dilim → ezmenin `slot` etiketi → günün ilk
'spor' dilimi. Spor dilimi yoksa düğme gizli.

**`kaydedildi ✓` işareti (11 Eyl):** panelde yazı kutuları her tuşta kaydediyor,
kaydet düğmesi yok — kullanıcı yazdığının uçtuğunu sanıp "send" aradı.
`kaydettiGoster(id)` 1.8 sn görünen bir onay basıyor; şu an yoklama not
kutusunda ve koşu km kutusunda. **Yeni bir otomatik kaydeden kutu eklersen
aynı deseni kur.** Günün Programı'nın satır düzenlemesine ayrıca görünür bir
`✓` düğmesi kondu (blur zaten kaydediyordu, görünmüyordu) — `pointerdown` +
`preventDefault` ile bağlı, normal `click`'te blur önce düşüp düğmeyi silerdi.

### Veri nereden geliyor

| Üretici | Nereye yazar | Cron (TR) |
|---|---|---|
| `panel_feed.py` (+`borsa.py`) | `borsa.json` → **repo** | her gün 09:00, 14:00 |
| `jobs_feed.py` | `jobs.json` → **repo** | her gün 08:00 |
| `facts_feed.py` | `facts.json` → **repo** | Pazartesi 09:00 |
| `gmail_feed.py` | **gizli gist** `d:gmail` | 08/11/14/17/20 |
| `check_rejections.py` | Sheet "Durum" + **gizli gist** `d:retler` | gmail-feed ile |
| `push_feed.py` | bildirim gönderir | dış tetikleyici (A1) |

**Kişisel veri repoya yazılmaz** (1. kural). Gelen kutusu ve ret verisi
senkronun gizli gist'ine (`panel-data.json`) `gist_io.yaz()` ile yazılır.
Actions log'una da şirket adı/konu basılmaz — log herkese açık.

---

## 2. AÇIK İŞLER

### A. Kullanıcının yapacakları (kod bekliyor değil)

| # | İş | Not |
|---|---|---|
| A1 | **Dış zamanlayıcıyı kur** (cron-job.org, ücretsiz) | **Kurulmadan spor/rutin bildirimi güvenilmez.** GitHub `schedule` 20-71 dk gecikiyor. Uç nokta **`workflow_dispatch`** olmalı (2 sn; `repository_dispatch` 98-124 sn). Adımlar: `git log --grep="dış tetikleyici"` |
| A2 | `ANTHROPIC_API_KEY` secret'ı | Mail cevap taslakları bunsuz üretilmiyor; kod hazır, sessizce devre dışı |
| A3 | Garanti mobilde "harcama bildirimi e-postası" açık mı? | C3'ün (harcama feed'i) seviyesini bu belirliyor |

### B. Karar bekleyenler

- ~~**"Bugünün 3 İşi" başvurunca yenisini getirmiyor.**~~ **21 Eyl'de çözüldü:**
  kart "Günün İşleri" oldu (Türkiye 5 · Yurtdışı 5 = DE 3, NL 1, UK 1), feed
  kova başına YEDEK de yazıyor, panel başvurulan/ret/gizlenen ilanın yerine
  yedeği koyuyor. Ayrıntı §0'da.
- **Harcama verisi nereye?** Şu an `d:money:*` localStorage + senkron gist.
  Repoya yazılamaz. A3 cevaplanınca `harcama_feed.py` netleşir.

### C. Kodlanacaklar (öncelik sırasıyla)

1. **Faz anahtarı (`d:phase`)** — bulk/cut. Cut'ta: protein 210-220, "Atladım"
   cezası −250 kcal'a döner, shake suyla (250 kcal), kalori bakım −400/500.
   **Hüküm mantığı artık `hdHukum(bu,t)`'da** — hem Haftalık Değerlendirme
   hem öneri bandı onu çağırıyor, yani cut için çevrilecek **TEK yer** orası.
   `bwSuggestion()` hâlâ ayrı, o da çevrilmeli.
   `hdHukum()` "her şey yolunda" dalında `iyi:true` döndürüyor; öneri bandı
   susma kararını o bayrağa bakarak veriyor. **Cut cümlelerini yazarken
   bayrağı düşürme** — düşerse bant her gün "iyi gidiyorsun" demeye başlar.
2. **Harcama/gelir kategorileri** — `harcama_feed.py`, Garanti bildirim
   maillerini ayrıştırır. `gmail_feed.py`'deki `classify()`/`notify_tag()`
   deseni örnek; "Otomatik bildirim" kovası bu mailleri zaten yakalıyor.
   A3'e bağlı.
3. ~~**Takviye checklist**~~ — **16 Eyl'de yapıldı.** Takip › Sağlık ›
   Takviyeler. `d:supp:TARİH` = `{ad:1}` (AD ile anahtarlı), liste
   `d:suppList` (varsayılan Kreatin, D3, Omega-3, Magnezyum, Whey; kartta
   düzenlenir, çıkarmak geçmişi silmez). Tek yazma yolu `takviyeIsaretle`.
   Kreatin serisi Alışkanlık Serileri'nde (listede olduğu sürece). Hızlı
   Kayıt'ta "Takviye", Bugün'de 19:00 sonrası eksik varsa öneri satırı.
   Doz/saat bilerek yok. `d:supp:` RESET_ONEK'te.
4. **Adım takibi — 16 Eyl'de panel tarafı yapıldı**, kullanıcı iPhone
   Kestirmesini kuruyor. Web sayfası HealthKit'e erişemez; Kestirme son 7
   günü senkron gist'ine AYRI dosya olarak yazıyor: `saglik.json` =
   `{"v":1,"zaman":"YYYY-AA-GG SS:DD","adim":{"YYYY-AA-GG":n}}` (adim metin
   olarak da gelebilir; TR sayı biçimi çözülüyor). `syncPull` dosyayı
   `adimUygula` ile `d:adim` ({tarih:n}) + `d:adimGuncel`'e işliyor. Ayrı dosya
   bilerek: `syncPush` yalnızca panel-data.json'u PATCH'liyor, iki yazıcı
   birbirini ezemez. Kart: Takip › Sağlık › Adımlar (bugün, 7 gün, ort.,
   30 sa'ten eski = rozet). Kalori hedefine ETKİ ETMEZ. Mesafe (km) henüz yok —
   Kestirme'de birim/yerel biçim sorunu çıkarmasın diye ilk sürüm yalnız adım.
   Eski not: **Yürüyüş takibi (`d:walk:TARİH`)** — sabah/akşam köpek + gym gidiş-dönüş.
   Kalori hedefine ETKİ ETMEZ (yük zaten 2950 tabanına dahil).
5. **Kültür derinliği** — 7 Eylül'de dört listeye 23'er kayıt daha yazıldı;
   derinlik artık **6 Ekim'e kadar kesintisiz** (her listede 44 kayıt).
   Ekim başında yeniden yazılmalı. Kontrol için:
   `node` ile listeleri okuyup `doy()` sırasına göre boş kayıt ara —
   FACTS'te derinlik `Array.isArray(x)`, diğerlerinde `x.length>5`.

### D. Küçük açık uçlar

- Günün Bilgisi derinliğinde **öneri yok**, yalnızca paragraf var.
- **Öneri motorundan ertelenenler** (7 Eyl incelemelerinde bulundu, düzeltilmedi):
  `tonaj-dusus` guard'ı "üç tam hafta" değil "üç pencere boş değil" kontrol
  ediyor; dar bir aralıkta en eski hafta kısmi olabilir — yalnızca yanlış
  SESSİZLİĞE yol açar, uydurma düşüşe değil. `ay-sonu-acik`'ta ileri tarihli
  bir GELİR kaydı uyarıyı bastırabilir. `retler`/`retElle` tarih taşımadığı
  için eski bir Gmail retti aynı şirkete yapılan YENİ başvurunun penceresini
  de susturabilir (veri modelinin önceden var olan boşluğu). Tonaj pencere
  sabitleri (0-6/7-13/14-20) adlandırılmış sabit değil.
- Tarihten "devamı": olay bir ÜLKEYE bağlıysa detay o ülkenin genel maddesi
  oluyor (gerçek veri ama sığ).
- Cloze quiz 5 kelimenin ~3'ünde çıkıyor; çekimli fiil/çok sözcüklü kalıpta
  eski "ne demek" biçimine düşüyor. Kök eşleştirme yazılabilir.
- `MORN_AGIR` / `MORN_BACAK` kalıpları elle yazıldı; hareket adı değişirse
  eşleşme sessizce kaybolur.
- Yemek İÇERİĞİ sabit (`MP`); yüksek hacimli günde porsiyonu büyütmek ayrı iş.
- Besin tablosu ~115 kayıt; tanınmayan yazıldıkça büyütülmeli. Yağ (Y)
  hesaplanmıyor — kutularda alan yok.
- Kültür listeleri gömülü; `index.html` **518 KB** (7 Eyl'de derinlikle
  birlikte 465'ten çıktı). Her derinlik turu ~50 KB ekliyor. **Bir sonraki
  turdan önce ayrı JSON'a taşımaya karar verilmeli** — mobilde ilk açılış
  bunu tek parça indiriyor.
- İnsan maili taraması yalnızca okunmamışları geziyor.
- `.ana` (seçili düğme) sınıfı yalnızca `.yok-btns` ve `.ss-efor` içinde
  boyanıyor. `ssBitir`, `ssSonraki` ve sabah rutini `mrest` düğmeleri
  `ibtn ana` yazıp düz görünüyor. Genel kural yazılabilir.
- Yoklama `YOK` tablosuna eklenecek/çıkarılacak iş var mı? ("bobo" bilerek
  dışarıda.)

---

## 3. VERİLMİŞ KARARLAR — tekrar açma, "hata" sanıp düzeltme

| Karar | Tarih | Gerekçe |
|---|---|---|
| **Cover letter: uzun tire (—, –, --) YOK + "neden uygunum" paragrafı** (`tireTemizle`, `uygunlukParagrafi`) | 24 Eyl | Kullanıcı "insan yazmış gibi olsun, hep böyle kalsın" dedi. Yeni kalıp cümle eklerken de tire kullanma; profil blokları da temizleniyor. Uygunluk paragrafı yalnız gerçek eşleşmeden (ilan becerisi ∩ profil, ilan teması ∩ profil metni, kıdem). |
| **Cumartesi koşusu seriye SAYILMAZ.** `SCHED[6]`'da "Koşu + kahve + kahvaltı" var ama `WK[6].run=false` | 3 Eyl | Kullanıcı "bazen koşuyorum, zorunlu değil" dedi. Km girilip kaydediliyor, seriyi ne kırıyor ne uzatıyor. Pazar'daki "Bisiklet" de koşu sayılmıyor — bisiklet koşu değil. |
| **Piyasa haber linkleri Google yönlendirmesine gidiyor** (`news.google.com/rss/articles/...`) | 30 Ağu | Kullanıcı kabul etti. Linki çözmeye çalışma — kırılgan. Dünya/Türkiye zaten doğrudan kaynağa gidiyor. |
| **`WK` sıralaması: aynı kas grubu ARKA ARKAYA** | 30 Ağu | Eski dizilim itiş/çekiş dönüşümlüydü (bench → row → OHP → pulldown), kullanıcı "alakasız" buldu. Yeni hareket eklerken bu kuralı bozma. Gün 5'te OHP göğüs bloğundan sonra geliyor — bilinen bedel, kabul edildi. |
| **Günün Programı düzenlemesi SADECE GÖRÜNÜM** | 29 Ağu | `d:schedOvr:TARİH` yalnız ekranı değiştiriyor; yoklama ve bildirim hâlâ orijinal `SLOTS`/`SCHED`'e bakıyor. Kullanıcı bunu bilerek böyle istedi (tam entegrasyon `SCHED`'in veri modelini + `yokPlanUret`'i + push senkronunu değiştirmeyi gerektirirdi). |
| **İki sekme DENEME sürecinde** | 29 Ağu | Kullanıcı tek ekrana dönmek isterse **TARTIŞMA AÇMA**, sadece `git revert ec11cd6`. Tek commit, temiz geri alınır. `d:tab` artakalır, zararsız. |
| **Öneri motoru MODELSİZ.** Kurallar `index.html`'de, deterministik | 7 Eyl | Kullanıcı kanal olarak "panelde kart + telefona bildirim" seçti, kapsam olarak spor/para/iş (rutin-uyku dışarıda, Alışkanlık Serileri zaten gösteriyor). LLM kararıyla tutarlı: anahtarsız, çevrimdışı, gizlilik sorunsuz. **Bedeli bilerek kabul edildi:** kurallar tarayıcıda çalışıyor, panel açılmadan `d:oneri` güncellenmiyor, 24 saatten eskisi bildirime girmiyor. **Kuralları `push_feed.py`'ye kopyalamayı ÖNERME** — iki kaynak, kaçınılmaz sapma. |
| **Bant sadece tetiklenince görünür** | 7 Eyl | Her gün "iyi gidiyorsun" diyen kart üç gün sonra okunmaz. Söyleyecek şey yoksa `hidden`, boşluk da bırakmıyor. En fazla `ONERI_MAX`=3 öneri, gerisi "+N öneri daha". |
| **`donus-yok` ret varken SUSAR** | 7 Eyl | "Hiç dönüş yok" ancak gerçekten hiç dönüş yokken söylenebilir — ret de bir dönüştür. Ret sayısı `d:myApps[].status`'tan gelmiyor (orası hep 'Bekliyor'), İş Başvuruları kartının kullandığı `retElle`/`retler` eşleştirmesinden geliyor. Kural neden söylemiyor, yalnızca sayıyor: panelin "CV'n kötü" diyecek verisi yok. |
| **`SABIT_KAT` kullanıcının GERÇEK sabit giderlerini kapsamalı** | 7 Eyl | Liste `['Kira','Fatura']`di; araba ödemesi kategori olarak yoktu, "Ulaşım/Diğer" giriliyordu ve ay sonu tahmini onu değişken sanıp 30 ile çarpıyordu. §5.19'un tuzağı kategori listesi eksik olduğu için arka kapıdan geri gelmişti. `Kredi` (araba + Akbank + Garanti; hangisi olduğu NOT alanına, her banka için ayrı kategori dağılımı okunmaz hâle getirirdi) ve `Araba` (kredi değil; yakıt/bakım/sigorta) eklendi. **Düzenli ayda bir ödenen yeni bir kalem çıkarsa listeye eklenmeli.** `Kredi/Taksit` artık seçenek değil ama SABIT_KAT'ta duruyor: kategori adı her kaydın içine metin olarak yazılıyor, listeden çıkarılırsa o etiketli eski kayıtlar değişken sayılıp yine 30 ile çarpılırdı. Silmeden önce o kayıtların kalmadığından emin ol. |
| **Artış freni: önceki seans "çok zor" ise reçete artmaz** | 7 Eyl | Kullanıcı onayladı. Kilo DÜŞMÜYOR, sabit kalıyor — "paneli kiloyu kendiliğinden geri çekmesin" kuralı duruyor, yalnızca panelin kendi artışı frenleniyor. Fren iki şeyle açılıyor: "çok zor" YA DA herhangi bir bölge işareti (8 Eyl'de eklendi). Bölge işareti hareket bazında değil BÜTÜN seansa uygulanıyor — hareket adını bölgeye eşlemek ("Bench press" → omuz?) daha isabetli olurdu ama §5'teki elle-kalıp tuzağı olurdu. Kaba ama sessizce yanlış çalışmayan davranış seçildi; hata yönü de doğru tarafa düşüyor, fazladan frenlemek gereken yerde frenlememekten iyi. Pencere 7 gün, yoksa bir kez "çok zor" deyip bir daha cevaplamayan biri freni kalıcı açık bırakırdı. Seans ekranında yazıyor — sessiz çalışmıyor. |
| **Elle başvuru girişi** | 7 Eyl | Kullanıcı ağırlıklı LinkedIn'den başvuruyor, o başvurular hiçbir yere düşmüyordu; `basvuru-tempo` ve `donus-yok` yalnızca `d:myApps`'e baktığı için hep sessiz kalıyordu. İş Başvuruları kartına şirket+pozisyon satırı eklendi, anahtar `el:` önekli. `appRows()` zaten Sheet ile birleştirip tekrarı ayıklıyor. |
| **LLM / Jarvis bağlanmadı** | 3 Eyl | Konuşuldu, kullanıcı "çok gerek görmedim" dedi. Günlük brifing reddedildi (veri zaten ekranda). Doğal dille giriş istenirse önce **yerel ayrıştırıcı** yazılacak (anahtarsız, çevrimdışı, gizlilik sorunsuz); model ancak o yetmezse yedek olarak. Kendiliğinden yeniden önerme. |
| **Kalori hedefi 2500'de KALIYOR** | 11 Eyl | Sakatlık uyarlaması bitip normal programa dönülünce soruldu: bulk'a dönülmeyecek, hedef 2500. Hedef `kcalOfs` damgasında, KODDAN EZME (§5.2). Kendiliğinden yeniden sorma — kullanıcı değiştirmek isterse Haftalık Değerlendirme'nin [Uygula] düğmesi ya da "hedefi düzenle" zaten var. Faz anahtarı (C1) hâlâ yazılmadı; yazılırsa bu hedefi taban almalı. |
| ~~`PICK = 3`'e dokunulmadı~~ | 21 Eyl | Kullanıcı açıkça değiştirtti: kotalı 10 ilan. Eski karar geçersiz. |

---

## 4. Bilinen sorunlar / doğrulanmamış olanlar

**Zamanlanmış işler düzensiz.** Saatler şaşabiliyor (borsa-feed 06:00/11:00 UTC
yerine 18:30'da koştuğu oldu). Feed'ler için sorun değil, **bildirim için
ölümcül** — çözümü A1. Kontrol: `gh run list --event schedule --limit 8`.

**Git geçmişinde eski `gmail.json` sürümleri duruyor** (gönderen adı/adresi,
konu). İleriye dönük sızıntı durdu; geçmişi temizlemek `git filter-repo` +
force-push ister, repoya push eden başka oturumlar olduğu için yapılmadı.

**`d:vol` tabanı en az 2 aynı-haftagünü kaydı istiyor** → hacme bağlı karb
ayarı programın ilk iki haftasında devreye girmiyor. Kart bunu yazıyor.

**Haftalık Değerlendirme 2. haftadan önce eksik.** Kalori/protein ilk haftadan
çalışır; tonaj karşılaştırması ve kilo trendi iki haftalık kayıt ister. O
satırlar "karşılaştırma için iki hafta kayıt gerekiyor" der, sayı uydurmaz.

**Canlı sayfa bazen sandbox'tan doğrulanamıyor** (proxy `github.io`'ya 403).
iOS ana ekran kısayolu önbellek tutabiliyor; değişiklik görünmezse sert yenile.

---

## 5. Bu projede öğrenilmiş tuzaklar (kalıcı)

1. **localStorage varsayılanı ezer.** `DEFAULT_TARGETS`'ı değiştirmek yetmez;
   `TARGETS_VERSION` bump edilmezse eski kayıt geri yazar.
2. **Kullanıcının kalori ayarı `kcalOfs`'ta.** Haftalık Değerlendirme'nin
   "uygula" düğmesi ve elle "hedefi düzenle" bu damgayı yazıyor; sürüm göçü
   farkı YENİ tabanın üzerine tekrar bindiriyor. Yeni bir hedef alanı
   eklersen aynı deseni kur, yoksa sürüm bump'ı kullanıcının ayarını siler.
3. **`targets.c` haftalık taban DEĞİL** — sürüm göçünde O GÜNÜN karbıyla
   tohumlanıyor. Günlük kcal için ayrı `CARB_BAZ` sabiti var.
4. **Program günleri değişince DÖRT tablo birlikte güncellenir:** `WK`,
   `SCHED`, `MORNING_SHORT`, `MP`. 27 Ağu'da `SCHED` atlandı, 3 Eylül'e kadar
   Perşembe öğlen "Dinlenme + uyku" yazdı ve o gün spor yoklaması hiç
   sorulmadı (yoklama `SCHED`'den, bildirim yoklamadan türüyor).
   **Kontrol:** her ağırlık gününde 12:15 dilimi "Antrenman" olmalı, ağırlık
   olmayan günde olmamalı.
5. **`d:ex` ve `d:sess` İNDEKSE bağlı.** `WK`'da sıra değişirse eski
   kayıtların anlamı kayar. 30 Ağu'daki sıralama değişiminde sorun olmadı
   (veri sıfırlanmıştı, Pazar tam dinlenmeydi) — bir daha değiştirirsen
   hesaba kat.
6. **Anahtar silerken `d:mtime` damgasını bugüne çek.** Silme mtime'a
   dokunmuyor; yedekteki eski değer `mergeRemote`'un "uzak daha yeni mi"
   testini geçip geri geliyor (`sifirla()` bunu yapıyor).
7. **`gviz` fetch() ile çalışmaz** (CORS). İş Başvuruları JSONP kullanıyor.
8. **ElementTree'de `find(a) or find(b)` tuzağı:** çocuğu olmayan Element
   falsy; RSS başlıkları sessizce boş dönüyordu. Açıkça `is not None`.
   Aynı yerde: RSS'te `<link>` METİN, Atom'da `<link href>` ÖZNİTELİK.
9. **HTML temizlerken önce `html.unescape`, SONRA etiket sil.**
10. **Türkçe `lower()` tuzağı:** `İ` → `i`+U+0307; süzgeçler sessizce boşa
    çalışıyordu. `_kucult()` kullan.
11. **Veri biçimi değişince geçiş kodu yaz** (`myApps`, `d:morning` ad
    anahtarına göçü, `d:vol` geri doldurma, haber string→sözlük).
12. **Blok yerleştirirken (python splice) neyi sildiğini kontrol et.**
13. **Test etmeden "çalışıyor" deme.** `/ret/i` "Reddedildi" ile eşleşmiyordu;
    `won't be taking` kalıp listesindeki `not be taking` ile eşleşmiyordu.
14. **Sıra korumalı sütun yerleştirme:** kartlar "en kısa sütuna" atılırsa
    kullanıcının akışı dağılır. `gridDiz()` sırayla bölüyor.
15. **Dokunmatikte `pointerleave` parmak kalkınca da atıyor** — grafik imleci
    yalnız `pointerType==='mouse'` iken kapatılıyor.
16. **GİZLİ SEKMENİN GRIDİ ÖLÇÜLEMEZ.** `display:none` altındaki kartın
    `offsetHeight`'ı 0; `gridDizBir()` gizli gridde dizmeyi ATLIYOR, sekme
    açılınca (`tabGec`) yapıyor. Yeni kart/sekme eklerken bunu koru.
17. **Bir karta kaydıran her yol önce sekmesini açmalı** (`tabAc(el)`).
18. **Gizli sekmede `scrollHeight` de 0.** Öğün textarea boyu (`mealBoy`)
    gizliyken ölçülemiyor, `tabGec` açılışta `mealBoyHepsi()` ile düzeltiyor.
    İçeriğe göre boyutlanan YENİ alan eklersen aynı deseni kur.
19. **Hesap penceresi ile toplam penceresi aynı olmalı.** Haftalık
    Değerlendirme'de ortalama "bugüne kadar"a bölünürken toplam ileri tarihli
    kaydı da içeriyordu, ortalama uçuyordu. Ay sonu tahmininde de sabit gideri
    günlük ortalamayla çarpmak kirayı 30 kez saydırıyordu.
20. **Kaydı olan ama boş gün ≠ sıfır.** Yemek kaydı var ama porsiyon
    işaretlenmemişse "0 kcal yedim" değil "girilmemiş" sayılır; yoksa
    ortalama sahte biçimde düşer. Kaç güne bölündüğü ekranda yazar.
21. **Öneri kuralı `id`'leri KARARLIDIR.** `d:oneriKapali` susturmayı id'ye
    göre tutuyor; bir id değişirse kullanıcının `[×]`'i sessizce kaybolur ve
    susturduğu öneri geri gelir. Kural yeniden adlandırma, sil-yeniden yaz.
22. **Pencere kaç güne bölündüyse metin onu yazsın.** Protein kuralı önce
    "Son 7 günde ortalama" diyordu ama ortalama 4-6 güne de bölünmüş
    olabiliyordu. `renderHaftalik()`'in deseni doğru: gerçek gün sayısını yaz.
23. **Yüzde kıyasında TABAN da eşiği geçmeli.** `kategori-sicrama` önce
    yalnız farkın ≥₺500 olmasına bakıyordu; geçen ay ₺20 harcanan bir
    kategoride "%5900 yukarıda" gibi anlamsız ama kendinden emin bir sonuç
    çıkıyordu. Taban da aynı eşiğe bağlı.
24. **Tek günlük program ezmesi `EX_OVR`'a yazılır, `WK`'ya DEĞİL.** `WK`'yı
    değiştirmek o haftagününü kalıcı değiştirir. `EX_OVR` tarihe bağlı
    (`'YYYY-AA-GG'`) ve ertesi hafta kendiliğinden düşer. Bugünün listesini
    okuyan her yer `gununEx()` çağırıyor — `WK[dow].ex` yazma.
    **Kayıt WK ile aynı şekli taşıyor: `{title, run, ex}`** — başlık ve koşu
    bayrağı da ezilebiliyor, yalnızca hareket listesi değil.
    `gunProg(tarih)` bir TARİHİN programını veriyor; günü haftagününden değil
    tarihten türeten her hesap onu çağırıyor (9 Eyl'de `exSayilir`,
    `hdTopla`, alışkanlık halkaları hepsi tarihe duyarlı hâle getirildi).
    Alışkanlıkta 'skip' artık Pazar'a değil, o günün ağırlık hareketi olup
    olmamasına bakıyor — ezmeyle koşuya çevrilmiş gün kaçırılmış antrenman
    sayılmıyor. **`d:ex` tikleri hâlâ İNDEKSE bağlı (§5.5):** bir tarihin
    ezmesini o gün geçtikten SONRA değiştirirsen eski tiklerin anlamı kayar.
    **Koşu/hafif günlerde şartnamede `×` kullanma** — `setHedef()` onu
    ağırlık hareketi sayar ve gün ağırlık günü olur ('30 sn / bacak, 2 tur'
    yaz, '2 × 30 sn' değil).
25. **Bildirim, öneri uğruna düşmemeli.** `oneri_satiri()` gist'ten gelen
    bozuk bir yapıda istisna atarsa `main()` içinde sarmalayıcı olmadığı için
    YOKLAMA bildirimi de gitmiyordu. Gist içeriği dış veri: tipini doğrula,
    istisnayı geniş yakala, sessizliğe düş.

---

## 6. Çalışma yöntemi

- Kullanıcı Türkçe konuşur, **öz cevap ister** (adım adım anlatma).
  **Ürün kararını kullanıcı verir** — belirsizse sor, uydurma.
- **Repo `~/panel`'de duruyor ama BAYAT olabilir.** İlk iş:
  `cd ~/panel && git fetch && git pull --ff-only`. (4 Eylül oturumunda 13
  commit gerideydi; `DEVAM.md`'de madde yok sanıp yanlış rapor verilecekti.)
  Feed'ler repoya otomatik commit atıyor, arada başka oturum da push ediyor.
- Değişiklikten sonra sırayla: yerelde sun (`python3 -m http.server 8901`) →
  tarayıcıda **gerçek veriyle** doğrula → **iki temayı da** kontrol et
  (`data-theme` = `almanak` / `hud`) → gerekiyorsa 7 günü de gez (`dow`
  sabitlenmiş test kopyası en kolayı) → kişisel veri taraması → commit + push
  → canlıda doğrula.
- JS sözdizimi: `<script>` bloklarını çıkarıp `node --check`.
- Kişisel veri taraması (push öncesi, 1. kural):
  `grep -rInE "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|(\+90|0)5[0-9]{9}|gh[pousr]_[A-Za-z0-9]{20,}|sk-ant-" index.html *.py`
- Canlı doğrulama: `curl -s "https://dogukandurukan.github.io/panel/index.html?cb=1" | LC_ALL=C grep -c "YENİ_ŞEY"`.
  **`LC_ALL=C` şart** — kabuk değişkenine alıp grep'lersen Türkçe karakterde
  "character not in range" verip sessizce eşleşmiyor.
- Push öncesi `git fetch && git rebase origin/main`.

---

## 7. Oturum geçmişi (özet — ayrıntı commit mesajlarında)

| Tarih | Ne yapıldı |
|---|---|
| 25 Ağu | Borsa kartı: 90 günlük sparkline, dünya piyasaları, TradingView bağlantısı |
| 26 Ağu | Borsa ikiye bölündü + grafikte imleç · Tarihten "devamı" · sayfa düzeni · yemek metninden kalori · bildirim zamanlaması + derin bağlantı |
| 27 Ağu | Gündem şeridi · ret takibi · `gmail.json` gizli gist'e · **program v2** (UL+PPL, 2950 kcal) |
| 28 Ağu | Kart sırası kullanıcının akışına göre · Almanca tek şerit · dinlenme 90→60 sn |
| 29 Ağu | **İki sekmeye bölündü** (deneme) · Kilo Takibi kartı · Günün Programı düzenleme · yoklama iki durumu |
| 30 Ağu | Gündem başlıkları linklendi · **bir kerelik sıfırlama** (rutin/alışkanlık/uyku/kilo verisi temizlendi, `RESET_VERSION`) |
| 31 Ağu | **Panel ciddi kullanıma geçti.** Antrenman: 45 sn dinlenme + kas grubu sıralaması + efor etiketi · İş Başvuruları elle ret · Bugün Harcadıkların kartı · başvuru listesinde "tümünü göster" |
| 1 Eyl | Harcama gün gün döküm + sabit gider ayrımı + tarih alanı · **Haftalık Değerlendirme kartı** |
| 3 Eyl | **`SCHED` düzeltildi** (aktivite günü Perşembe→Çarşamba, v2 ile ayrışmıştı) · alışkanlık paydasından bilgi satırları çıkarıldı · LLM tartışıldı, eklenmedi |
| 8 Eyl | Seans kapanışı (nasıl geçti / zorlayan yer) · **artış freni** · `EX_OVR` tek günlük program uyarlaması · Araba/Kredi sabit gider · elle başvuru girişi · kültür derinliği 6 Ekim'e kadar · mobil taşma |
| 9 Eyl | **Sakatlık uyarlaması** (10-22 Eyl, üst gövde yok) · `gunProg()` ile hesaplar tarihe bağlandı · `SCHED` de tarihe bağlandı + bildirim planına `t:TARİH` · **14 günlük plan + muaf gün** · kategori süzgeci · kayıt kategorisi düzenlenebilir · `Kredi` kategorisi |
| 15 Eyl | **Katlanır bölümler** (`d:acik`: dünya piyasaları, ABD hisseleri, gündem başlıkları, harcama dökümleri — hepsi kapalı açılıyor) · kariyer kartına konan başvuru özeti aynı gün kaldırıldı |
| 15 Eyl | **Kartlar ekranı** (göster/gizle + sıra, `d:kartlar`) · **Kültür kartı** (5 kart → 1 kart, 5 bölme) · panel 26 karttan 22'ye |
| 11 Eyl | Harcamalara `Bobo` kategorisi · **sakatlık uyarlaması bitti** (15-22 Eyl kayıtları silindi, 13 Eyl Pazar'a LEGS) · `gunSched` Antrenman dilimi olmayan güne ezme etiketi yazıyor · **Günün Programı'na ← → gün gezinme** + o günün antrenmanı + muaf düğmesi · Antrenman kartına **Bugün yapamadım** · `kaydedildi ✓` işareti |
| 16 Eyl | **Mobil yeniden tasarım:** Bugün/Takip/Keşif kabuğu, Hızlı Kayıt, tam ekran Antrenman Modu, semantik tokenlar |
| 6-7 Eyl | **ÖNERİ MOTORU** — panel gösterge tablosundan tavsiye veren katmana geçti. `hdHukum()` ayrıştırıldı · bant + motor iskeleti · 8 kural (spor/para/iş) · `[×]` ile 7 gün susturma · bildirime öneri satırı. Tasarım `docs/superpowers/specs/`, plan `docs/superpowers/plans/` altında. |
| 27 Ara | **Piyasa/Gündem/Kültür öne alındı** (Bugün'de kısa özet, Diğer'de ilk üç sekme, başlıklar açık) · feed'ler dış tetikle zamanında, boş kaynakta son iyi veri · **başvurular ve harcamalar e-postadan otomatik** (`basvuru_feed.py`, `finans_feed.py`) |
| 27 Ara | **Bugünün 3'ü** kartı: Almanca quizi (yanlış kelime 2/5/12 gün sonra döner), 36 para dersi, puanla öğrenen film/müzik/kitap önerisi + Listem, seri, pazar özeti, 21:00 hatırlatması (`aksam.yml`). Sıradaki: başvuru takibi, sonra antrenman gelişimi |
