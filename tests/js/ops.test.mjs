// index.html içindeki OPS-SAF bloğu. Adlar UYDURMA (depo herkese açık). node --test tests/js/*.test.mjs
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../../index.html',import.meta.url),'utf8');
const a=html.indexOf('/* OPS-SAF-BAŞ'),b=html.indexOf('/* OPS-SAF-SON */');
assert.ok(a>0&&b>a,'OPS-SAF bloğu bulunamadı');
const O=new Function(html.slice(a,b)+';return {opsTarihBul,opsParcala,opsAyristir,opsGunPlanla,opsGoc,opsIceAktar,opsAyarNormal,opsFiil};')();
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
test('eski görev göçü idempotent, aynı metinler ayrı kalır',()=>{
  const e=[{text:'Süt al',done:false},{text:'Süt al',done:true},{text:' ',done:false}],v={};
  const r=O.opsGoc(e,id=>v[id],BUGUN,1);assert.equal(r.length,2);assert.equal(r[1].durum,'completed');assert.equal(r[1].bitti,undefined);
  r.forEach(x=>v[x.id]=1);assert.equal(O.opsGoc(e,id=>v[id],BUGUN,2).length,0);
});
test('içe aktarma: var olanı ezmez, bozuk alanı temizler',()=>{
  const p={projeler:[{id:'mavi',ad:'M'},{id:'x y',ad:'bozuk'}],gorevler:[{id:'t1',baslik:'İş',tip:'yok',durum:'zzz',dk:-5,baglar:[{ad:'k',url:'javascript:alert(1)'}]},{id:'t1',baslik:'tekrar'}],ayar:{kapasite:120,gunler:{1:'mavi'}}};
  const r=O.opsIceAktar(p,()=>false,()=>false,1);
  assert.equal(r.projeler.length,1);assert.equal(r.hatali,1);assert.equal(r.atlanan,1);
  assert.equal(r.gorevler[0].tip,'genel');assert.equal(r.gorevler[0].durum,'planned');assert.equal(r.gorevler[0].baglar.length,0);assert.equal(r.ayar.gunler[1],'mavi');
  assert.equal(O.opsIceAktar(p,()=>true,()=>true,1).gorevler.length,0);
});
