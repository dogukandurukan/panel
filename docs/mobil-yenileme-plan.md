# Mobil tasarım + günlük kullanım yenilemesi — envanter ve plan

Branch: `mobil-yenileme` (yerel, PUSH YOK — kullanıcı önce telefondan onaylayacak).
Kaynak: kullanıcının 30 Kas 2026 brifi (7 bölüm) + 8 ekranlık koyu/mint mockup.
Önizleme: `python3 -m http.server 8899 --bind 0.0.0.0` (repo kökünde) →
iPhone aynı Wi-Fi'da `http://192.168.1.107:8899/index.html` (IP değişebilir:
`ipconfig getifaddr en0`). Not: SW/push yalnız HTTPS'te; LAN önizlemede
bildirim test edilemez, uygulama içi akışlar edilir.

## 0. Envanter (30 Kas, index.html 7786 satır, tek dosya, build yok)

| Alan | Durum | Nerede / not |
|---|---|---|
| Kabuk / gezinme | VAR, değişecek | 3 ana sekme (Bugün/Takip/Keşif) + `ALT_SEKME` alt sekmeleri, `tabGec`, `tabAc`, `kartaGit`. Hedef: Bugün / Antrenman / Beslenme / Diğer. |
| Bugün | VAR | Şimdi/Sıradaki/Kalan (`renderBugun`, `bugunTazele`, `siradakiDilimler`), Program, Yapılacaklar, Harcama, Yoklama. "Sıradaki adım" tek kartı YOK. |
| Haftalık program | VAR | `WK`, `EX_OVR`, `d:antSec` (gün başına tür), `gunProg`, 14 gün planı (`renderPlan`, muaf). |
| Antrenman modu | VAR | `sess` (d:sess:TARİH), tam ekran `#ssTam`, `sessSetKaydet`, `sessGeriAl` (8 sn), dinlenme sayacı, `sessBitir`, `exYapamadim`, efor/bölge kapanışı. Yenilemede kalıcı. |
| Set geçmişi | VAR | `d:wtlog` hareket ADINA bağlı, `hareketGecmisi`, `prevWeight`. Varyasyon kavramı YOK ("Barbell row veya chest-supported row" tek ad). |
| Ağırlık önerisi | VAR (basit) | `progHesap`: tüm setler üst uçta → +2.5/+5 kg (`kgAdim`), `d:prog`, tıkanma notu, `sonSeansZor` freni. Ekipman/plaka/makine kademesi YOK, geri bildirim (temiz/zor/form/ağrı) kısmen (efor + bölge). |
| Alternatif / A1-A2 / Nasıl yapılır | YOK | — |
| Ekipman ayarları | YOK | — |
| Beslenme | VAR | `MP[dow]` plan → `d:meals:TARİH` (slot, text, kcal/p/c, portion 0/50/100), yerel besin tablosu `besinCoz` (miktarsız → `miktarsiz`, uydurmuyor), tarif. Plan ile tüketim AYNI kayıtta; ürün bazlı düzenleme, favori, serbest metin önizleme YOK. |
| Su | VAR, model değişecek | `d:water:TARİH` = 250 ml bardak SAYISI, hedef sabit 3 / Cmt 3.5 L (`waterTargetL`). Şişe, özel miktar, kullanıcı hedefi, olay günlüğü, geri al YOK. Göç gerekli: eski sayı → 250×n tek kayıt. |
| Geçmiş | KISMEN | Haftalık Değerlendirme, Alışkanlık Serileri, Kaldırılan Ağırlık (ilerleme/Excel). Antrenman/Beslenme/Su filtreli tek geçmiş ekranı YOK. |
| Hatırlatmalar | VAR (sunucu) | Web push: `push.yml` + `push_feed.py`, plan `yokPlanUret` → gist; cron-job.org dış tetik 08:00/08:15/12:00/12:15 + schedule. Spor/rutin yoklaması, borsa. Ayar ekranı (saat/sessiz saat/üst sınır) YOK; akşam eksik kayıt özeti YOK. Kilit ekranı bildirimi iPhone'da ANA EKRANA EKLİ PWA + izin ile çalışıyor (canlıda doğrulandı). |
| Kariyer | VAR | Günün İşleri (TR 5 / DE 3 / NL 1 / UK 1 kota, `isSecimi`, gizle, yedek), İş Başvuruları, cover letter PDF (`makePDF`, tire yok kuralı), profil. Dokunulmayacak: algoritma/kaynak. |
| Diğer bölümler | VAR | Sağlık (kilo, adım, uyku, yemek, takviye), Para, Öğrenme (Almanca), Gelen kutusu, Piyasa (+Teknik Sinyaller), Gündem, Kültür, Sistem. |
| Senkron | VAR | gizli gist, `sSet`→`d:mtime`, `SYNC_SKIP`. Yeni anahtarlar senkronlu olmalı (cihaz başına tercih hariç). |
| Tema | VAR | almanak + hud (lacivert-gri). Mockup'ın kömür/mint'i: hud'u buna çekmek ya da 3. tema — karar aşağıda. |
| Testler | Python | `tests/test_*.py` (unittest). JS testi yok → yeni saf JS mantığı (plaka hesabı, öneri, su göçü) için `tests/js/*.test.mjs` + `node --test` eklenebilir (bağımlılıksız). |

