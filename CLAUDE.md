# panel (Daily) — katkı kuralları

> Nerede kalındığı ve sıradaki işler: **`DEVAM.md`**. Yeni bir oturuma
> başlarken önce onu oku.

Tek dosyalık kişisel kontrol panosu. GitHub Pages'ten yayınlanıyor:
https://dogukandurukan.github.io/panel/

## Değişmez kurallar

1. **Bu repo PUBLIC.** Hiçbir API anahtarı, token veya kişisel veri (telefon,
   e-posta, CV metni) buraya girmez. Gmail kimlik bilgileri yalnızca GitHub
   Actions secrets'ta durur ve tarayıcıya hiç inmez. Kullanıcının cover letter
   profili yalnızca kendi tarayıcısının `localStorage`'ında tutulur.
   **SAĞLIK BİLGİSİ DE KİŞİSEL VERİDİR** ve en hassas türüdür: teşhis, tanı
   adı, ilaç, tahlil sonucu ne koda ne `DEVAM.md`'ye ne commit mesajına
   girer — git geçmişi kalıcı ve herkese açık. Bir kısıt programı
   etkiliyorsa KISITI yaz ("iki hafta üst gövde yok"), SEBEBİNİ değil.
   9 Eylül'de bir teşhis `DEVAM.md`'ye yazıldı ve aynı oturumda çıkarıldı.
2. **Her gösterge gerçek veriye bağlı olacak.** Arkasında veri olmayan nabız,
   sahte akış çizgisi, dekoratif "çalışıyor" göstergesi konulmaz. Nabız yalnızca
   `status==='in_progress'` iken atar; akış oku yalnızca ajan son 1 saatte
   çalıştıysa akar. Bağlanacak veri yoksa öğe eklenmez.
3. **Tek dosya, sıfır bağımlılık.** `index.html` içinde HTML+CSS+JS. CDN
   script'i, npm paketi, build adımı eklenmez. PDF üretimi bile elle yazıldı
   (`makePDF`) — jsPDF bilerek eklenmedi.
4. **İki tema korunur.** `almanak` (varsayılan) ve `hud`. Renkler `:root`
   değişkenlerinde; HUD `html[data-theme="hud"]` altında izole. Yeni kart
   eklerken iki temada da kontrol et. `prefers-reduced-motion` yeni
   animasyonları da kapsamalı.
