// index.html içindeki OPS-SAF bloğu. Adlar UYDURMA (depo herkese açık). node --test tests/js/*.test.mjs
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../../index.html',import.meta.url),'utf8');
const a=html.indexOf('/* OPS-SAF-BAŞ'),b=html.indexOf('/* OPS-SAF-SON */');
assert.ok(a>0&&b>a,'OPS-SAF bloğu bulunamadı');
const O=new Function(html.slice(a,b)+';return {opsTarihBul,opsParcala,opsAyristir,opsGunPlanla,opsIceAktar,opsAyarNormal,opsFiil,opsMailOner,opsMailto,opsGorevNormal,opsGunNormal,opsGunCizelge,opsGunDoldur,opsGhOku,opsGhYaz,opsGhFark,opsGhUygula,opsGhBirles,opsBenzer,opsYorumOku};')();
const BUGUN='2026-12-14';                         // Pazartesi
const P=[{id:'ev',ad:'Ev hayatı',alan:'kisisel'},{id:'mavi',ad:'MAVİ',alan:'girisim'},{id:'sir',ad:'Kuruluş',alan:'girisim',takma:['mali müşavir']}];

test('briften örnek: dört iş, tarih ve kişi',()=>{
  const r=O.opsAyristir("Yarın elektrikçiye yazmam gerekiyor, AcmeNet'i arayacağım, perşembe günü mali müşavirle görüşelim ve MAVİ'nin sesli cevap özelliğini test edelim.",BUGUN,P);
  assert.deepEqual(r.map(x=>x.baslik),['Elektrikçiye yaz',"AcmeNet'i ara",'Mali müşavirle görüş',"MAVİ'nin sesli cevap özelliğini test et"]);
  assert.deepEqual(r.map(x=>x.tip),['mesaj','telefon','randevu','test']);
  assert.deepEqual(r.map(x=>x.son),['2026-12-15','2026-12-15','2026-12-17','2026-12-17']);
  assert.deepEqual(r.map(x=>x.kisi),['elektrikçi','AcmeNet','mali müşavir','']);
  assert.deepEqual(r.map(x=>x.proje),['ev','ev','sir','mavi']);
  assert.ok(r[1].varsayim.some(v=>/önceki işin tarihi/.test(v)));
  assert.ok(!r[0].varsayim.some(v=>/Tarih/.test(v)));
});
test('liste tek iş kalır, cümleler ayrılır',()=>{
  assert.deepEqual(O.opsParcala('Ekmek, süt ve yumurta al').map(x=>x.metin),['Ekmek, süt ve yumurta al']);
  assert.deepEqual(O.opsParcala("Ahmet'i ve Ayşe'yi arayacağım. Faturayı öde").length,2);
  assert.deepEqual(O.opsParcala('- Raporu hazırla\n- Kodu düzelt').map(x=>x.metin),['Raporu hazırla','Kodu düzelt']);
  assert.equal(O.opsParcala('').length,0);
});
test('tarihler',()=>{
  const t=m=>(O.opsTarihBul(m,BUGUN)||{}).tarih;
  assert.equal(t('bugün'),BUGUN);assert.equal(t('öbür gün'),'2026-12-16');assert.equal(t('cumaya kadar'),'2026-12-18');
  assert.equal(t('cumartesi'),'2026-12-19');assert.equal(t('haftaya salı'),'2026-12-22');assert.equal(t('3 gün sonra'),'2026-12-17');
  assert.equal(t("15 Ocak'ta"),'2027-01-15');assert.equal(t('01.02.2027'),'2027-02-01');assert.equal(t('ay sonu'),'2026-12-31');
  assert.equal(t('pazartesi'),'2026-12-21');assert.equal(t('pazarlama planı'),undefined);assert.equal(t('31.02.2027'),undefined);
  assert.equal(O.opsTarihBul('1 ay sonra','2027-01-31').tarih,'2027-02-28');
});
test('süre, öncelik, saat, ajan',()=>{
  const [r]=O.opsAyristir("Acil: yarın saat 14:30'da Claude MAVİ giriş hatasını 2 saat düzeltsin",BUGUN,P);
  assert.equal(r.dk,120);assert.equal(r.oncelik,1);assert.equal(r.saat,'14:30');assert.equal(r.atanan,'claude');assert.equal(r.tip,'teknik');assert.equal(r.son,'2026-12-15');
  const [m]=O.opsAyristir('Tasarımcıya mail at',BUGUN,[]);assert.equal(m.tip,'eposta');assert.equal(m.kisi,'Tasarımcı');assert.equal(m.son,'');
});
const g=(id,o)=>Object.assign({id,baslik:id,durum:'planned',oncelik:2,dk:30,atanan:'dogukan',son:'',plan:'',proje:''},o);
test('gün planı kapasiteyi aşmaz, sığmayanı gizlemez',()=>{
  const l=[g('a',{son:BUGUN,dk:60}),g('b',{son:'2026-12-10',dk:45,oncelik:1}),g('c',{plan:BUGUN,dk:30}),g('d',{son:'2026-12-15'}),
    g('e',{son:BUGUN,atanan:'claude'}),g('f',{son:BUGUN,durum:'waiting_approval'}),g('h',{son:BUGUN,durum:'cancelled'})];
  const r=O.opsGunPlanla(l,BUGUN,120,'');
  assert.deepEqual(r.plan.map(x=>x.id),['b','a']);assert.deepEqual(r.sigmayan.map(x=>x.id),['c']);assert.equal(r.dk,105);assert.equal(r.gecikmis,1);
  assert.deepEqual(r.yarin.map(x=>x.id),['d']);assert.deepEqual(r.ajan.map(x=>x.id),['e']);assert.deepEqual(r.onay.map(x=>x.id),['f']);
});
test('gün planı: tek büyük iş yine görünür; biten süre kapasiteden düşer; öneri yalnız günün projesinden',()=>{
  assert.equal(O.opsGunPlanla([g('a',{son:BUGUN,dk:300})],BUGUN,120,'').plan.length,1);
  const l=[g('a',{durum:'completed',bitti:BUGUN,dk:90}),g('b',{son:BUGUN,dk:45}),g('x',{proje:'mavi'})];
  const r=O.opsGunPlanla(l,BUGUN,120,'mavi');assert.deepEqual(r.sigmayan.map(x=>x.id),['b']);assert.equal(r.oneri.length,0);
  const s=O.opsGunPlanla([g('x',{proje:'mavi'}),g('y',{proje:'ev'})],BUGUN,120,'mavi');assert.deepEqual(s.oneri.map(x=>x.id),['x']);
});
test('içe aktarma: var olanı ezmez, bozuk alanı temizler',()=>{
  const p={projeler:[{id:'mavi',ad:'M'},{id:'x y',ad:'bozuk'}],gorevler:[{id:'t1',baslik:'İş',tip:'yok',durum:'zzz',dk:-5,baglar:[{ad:'k',url:'javascript:alert(1)'}]},{id:'t1',baslik:'tekrar'}],ayar:{kapasite:120,gunler:{1:'mavi'}}};
  const r=O.opsIceAktar(p,()=>false,()=>false,1);
  assert.equal(r.projeler.length,1);assert.equal(r.hatali,1);assert.equal(r.atlanan,1);
  assert.equal(r.gorevler[0].tip,'genel');assert.equal(r.gorevler[0].durum,'planned');assert.equal(r.gorevler[0].baglar.length,0);assert.equal(r.ayar.gunler[1],'mavi');
  assert.equal(O.opsIceAktar(p,()=>true,()=>true,1).gorevler.length,0);
});