## Kararlar (brife göre, uygulamadan önce)

1. **Tema:** mockup yönü (kömür zemin, mint ana işlem, mavi su) `hud` temasının
   yerine geçer; almanak korunur (kural 4). Varsayılan tema değişmez.
2. **Gezinme:** mobil alt menü Bugün / Antrenman / Beslenme / Diğer. Mevcut
   `ALT_SEKME` mekanizması korunur; Takip/Keşif içerikleri Diğer altında
   alt sekmeler olur (Kariyer, Geçmiş, Hatırlatmalar, Sağlık, Para, Öğrenme,
   Gelen, Piyasa, Gündem, Kültür). Hiçbir kart silinmez — `data-k` haritası tutulur.
3. **Veri göçleri** (her biri idempotent, eski anahtar SİLİNMEZ):
   - su: `d:water:T` (sayı) → `d:suLog:T` [{t,ml}] ; okuma ikisini birleştirir, göç bayrağı.
   - varyasyon: `d:wtlog` adları değişmez; yeni kayıt `ad + ' · ' + varyasyon`
     değil, ayrı `v` alanı. Eski kayıt = varsayılan varyasyon.
   - beslenme: plan (`MP`) ile tüketim (`d:meals:T`) ayrımı → tüketim kaydına
     `kalemler[]` eklenir, eski `text/portion` okunmaya devam eder.
4. Ağırlık önerisi `progHesap` genişletilir, paralel ikinci motor yazılmaz.

## Uygulama sırası (her aşama ayrı commit, tarayıcıda doğrulama)

1. Tema + alt menü + Bugün "Sıradaki adım" + kompakt antrenman/öğün/su kartları.
2. Antrenman: başlat/sürdür/bitir/atla, aktif set ekranı sadeleştirme,
   varyasyonlar + "Nasıl yapılır?", A1/A2 eşleme (isteğe bağlı).
3. Ekipman ayarları, plaka/dumbbell/makine gösterimi, geri bildirim, öneri + "Öneriyi kullan".
4. Beslenme (Yedim/Düzenle/Atladım, kalem düzenleme, favori, serbest metin önizleme) + su (şişe, özel, geri al, hedef) + Geçmiş ekranı.
5. Hatırlatma ayarları + akşam eksik kayıt özeti (push_feed tarafı) + öneriler.
6. Kariyer ve diğer bölümlerin yeni tasarıma uyumu.
7. Doğrulama akışları (brif §7, 6 madde) + rapor.

## Durum

- [x] 0. Envanter + plan (bu dosya)
- [x] 1. `6e2571b` Alt menü Bugün/Antrenman/Beslenme/Diğer (`BOLUMLER`, `ALT_SEKME.diger`),
  Sıradaki adım (`adimAdaylari`, `renderAdim1`), kompakt kartlar (`renderKompakt`),
  Günün programı `<details id="gunProg">` içinde; HUD → kömür/mint/mavi (`--water`).
  Su modeli `d:suLog:GG` + `suGoc` (eski `d:water:GG` yazılmaya devam). `ogunDurum`.
- [x] 2. `cc3d17e` `HAREKET_BILGI` (ekipman türü, talimat, alternatifler), `sess.v[i]`
  varyasyon → `d:varGecmis`, Nasıl yapılır?, `sessHareketAtla`, A1/A2 `d:a1a2`.
- [x] 3. `002347c` `d:ekipman` + Ekipman kartı (Antrenman sekmesi), plaka/dambıl/makine
  gösterimi, set geri bildirimi `g` (temiz/cokzor/form/agri), `progIsle` artış kapısı
  (`artisIzni`: son set açıkça Temiz), `oneriHesap` + Öneriyi kullan.
  Saf hesaplar `/* SAF-BAŞ */…/* SAF-SON */` bloğunda; test: `node --test tests/js/*.test.mjs` (8/8).