5. **Gelen kutusunda aksiyon = insan maili.** Bir maili "aksiyon bekliyor"
   diye öne çıkarmanın tek ölçütü, onu gerçek bir insanın yazmış olmasıdır.
   Otomatik gönderim ne kadar acil dille yazılırsa yazılsın ("hesabınız
   kapanacak", "gecikmiş ödemeniz var") kartta alarm üretmez: cevap yazılacak
   bir muhatabı yoktur, yapılacak iş varsa o iş ilgili uygulamada yapılır.
   Bunlar "Otomatik bildirim" bölümünde nötr etiketle durur.
6. **Program kendi verisinden ayarlanır, dışarıdan dayatılmaz.** Yük artışı
   (çift ilerleme), günlük karbonhidrat/kalori ve sabah rutini; `d:sess`,
   `d:vol`, `d:yok` ve `d:sleepLog` kayıtlarından türer. Veri yoksa ayar da
   yoktur — kart o zaman tabanı gösterir ve nedenini yazar. Günlük kayma
   `d:targets`'a **yazılmaz**; orası kullanıcının tabanı.
7. **LinkedIn otomasyonu yok.** Bireysel iş arama API'si yok ve otomatik erişim
   Kullanıcı Sözleşmesi'ne aykırı. Panel yalnızca ilana bağlantı verir.

## Veri akışı

Panel canlı API'ye kimlik doğrulamayla bağlanmaz; Actions'ın ürettiği statik
JSON okur.

| Dosya | Üreten | Workflow | Ne zaman (TR) |
|---|---|---|---|
| `borsa.json` | `panel_feed.py` | `feed.yml` | hafta içi 09:00 / 14:00 |
| `gmail.json` | `gmail_feed.py` | `gmail-feed.yml` | her gün 09:00 / 14:00 |
| `facts.json` | `facts_feed.py` | `facts-feed.yml` | Pazartesi 09:00 |

`facts.json` yalnızca "bugün tarihte" verisi taşır (10 gün önden). Günün Bilgisi,
Günün Filmi/Sanatçısı/Kitabı kartları `kultur.json`'daki kürasyonlu listelerden
beslenir (16 Eyl 2026'ya kadar `index.html`'e gömülüydü; elle düzenlenen, feed'in
üretmediği bir dosya — her öğe tek satır, sıra = gün rotasyonu) — Vikipedi özeti tanım üretiyor, ilginç bilgi değil.

**Dünya Gündemi genel akıştan beslenmez.** Google News Türkiye'nin genel
akışı yerel manşet akışıdır; kartın altına kandil takvimi ve FAST limiti
düşüyordu. Kaynaklar dış servislerin **dünya bölümleri** (BBC World, Guardian
World, Al Jazeera, NPR World, Euronews, DW Türkçe), kaynak başına en fazla 2
haber. Teşhis `borsa.json`'daki `_teshis` alanına yazılıyor — Actions log'unun
kuyruğu Python çıktısını kesebiliyor.

**Almanca havuzu seviye dengeli olmalı.** Her kelime kendi seviyesini taşır
(`[almanca, türkçe, örnek, seviye]`). Temalar temel/ileri diye ikiye ayrılır ve
üç günün biri temel gelir; diziyi düz gezmek aylarca A1-A2 gösteriyordu. Aynı
denge gramerde de var: haftada 1 temel + 2 ileri.

**Kültür kartlarında derinlik opsiyoneldir.** 6. alan (`[paragraf, [öneri,
öneri]]`) yoksa "devamı" düğmesi de çıkmaz — arkasında içerik olmayan düğme
2. kurala göre dekoratif göstergedir.

**Kültür listeleri kısa olmamalı.** Liste uzunluğu = tekrar aralığı: 26 sanatçı,
sanatçının ayda bir dönmesi demekti. Taban 90 öğe (FACTS 236, FILMS 133,
BOOKS 110, ARTISTS 92). Yeni öğe eklerken alan sayısı sabit: film ve sanatçı 5,
kitap 5. Eklenen her madde doğrulanabilir olmalı — emin olunmayan iddia
yumuşatılır ya da yazılmaz.
| `jobs.json` | `jobs_feed.py` | `jobs-feed.yml` | her gün 08:00 |

**LinkedIn ilanları `linkedin_feed.py` ile gelir ve 7. kuralı bozmaz:** LinkedIn'e
hiçbir istek atılmaz; kullanıcının kendi kurduğu "iş uyarısı" MAİLLERİ Gmail'den
okunup ilanlar gizli gist'e (`d:linkedinIsler`) yazılır, panel Türkiye bölümünde
gösterir. Uyarı maili ilan METNİ taşımadığı için bu ilanlara puan/beceri
eşleşmesi uygulanmaz; kaynak etiketi "LinkedIn uyarısı" olarak görünür.

**Başvuru ve harcama e-postadan otomatik okunur (27 Ara).** `basvuru_feed.py`
onay/ret/görüşme maillerini `d:basvurular`'a, `finans_feed.py` fiş, HGS, kart
özeti ve başarısız ödeme maillerini `d:finans`'a yazar (gizli gist, repo değil).
Panel bunları elle girilenlerle ÇİZERKEN birleştirir (`basvuruBirlestir`,
`otoHarcama`); `d:myApps` ve `d:money:*`'a yazmaz. Kart borcu, döviz ve iade
edilen sipariş gider toplamına katılmaz. Log'a yalnız sayı basılır; koda ve
testlere gerçek banka/şirket/kişi adı konmaz.

**Zamanlama dış tetikten gelir.** `push.yml` 08:00'de jobs + gmail (Pazartesi
facts), 08:15/12:15'te borsa, 12:00'de gmail feed'ini başlatır; `schedule`'lar
yalnız yedek. Boş dönen kaynağın son dolu hâli `borsa.json`'da kalır, tarihi
`bolum` alanındadır.

**Günün planı (V2 Aşama 1).** Bugün'de en fazla 5 satır: 2 görev + Almanca
quizi, para dersi (`kultur.json` › `PARA`, 36 sıralı ders, DOĞRU şık hep ilk
yazılır, panel karıştırır), kültür önerisi. `d:plan:TARİH` yalnız sırayı tutar;
"bitti" kaynağından okunur (görev durumu, `d:uc:TARİH`), elle tik yok. Kurallar
`planKur`'da (SAF, testli): gün içinde yer değişmez, dünden kalan başa gelir,
ikinci kez sarkan için bugün/haftaya/vazgeç sorulur. Diğer anahtarlar:
`d:paraDers`, `d:deTekrar`, `d:kultListe`. Quiz seti başlarken donar
(`deQuiz.w`). Para dersleri genel eğitimdir; al-sat önerisi yazılmaz. Akşam
hatırlatması `aksam.yml`: 12:00 tetiği başlatır, `aksam` ortamının 480 dk
bekleme süresi 20:00'ye taşır.