test('e-posta şablonu: notları yerleştirir, bilinmeyeni boş bırakır',()=>{
  const r=O.opsMailOner({amac:'gorusme',proje:'MAVİ',kisi:'Ayşe Hanım',not:'ilk sürüm hazır\nprogram takvimini öğrenmek istiyorum',imza:''});
  assert.equal(r.konu,'MAVİ için görüşme talebi');assert.match(r.govde,/^Merhaba Ayşe Hanım,/);assert.match(r.govde,/İlk sürüm hazır\. Program takvimini/);assert.match(r.govde,/\[adın\]$/);
  assert.ok(!/[—–]/.test(r.govde));
  assert.equal(O.opsMailto({kime:'a@b.co',konu:'x & y',govde:'1\n2'}),'mailto:a@b.co?subject=x%20%26%20y&body=1%0D%0A2');
});
test('yanıt bekleyen e-posta günü gelince takibe düşer',()=>{
  const l=[g('a',{durum:'waiting_response',takip:BUGUN}),g('b',{durum:'waiting_response',takip:'2026-12-20'})],r=O.opsGunPlanla(l,BUGUN,120,'');
  assert.deepEqual(r.takip.map(x=>x.id),['a']);assert.deepEqual(r.yanit.map(x=>x.id),['b']);
  const n=O.opsGorevNormal({id:'q1',baslik:'x',eposta:{kime:'a@b.co'},takip:'bozuk'},1);assert.equal(n.eposta.kime,'a@b.co');assert.equal(n.takip,'');assert.equal(O.opsGorevNormal({id:'q',baslik:'x'},1).eposta,null);
});
test('günüm: sıralama, bozuk kayıt, saatli görev, doldurma',()=>{
  const v={l:[{id:'2',b:'14:00',s:'13:00',ad:'B'},{id:'1',b:'09:00',s:'10:00',ad:'A'},{id:'3',b:'99:00',ad:'X'}]};
  assert.deepEqual(O.opsGunNormal(v).l.map(x=>x.ad+x.s),['A10:00','B14:30']);
  const c=O.opsGunCizelge(v,[g('t',{saat:'12:00',son:BUGUN,dk:45}),g('u',{saat:'12:00',son:'2026-12-15'})],BUGUN);assert.deepEqual(c.map(x=>x.b+'-'+x.s),['09:00-10:00','12:00-12:45','14:00-14:30']);
  const d=O.opsGunDoldur(v,[['08:00','08:30'],['08:30','09:00'],['09:00','12:15'],['12:15','13:45'],['23:30','24:00']],['Koşu','Koşu','İş','Antrenman','Kitap'],()=>'k');
  assert.equal(d.eklenen,3);assert.deepEqual(d.l.map(x=>x.ad+' '+x.b+'-'+x.s),['Koşu 08:00-09:00','A 09:00-10:00','Antrenman 12:15-13:45','B 14:00-14:30','Kitap 23:30-24:00']);
});

