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
- [ ] 5. Hatırlatmalar: Diğer'e "Hatırlatmalar" alt sekmesi + ayar kartı (`d:hatAyar`:
  antrenman öncesi dk, akşam özeti saati, sessiz saat, günlük üst sınır). `yokPlanUret`
  bu ayarları gist planına yazsın; `push_feed.py` sessiz saat + üst sınır + akşam
  eksik kayıt özeti (öğün/su/antrenman; KAYDEDİLMİŞ öğün tekrar bildirilmez —
  panel gist'e günün durum özetini yazmalı). Python testleri `tests/test_push_*.py`.
  LAN önizlemede push denenemez: rapor "cihazda denenmedi" demeli.
- [ ] 6. Kariyer + diğer kartların yeni temaya uyumu (iki temada gez); TR 5/DE 3/NL 1/UK 1
  kotası, cover letter PDF, durum, gizle değişmeden çalışıyor mu bak. Algoritmaya dokunma.
- [ ] 7. Doğrulama: 7 günü gez (Date mock), 375px + masaüstü, iki tema, brif §7 akışları;
  localhost test verisini temizle (d:sess, d:wtlog, d:prog, d:vol, d:varGecmis, d:a1a2,
  d:ekipman, d:suLog, d:meals, d:ogunFav — yalnızca localhost'ta, gist'e dokunmadan).

Bilinen küçük işler: Alışkanlık 'Su hedefi' hâlâ program bardak hedefine bakıyor
(`waterGoalFor`), kullanıcı hedefini okumuyor. `.wglass` CSS artık kullanılmıyor.