**2027 programı `V27_BAS`'tan (4 Ocak 2027) itibaren.** Dilimler, iş adları,
koşu günü ve öğün saatleri TARİHE göre okunur (`slotsFor(k)`, `schedFor(k)`,
`wkFor(k)`, `mpFor(k)`); `d:yok`/`d:sched` dilim sırasıyla anahtarlı olduğu için
eski güne yeni tablo verilmez. Ayın son Salısı ofis günü (Upper A atlanır),
Cumartesi ve Cuma akşamı serbest. `push_feed.py`'deki `V27_BAS` aynı kalmalı.

**Hafta ve 2027 (V2 Aşama 2).** Projeler sekmesi: Hafta / Projeler / 2027 /
Görevler / Düzen. İlerleme SAKLANMAZ, her çizimde kayıttan sayılır
(`haftaHedef`, `arsivBirles`, `hedefTempo`: SAF, testli); elle tik yok.
`d:arsiv:<id>` = `{id,tur,ad,g,sil}` (silme `sil:1` ile, yoksa senkron geri
getirir), `d:hedefAyar` değişen yıl hedefleri. Listedeki bir eser `d:kultListe`'ye
yazılır, `d:arsiv`'e değil. Projenin hedef tarihi mevcut `yayin` alanıdır.

**Sağlık ve Para özetleri (V2 Aşama 3).** Sağlık › Genel (`renderSaglikOzet`) ve
Diğer › Para › Genel/Harcama/Bütçe (`renderParaOzet`). Sayılar mevcut
kayıtlardan okunur; hesaplar SAF (`sigaraHesap`, `olcumFark`, `giderGrup`,
`butceDurum`, `birikimTop`), testli. Yeni anahtarlar: `d:bakimList`,
`d:bakim:TARİH` (ad ile), `d:yaris`, `d:butce`, `d:birikim:<id>` (silme `sil:1`).
**`d:sigara` ve `d:vucut` yalnız cihazda kalır (`SYNC_SKIP`)**; kullanıcı açıkça
istemeden senkrona açılmaz. Gider grubunun rengi gruba bağlıdır, sıraya değil.
Birikim ve kart borcu gidere katılmaz; tutar ve tarih koda yazılmaz.

**Kültür seçkisi ve dersler (V2 Aşama 4).** Kültür: her ayın teması
`kultur.json` › `TEMA` (ad, soru, 5 film, 3 kitap, 5 sanatçı; adlar listelerdekiyle
birebir, test denetler). Haftanın seçkisi tarihten bulunur (`temaHafta`,
`seckiBul`), Bugün'deki kültür önerisi de aynı eserle başlar; yalnız "Başka öner"
`d:kultHafta:<Pzt>`'ye yazılır. Kapak görseli yok (telif), türe göre renkli kutu.
Dersler: `dersler.json` (elle düzenlenir; AI, İngilizce, gitar, DJ;
doğru şık ilk yazılır). Kayıt `d:ders:<alan>-<id>`; ders id'si DEĞİŞTİRİLMEZ.
Hafta planı `dersHafta`: AI 2 ders + sırayla biri 2 ders. İlerleme biten
ders / toplamdır, dil seviyesi yüzdesi yazılmaz. 8. alan ayrıntıdır (yoksa kısa
ders): AI'da `b` bölüm, `o` örnek, `y` hata, `s` ek soru, projede `g` adım
(`d:dersAdim:<kod>`, adım adıyla); gitarda `a` = 20-30 dk'lık çalışma adımları
(akor adı `AKOR` tablosunda olmalı, test denetler). Hız kaydı `d:gitar:<id>`,
sonraki başlangıç `gitarSonraki`. Metronom gerçek ses vuruşundan yanar.

**Inner World ve Doremi (V2 Aşama 5).** Sorular `kultur.json` › `IC` (13 tema x 4
soru, `icHafta` ile 52 hafta tekrarsız). Yazılar `d:ic:<TARİH>:<soru>`: açık hâli
**senkrona girmez** (`syncable` önek ile eler, test denetler). Kullanıcı isteğiyle
parolalı yedek var, varsayılan kapalı: yalnız şifreli kopya (`d:icS:<özet>`) ve
parolayla sarılı anahtar (`d:icAnahtar`) senkrona gider. `d:icDek` (açık anahtar) ve
`d:icSil` yalnız cihazda (`SYNC_SKIP`). Her değişiklik `icEsitle`'den geçer, son yazan
kazanır (`icBirles`). Doremi yalnız kaydın varlığına bakar, metni okumaz.
Doremi (`renderDoremi`, `drmAc`) kural tabanlıdır: model ve istek yok, her cümle
kayda dayanır, en fazla bir öneri verir (`drmOneri`), spor önerisi `oneriBox`'tadır.

**Senkron sormadan yeni yedek açmaz.** `syncPush()` yedeği bilmiyorsa önce arar;
bulamazsa yalnız `syncPush(true)` (kullanıcı onayı) yeni gist oluşturur.