const GP=[{id:'mavi',ad:'MAVİ',takma:['mavi app']},{id:'sir',ad:'Kuruluş'}];
test('Issue ↔ görev gidiş dönüş; kişi, iletişim ve e-posta GitHub’a gitmez',()=>{
  const t=O.opsGorevNormal({id:'p1-a',baslik:'Yaz',aciklama:'İlk satır\n\nikinci',proje:'mavi',tip:'eposta',alan:'hukuk',durum:'waiting_response',oncelik:1,son:'2026-12-21',takip:'2026-12-21',dk:30,atanan:'claude',aksiyon:'Takip et',beklenen:'Tarih',
    baglar:[{ad:'',url:'https://example.com/a'}],kisi:'GİZLİKİŞİ',iletisim:'0500GİZLİ',eposta:{kime:'gizli@example.com',konu:'k',govde:'GİZLİMETİN'}},1);
  const y=O.opsGhYaz(t);assert.ok(!/GİZLİ|gizli/.test(JSON.stringify(y)));
  const g=O.opsGhOku({number:7,title:y.title,body:y.body.replace(/\n/g,'\r\n'),labels:y.labels.map(name=>({name})),state:'open',created_at:'2026-12-14T10:00:00Z',updated_at:'2026-12-14T11:00:00Z'},GP);
  assert.equal(g.id,'p1-a');assert.equal(g.gh,7);assert.deepEqual(O.opsGhFark(t,g),{});assert.equal(g.beklenen,'Tarih');
});
test('ajanın serbest yazdığı Issue okunur; tanınmayan satır ve etiket korunur',()=>{
  const g=O.opsGhOku({number:9,title:'Araştır',state:'open',labels:['bug'],body:'Metin\n\n### Cockpit\n**Proje:** MAVİ app\n- Öncelik: Yüksek\nSorumlu: ChatGPT\nTür: Telefon görüşmesi\nSüre (dk): 45 dk\nHazırlayan: ChatGPT\nSon tarih: yarın\nÖzel alan: kalsın'},GP);
  assert.equal(g.id,'i9');assert.equal(g.proje,'mavi');assert.equal(g.oncelik,1);assert.equal(g.atanan,'chatgpt');assert.equal(g.tip,'telefon');assert.equal(g.dk,45);assert.equal(g.hazirlayan,'chatgpt');assert.equal(g.durum,'inbox');assert.equal(g.son,'');
  const y=O.opsGhYaz(g);assert.ok(y.labels.includes('bug'));assert.match(y.body,/Özel alan: kalsın/);assert.match(y.body,/Kimlik: i9/);
  const b=O.opsGhOku({number:3,title:'x',state:'open',labels:[]},GP);assert.equal(b.durum,'inbox');assert.equal(b.proje,'');
  assert.equal(O.opsGhOku({number:4,title:'x',state:'open',labels:['proje:yeni'],body:''},GP).ghProje,'yeni');
});
test('kapalı Issue tamamlandı ya da iptal; yeniden açılan görev açık',()=>{
  const k=(o)=>O.opsGhOku(Object.assign({number:1,title:'x',labels:['durum:planned'],body:''},o),GP);
  const t=k({state:'closed',state_reason:'completed',closed_at:'2026-12-14T22:30:00Z'});assert.equal(t.durum,'completed');assert.equal(t.bitti,'2026-12-15');
  assert.equal(k({state:'closed',state_reason:'not_planned'}).durum,'cancelled');assert.equal(k({state:'open',labels:['durum:completed']}).durum,'planned');
  assert.equal(O.opsGhYaz(t).state_reason,'completed');
});
test('çakışma: farklı alanlar birleşir, aynı alan sorulur',()=>{
  const e=O.opsGorevNormal({id:'a1',baslik:'A',dk:30,oncelik:2},1),y={...e,dk:60,durum:'completed'},d=O.opsGhFark(e,y);
  assert.deepEqual(Object.keys(d).sort(),['dk','durum']);
  let r=O.opsGhUygula({...e,baslik:'Uzakta'},d);assert.equal(r.g.baslik,'Uzakta');assert.equal(r.g.dk,60);assert.deepEqual(r.cak,{});
  r=O.opsGhUygula({...e,dk:45},d);assert.equal(r.g.dk,45);assert.equal(r.g.durum,'completed');assert.deepEqual(r.cak,{dk:[45,60]});
  assert.deepEqual(O.opsGhBirles({dk:[30,60]},{dk:[60,90],son:['','2026-12-20']}),{dk:[30,90],son:['','2026-12-20']});assert.deepEqual(O.opsGhBirles({dk:[30,60]},{dk:[60,30]}),{});
});
test('benzer başlık ve yorum okuma',()=>{
  const l=[g('a',{baslik:'Mali müşavir adaylarıyla görüşme ayarla'}),g('b',{baslik:'Soru havuzunu genişlet'})];
  assert.equal(O.opsBenzer('İki mali müşavir ile görüşme ayarla',l).id,'a');assert.equal(O.opsBenzer('Kapak tasarımını seç',l),null);assert.equal(O.opsBenzer('Mali müşavir görüşme ayarla',l,'a'),null);
  const y=O.opsYorumOku({id:1,issue_url:'https://api.github.com/repos/a/b/issues/12',created_at:'2026-12-14T10:00:00Z',body:'**RAPOR (Claude):** Giriş ekranı bitti'});
  assert.equal(y.no,12);assert.equal(y.tur,'RAPOR');assert.equal(y.kim,'Claude');assert.equal(y.metin,'Giriş ekranı bitti');assert.equal(O.opsYorumOku({body:'merhaba'}).tur,'');
});

test('gün planı: ajan önerisi onaysız plana girmez, e-posta taslağı ayrı listede',()=>{
  const r=O.opsGunPlanla([g('a',{son:BUGUN,durum:'inbox',hazirlayan:'chatgpt'}),g('b',{durum:'planned',eposta:{konu:'x'}}),g('c',{durum:'planned',son:BUGUN,hazirlayan:'claude'})],BUGUN,120,'');
  assert.deepEqual(r.plan.map(x=>x.id),['c']);assert.deepEqual(r.hazir.map(x=>x.id),['a']);assert.deepEqual(r.eposta.map(x=>x.id),['b']);assert.equal(r.inbox.length,0);
});