- [x] 4. `38dfa99` Öğün Yedim/Düzenle/Atladım, kalem editörü (`ogunEditHTML`), favori
  `d:ogunFav`, serbest metin önizleme (`ogunParcala`), su kartı (`#kSu`, `d:suAyar`),
  Geçmiş kartı (`renderGecmis`, Diğer ▸ Geçmiş).
- [x] 5. `1c372fb` Diğer ▸ Hatırlatmalar (`renderHat`, `d:hatAyar`: antOnceDk 0/15,
  aksam `HAT_OZET_SAAT` 20:00-22:30, sessizBas/Son, ust). Panel günün kayıt durumunu
  `d:gunOzet` {tarih, ogun:[[ad,dk,durum]], su:[ml,hedef], ant:{plan,bitti,atla}} olarak
  yazar (`gunOzetYaz`, yalnızca değişince); ayar panel-push.json `ayar` alanına da gider
  (`pushPlanTazele`, `d.gonderim` korunur). `push_feed.py`: `deger()` senkron
  sarmalayıcısını çözer (ÖNCEDEN `cevaplanmis`/`oneri_satiri` `{v,t}`'yi okuyup hiç
  tutmuyordu), `engel()` sessiz saat + üst sınır + günlük tekrar, gönderim günlüğü
  panel-push.json `gonderim` {tarih, liste}, akşam özeti `ozet_gonder` (push.yml'de
  dakika 1/31 cron'ları; kaydedilmiş öğün listelenmez). Test: `tests/test_push_hatirlatma.py`.
  **Cihazda denenmedi** (LAN'da push yok). Gönderim günlüğü PANEL_GIST_TOKEN'ın gist
  YAZMA izni ister; yoksa log'a düşer, sınır/tekrar kontrolü o gün tutmaz.
  Antrenman "15 dk önce" yalnızca dış zamanlayıcının tetiklediği dakikalarda çalışır
  (12:00 → 12:15 antrenmanı); önce-saatinde tetik yoksa dilim saatinde gider.
- [x] 6. `b80f687` Diğer kartları iki temada 375px'te tarandı (taşma yok); telefonda
  küçük dokunma alanları büyütüldü, İş Başvuruları sayaçları tek satır. Kariyer davranışı
  doğrulandı (gizle/geri al, Başvurdum, ret ✗, PDF'de uzun tire yok). NOT: etkin kota
  feed'den gelir (`jobs_feed.QUOTA` = 3/3/3/3, 23 Eyl isteği); panelin `IS_KOTA`
  5/3/1/1'i yalnızca eski feed için yedek. Dokunulmadı.
- [x] 7. Doğrulama: iframe + Date mock ile 30 Kas-6 Ara, 12:20 ve 20:30, iki tema,
  4 sekme: konsol hatası yok, 375px ve 1280px'te taşma yok. Akışlar: başlat, set kaydı +
  geri al, dinlenme, Temiz, varyasyon, Nasıl yapılır, hareketi atla, duraklat → Sürdür,
  yenilemede kaybolmama (seans açık ve kapalı), bitir (onaylı), Atla (yoklama skip),
  A1/A2, plaka (kurulamaz → en yakın), Öneriyi kullan, öğün Yedim/geri al/Atladım/
  Düzenle/serbest önizleme/favori, su +250/geri al/özel, Geçmiş 3 filtre. Bulunan hata
  düzeltildi: atlanan antrenman kompakt kartta "Başlat" gösteriyordu. localhost:8897 ve
  :8899 test verisi silindi (senkron kapalıydı, gist'e dokunulmadı).
  Aşama 5-7, aynı anda gelen `c78a2bd` + `19ab46b` (yeni set/yemek/su/Geçmiş
  ekranları) üstüne rebase edildi ve 7 gün + akışlar yeni ekranlarla tekrar koşuldu.
  Son tur (40f2a51 üstünde, Hatırlatmalar/Kariyer mockup düzeni dahil): 7 gün × 12:20/20:30
  × iki tema × 4 sekme + Diğer'in 10 alt sekmesi, 375px ve 1280px — hata ve taşma yok.
  İki düzeltme: A1/A2'de set kaydı ekranı eşe geçirince Geri al görünmüyordu (artık
  toast'ta); akşam özetinde 250 ml JS'te 0,3 L, Python'da 0,2 L yazılıyordu (ikisi de 0,25 L).

Bilinen küçük işler: Alışkanlık 'Su hedefi' hâlâ program bardak hedefine bakıyor
(`waterGoalFor`), kullanıcı hedefini okumuyor. `.wglass` CSS artık kullanılmıyor.