`jobs_feed.py` kaynaklarının biri hariç hepsi anahtarsız (Arbeitnow, Remotive,
Himalayas, Remote OK, WeWorkRemotely). **Jooble** Türkiye ilanları için gerekli
ve tek anahtarlı kaynak: `JOOBLE_API_KEY` yalnızca GitHub Actions secret'ında
durur, repoya ve panele inmez; tanımlı değilse kaynak sessizce atlanır.

Bir istisna: `push_feed.py` dosya üretmez, telefona web push bildirimi gönderir
(`push.yml`, yoklama saatlerinde). Abonelik bilgisi **repoya değil, senkronun
kullandığı gizli gist'e** yazılır — uç nokta cihazı tanımlayan kalıcı bir adres
ve bu repo herkese açık. VAPID gizli anahtarı yalnızca Actions secret'ında durur;
panel onu üretip bir kez gösterir, saklamaz. Bildirimin hangi saatte ne soracağı
`index.html`'deki SCHED + YOK tablolarından panel tarafından üretilip gist'e
yazılır; program Python tarafına kopyalanmaz.

Panelin kendi ürettiği türev anahtarlar (hepsi senkronla taşınır):
`d:prog` hareket başına çift ilerleme reçetesi, `d:vol` gün başına tonaj
(kg × tekrar) — yemek hedefi bunu okuyor.

Ayrıca doğrudan tarayıcıdan, anahtarsız: Google Sheets (gviz/JSONP, salt
okunur), GitHub Actions API (15 dk), Open-Meteo (30 dk).

## Bilinen tuzaklar

- **localStorage varsayılanı ezer.** Sabiti değiştirmek yetmez; kayıtlı değer
  üzerine biner. `TARGETS_VERSION` sürüm etiketi desenini kullan.
- **`gviz` fetch() ile çalışmaz** (CORS). İş Başvuruları JSONP kullanıyor.
- **Veri biçimi değişince geçiş kodu yaz.** Örnek: `renderJobs` içinde eski
  `jobsApplied` kayıtlarını `myApps`'e taşıyan bir kerelik geçiş var; `loadMorning`
  sıra numaralı sabah tiklerini ada çeviriyor.
- **Güne göre değişen listede tikleri sıra numarasıyla anahtarlama.** Sabah
  rutini dinamikleşince 3. sıradaki hareket değişti; `d:morning:GG` artık ad ile
  anahtarlanıyor ve `__n` o günün planlanan hareket sayısını tutuyor (seri oranı
  bunu payda alıyor).
- **Antrenman seansında telefonda belge kaymaz, `.wrap` kayar.** iPhone kayan
  sayfada sabit çubukları yukarıda bırakıyordu. Kaydırma için `kayGit()`/`kayY()`
  kullan; `window.scrollTo` seansta işe yaramaz.
- **Yeni pencere/belge üretirken `background` açıkça ver** — kullanıcı koyu
  moddaysa varsayılan tuval siyah oluyor.
- **HTML temizlerken önce unescape, sonra etiket sil.**
- **Türkçe metinde `lower()` kullanma.** Python'un `lower()`'ı `İ` harfini
  `i` + birleşen nokta (U+0307) yapar; "İlişkin" içeren başlıkta "ilişkin"
  kalıbı eşleşmez ve süzgeç sessizce boşa çalışır. `panel_feed._kucult()`.
- **ElementTree'de `elem.find(a) or elem.find(b)` yazma.** Çocuğu olmayan
  Element falsy sayılır; `<title>` çocuksuzdur, `or` onu atlayıp `None`'a
  düşer ve bütün kaynaklar sessizce boş döner. Açıkça `is not None` kontrol et.
- **GitHub Actions cron'u yarım saat gecikir.** İstisna değil, olağan. 18:30
  cron'u 19:06'da çalıştı ve 35 dakikalık bildirim penceresi bir dakikayla
  kaçtı. Pencere 120 dakika; ama bir sonraki dilim başlayınca kapanıyor, yoksa
  geç bildirim sıradaki işin üstüne biner. Saate bağlı her iş bu gecikmeyi
  hesaba katmalı.
- **Feed hatalarında kaynak başına sayaç şart.** "Toplam 4 haber" satırı
  hangi kaynağın boş döndüğünü göstermiyordu; teşhis eklenene kadar üç tur
  tahmin yürütüldü.
- **Test etmeden "çalışıyor" deme.** Tarayıcıda gerçek veriyle doğrula ve 7
  günü de gez — antrenman, yemek ve günlük program güne göre değişiyor.

## Yerel çalışma

```bash
python3 -m http.server 8899   # http://localhost:8899/index.html
python3 jobs_feed.py          # feed'i elle çalıştır (yalnızca stdlib)
```
