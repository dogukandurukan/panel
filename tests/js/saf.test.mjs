// index.html içindeki SAF-BAŞ / SAF-SON bloğunu sınar. Bağımlılıksız: node --test tests/js
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('../../index.html',import.meta.url),'utf8');
const a=html.indexOf('/* SAF-BAŞ'),b=html.indexOf('/* SAF-SON */');
assert.ok(a>0&&b>a,'SAF bloğu bulunamadı');
const S=new Function(html.slice(a,b)+';return {icBirles,gitarSonraki,icHafta,doremiListe,doremiDun,doremiHafta,suGoc,plakaHesap,ulasilabilir,kgYakin,kgKademe,artisIzni,oneriHesap,ogunParcala,seansHazir,basvuruBirlestir,otoHarcama,paraUyari,tekrarIsle,tekrarSirasi,ucEksik,ucSeri,ucSay,kultSec,ofisGunu,serbestGun,v27Mi,V27_GUN,planKur,arsivBirles,hedefTempo,haftaHedef,sigaraHesap,olcumFark,giderGrup,butceDurum,birikimTop,temaHafta,seckiBul,dersHafta,dersDurum};')();
const P={25:2,20:2,15:2,10:2,5:2,2.5:2,1.25:2};

test('su göçü idempotent',()=>{
  assert.deepEqual(S.suGoc(null,4),{log:[{t:0,ml:1000,g:1}],goc:true});
  assert.deepEqual(S.suGoc(null,0),{log:[],goc:false});
  const l=[{t:5,ml:500}];assert.equal(S.suGoc(l,4).log,l);assert.equal(S.suGoc(l,4).goc,false);
});
test('plaka: tam kurulabilen',()=>{
  assert.deepEqual(S.plakaHesap(60,20,P).taraf,[20]);
  assert.deepEqual(S.plakaHesap(62.5,20,P).taraf,[20,1.25]);
  assert.deepEqual(S.plakaHesap(20,20,P).taraf,[]);
  assert.deepEqual(S.plakaHesap(172.5,20,P).taraf,[25,20,15,10,5,1.25]);
});
test('plaka: eldekiyle kurulamaz -> en yakın alt/üst',()=>{
  const r=S.plakaHesap(61,20,P);assert.equal(r.hata,'kurulamaz');assert.equal(r.alt,60);assert.equal(r.ust,62.5);
  const t=S.plakaHesap(200,20,P);assert.equal(t.hata,'kurulamaz');assert.equal(t.alt,177.5);assert.equal(t.ust,null);
  assert.equal(S.plakaHesap(15,20,P).hata,'hafif');
  assert.equal(S.plakaHesap(60,0,P).hata,'bar');
});
test('plaka: tek parça plaka bir tarafa yetmez',()=>{
  const r=S.plakaHesap(40,20,{10:1});assert.equal(r.hata,'kurulamaz');
});
test('ulaşılabilir + kademe',()=>{
  const l=S.ulasilabilir('bb',{bar:20,plakalar:{10:2,5:2}});assert.deepEqual(l,[20,30,40,50]);
  assert.deepEqual(S.ulasilabilir('db',{dambil:[10,12.5,10,15]}),[10,12.5,15]);
  assert.deepEqual(S.ulasilabilir('mk',{makineAdim:5,makineMax:20}),[5,10,15,20]);
  assert.deepEqual(S.ulasilabilir('mk',{makineAdim:5,makine:{'Leg press':[40,20,60]}},'Leg press'),[20,40,60]);
  assert.equal(S.ulasilabilir('bb',{}),null);
  assert.equal(S.kgKademe([20,30,40],30,1,2.5),40);assert.equal(S.kgKademe([20,30,40],30,-1,2.5),20);
  assert.equal(S.kgKademe(null,30,1,2.5),32.5);
});
test('artış izni: verilmeyen geri bildirim temiz sayılmaz',()=>{
  assert.equal(S.artisIzni([{rep:8},{rep:8}]).ok,false);
  assert.equal(S.artisIzni([{rep:8,g:'temiz'},{rep:8,g:'temiz'}]).ok,true);
  assert.equal(S.artisIzni([{rep:8},{rep:8,g:'temiz'}]).ok,true);
  assert.equal(S.artisIzni([{rep:8,g:'form'},{rep:8,g:'temiz'}]).ok,false);
});
test('öneri',()=>{
  const ar={set:3,lo:6,hi:10},liste=[50,52.5,55,57.5,60,62.5];
  assert.equal(S.oneriHesap({ar,recete:0,liste}),null);
  const r1=S.oneriHesap({ar,recete:60,liste,artis:{eski:57.5}});assert.equal(r1.kg,60);
  const r2=S.oneriHesap({ar,recete:60,liste,son:[{kg:60,rep:8,g:'agri'}]});assert.equal(r2.kg,52.5);assert.match(r2.neden,/ağrı/);
  const r3=S.oneriHesap({ar,recete:60,liste,son:[{kg:60,rep:8,g:'form'}]});assert.equal(r3.kg,57.5);
  const r4=S.oneriHesap({ar,recete:60,liste,son:[{kg:60,rep:10},{kg:60,rep:10},{kg:60,rep:10}]});assert.equal(r4.kg,60);assert.match(r4.neden,/artış önerilmez/);
  const r5=S.oneriHesap({ar,recete:60,liste,bugun:[{kg:60,rep:5}]});assert.equal(r5.kg,57.5);
  const r6=S.oneriHesap({ar,recete:60,liste,bugun:[{kg:60,rep:8,g:'temiz'}]});assert.equal(r6.kg,60);assert.equal(r6.tekrar,8);
});
test('öğün kalemleri: belirsiz miktar boş kalır',()=>{
  const l=S.ogunParcala('150g ızgara tavuk + 2 dilim ekmek, salata ve 1 yk zeytinyağı');
  assert.deepEqual(l,[{miktar:'150g',ad:'ızgara tavuk'},{miktar:'2 dilim',ad:'ekmek'},{miktar:'',ad:'salata'},{miktar:'1 yk',ad:'zeytinyağı'}]);
  assert.deepEqual(S.ogunParcala('Menemen (3 yumurta, 1 yk zeytinyağı)'),[{miktar:'',ad:'Menemen (3 yumurta, 1 yk zeytinyağı)'}]);
  assert.deepEqual(S.ogunParcala(''),[]);
});

const H=new Function(html.slice(a,b)+';return {hatAyarNormal,eksikKayitlar,HAT_OZET_SAAT};')();
test('hatırlatma ayarı: varsayılan ve kırpma (push_feed.ayar_normal aynası)',()=>{
  assert.deepEqual(H.hatAyarNormal(null),{antOnceDk:0,aksam:'',sessizBas:'',sessizSon:'',ust:0,uc:1});
  assert.equal(H.hatAyarNormal({uc:0}).uc,0);
  const x=H.hatAyarNormal({antOnceDk:'999',aksam:'19:13',ust:-3,sessizBas:'23:00',sessizSon:'23:00'});
  assert.equal(x.antOnceDk,120);assert.equal(x.aksam,'');assert.equal(x.ust,0);assert.equal(x.sessizBas,'');
  const y=H.hatAyarNormal({aksam:'21:30',sessizBas:'23:00',sessizSon:'07:30',ust:'5'});
  assert.equal(y.aksam,'21:30');assert.equal(y.sessizSon,'07:30');assert.equal(y.ust,5);
});
test('akşam özeti: kaydedilmiş öğün listelenmez',()=>{
  const oz={tarih:'2026-12-02',ogun:[['Kahvaltı',540,'yedi'],['Öğle',780,''],['Ara',960,'atla'],['Gece',1350,'']],su:[1500,3000],ant:{plan:1}};
  assert.deepEqual(H.eksikKayitlar(oz,'2026-12-02',1260),['1 öğün (Öğle)','su 1,5 / 3 L','antrenman']);
  assert.deepEqual(H.eksikKayitlar(oz,'2026-12-03',1260),['bugün panelde kayıt yok']);
  assert.deepEqual(H.eksikKayitlar({tarih:'x',su:[3000,3000],ant:{plan:1,bitti:1}},'x',1260),[]);
  assert.deepEqual(H.eksikKayitlar({tarih:'x',su:[250,3500]},'x',1260),['su 0,25 / 3,5 L']);
});

test('iki seans kuralı: seansHazir',()=>{
  const r={set:3,lo:8,hi:12};
  const t=(kg,rep,g)=>({kg:String(kg),rep:String(rep),g:g});
  assert.equal(S.seansHazir([t(40,12),t(40,12),t(40,12,'temiz')],r,40),true);
  assert.equal(S.seansHazir([t(40,12),t(40,11),t(40,12,'temiz')],r,40),false,'üst uç tutmadı');
  assert.equal(S.seansHazir([t(40,12),t(40,12),t(40,12)],r,40),false,'Temiz işaretlenmedi');
  assert.equal(S.seansHazir([t(40,12),t(40,12,'cokzor'),t(40,12,'temiz')],r,40),false,'çok zor');
  assert.equal(S.seansHazir([t(20,12),t(40,12),t(40,12,'temiz')],r,40),false,'ısınma sayılmaz, 2 çalışma seti');
  assert.equal(S.seansHazir([t(35,12),t(35,12),t(35,12,'temiz')],r,40),false,'reçetenin altında');
  assert.equal(S.seansHazir([],r,40),false);
});

const D=new Function(html.slice(a,b)+';return {dinlenVarsayilan,sonrakiHareket,bitisSaati};')();
test('dinlenme süresi hareketin türüne göre',()=>{
  for(const [ad,sn] of [['Hack squat',150],['Leg press',150],['Romanian deadlift (RDL)',150],['Chest-supported row',150],['Leg curl (yatarak)',75],['Leg extension',75],['Standing calf raise',75],['Tek kol cable triceps extension (taraf başına)',75],['Dead bug (taraf başına)',60],['Pallof press (taraf başına)',60],['Diz çekme (dirsek destekli)',60],['Reverse pec deck',75]])assert.equal(D.dinlenVarsayilan(ad),sn,ad);
});
test('sıradaki hareket: önce ilerisi, sonra geride kalan',()=>{
  assert.equal(D.sonrakiHareket([true,true,true],0),1);assert.equal(D.sonrakiHareket([true,false,false],2),0);assert.equal(D.sonrakiHareket([false,true,false],1),-1);assert.equal(D.sonrakiHareket([false,false],0),-1);
});
test('unutulan bitirme son setin saatini yazar',()=>{
  const s={0:[{t:'18:24'},{t:'19:20'}],1:[{t:'18:50'}]};assert.equal(D.bitisSaati(s,'21:43'),'19:20');assert.equal(D.bitisSaati(s,'19:30'),'19:30');assert.equal(D.bitisSaati({},'10:00'),'10:00');
});
test('başvuru: e-posta satırı tabloyla birleşir, ikilenmez',()=>{
  const r=S.basvuruBirlestir([['Kuzey GmbH','Data Lead','Berlin','2026-10-01','Bekliyor'],['Mavi','Analist','','2026-10-05','Bekliyor']],
    [{s:'Kuzey',p:'Data Lead (all genders)',gun:'2026-10-01',durum:'Ret'},{s:'Kuzey',p:'ML Engineer',gun:'2026-10-03',durum:'Bekliyor'}]);
  assert.deepEqual(r.map(x=>[x[0],x[1],x[4],x[5]||'']),[['Kuzey GmbH','Data Lead','Ret',''],['Kuzey','ML Engineer','Bekliyor','posta'],['Mavi','Analist','Bekliyor','']]);
  const t=[['Mavi','Analist','','2026-10-05','Ret']];
  assert.equal(S.basvuruBirlestir(t,[{s:'Mavi',p:'Analist',durum:'Bekliyor'}])[0][4],'Ret');
  assert.deepEqual(S.basvuruBirlestir(t,null),t);
});
test('otomatik harcama: elle girilen, döviz ve iade iki kez sayılmaz',()=>{
  const f=(id,tutar,gun,ek)=>Object.assign({id,ad:'Dükkân',tutar,pb:'TRY',gun,kat:'Diğer'},ek);
  const l=[f('a',100,'2026-12-05'),f('b',100.4,'2026-12-06'),f('c',50,'2026-12-07',{pb:'EUR'}),f('d',70,'2026-12-08',{iadeEdildi:true}),
    f('e',30,'2026-12-09',{tur:'iade'}),f('f',20,'2026-11-30'),f('g',10,'2026-12-10')];
  const r=S.otoHarcama(l,[{k:'out',a:'100',d:'2026-12-06'}],'2026-12',['g'],{'Dükkân':'Market'});
  assert.deepEqual(r.map(x=>[x.oto,x.k,x.c,x.a]),[['b','out','Market',100.4],['e','in','Diğer',30]]);
  assert.deepEqual(S.otoHarcama(null,null,'2026-12'),[]);
});
test('para uyarısı: kart 7 gün kala, kapatılan görünmez',()=>{
  const f={kart:{son:'2026-12-30',borc:500},sorunlar:[{ad:'Dizi',gun:'2026-12-06'}]};
  assert.deepEqual(S.paraUyari(f,'2026-12-27',[]).map(x=>x.tur+(x.tur==='kart'?x.gun:'')),['kart3','sorun']);
  assert.deepEqual(S.paraUyari(f,'2026-12-20',['sorun:Dizi:2026-12-06']),[]);
  assert.deepEqual(S.paraUyari(f,'2026-12-31',['sorun:Dizi:2026-12-06']),[]);
  assert.deepEqual(S.paraUyari(null,'2026-12-31'),[]);
});

test('aralıklı tekrar: yanlış 2 gün sonra, doğrular 5 ve 12, sonra çıkar',()=>{
  let t=S.tekrarIsle({},'a',false,'2026-12-30');assert.deepEqual(t,{a:{k:0,g:'2027-01-01'}});
  assert.deepEqual(S.tekrarIsle(t,'a',true,'2026-12-30'),t);      // aynı gün baştan çözmek ilerletmez
  assert.deepEqual(S.tekrarSirasi(t,'2026-12-31'),[]);assert.deepEqual(S.tekrarSirasi(t,'2027-01-01'),['a']);
  t=S.tekrarIsle(t,'a',true,'2027-01-01');assert.equal(t.a.g,'2027-01-06');
  t=S.tekrarIsle(t,'a',true,'2027-01-06');assert.equal(t.a.g,'2027-01-18');
  assert.deepEqual(S.tekrarIsle(t,'a',true,'2027-01-18'),{});
  assert.deepEqual(S.tekrarIsle({},'b',true,'2027-01-18'),{});
});
test('Bugünün 3 işi: seri ve haftalık sayım',()=>{
  const T={de:1,para:{i:0},kul:{id:'x'}};
  assert.deepEqual(S.ucEksik({de:1}),['para dersi','kültür']);assert.deepEqual(S.ucEksik(null).length,3);
  assert.equal(S.ucSeri([{},T,T,null,T]),2);assert.equal(S.ucSeri([T,T,{de:1}]),2);assert.equal(S.ucSeri([{},{},T]),0);
  assert.deepEqual(S.ucSay([T,{de:1},null]),{de:2,para:1,kul:1});
});
test('kültür önerisi: işaretlenen gelmez, sevilenle ortak olan öne geçer',()=>{
  const a=[{id:'1',oz:['X']},{id:'2',oz:['X']},{id:'3',oz:['Y']},{id:'4',oz:['Z']}];
  for(let g=0;g<20;g++){
    const r=S.kultSec(a,{'1':{d:'bitti',p:3}},g,0,false);assert.equal(r.id,'2');assert.equal(r.neden,'X');
    assert.notEqual(S.kultSec(a,{'1':{d:'bitti',p:1}},g,0,false).id,'2');
    assert.equal(S.kultSec(a,{'1':{d:'bitti',p:3}},g,0,true).neden,'');
  }
  assert.equal(S.kultSec([a[0]],{'1':{d:'liste'}},1,0,false),null);
  assert.equal(new Set([0,1,2,3].map(n=>S.kultSec(a,{},5,n,false).id)).size,4);
});
test('para dersleri: 36 ders, 3 farklı şık, açıklama',()=>{
  const P=JSON.parse(readFileSync(new URL('../../kultur.json',import.meta.url),'utf8')).PARA;
  assert.equal(P.length,36);
  P.forEach(x=>{assert.ok(x.length>=6);assert.equal(new Set(x[4]).size,3);assert.ok(x[5].length>10);});
});

test('2027 takvimi: ofis günü, serbest gün, dilimler',()=>{
  assert.deepEqual(['2026-12-29','2027-01-19','2027-01-26','2027-02-23','2027-03-30','2027-01-27'].map(S.ofisGunu),[false,false,true,true,true,false]);
  assert.equal(S.serbestGun('2027-01-02'),false);assert.equal(S.serbestGun('2027-01-09'),true);assert.equal(S.v27Mi('2027-01-03'),false);
  for(let d=0;d<7;d++){const l=S.V27_GUN[d];l.forEach((x,i)=>{if(i)assert.equal(x[0],l[i-1][1]);});assert.equal(l[l.length-1][1],'24:00');}
  assert.equal(S.V27_GUN[3].find(x=>x[0]==='12:15')[2],'Interval koşu');
  assert.ok(!S.V27_GUN[5].some(x=>x[2]==='Kişisel proje'));assert.ok(S.V27_GUN[6].every(x=>!x[2]));
});
test('günün planı: en fazla 5, donar, serbest gün',()=>{
  const K=['de','para','kul'],ids=l=>l.map(x=>x.id);
  const l=S.planKur([],[],[{id:'dun',e:1}],[{id:'a'},{id:'b'}],K,false);
  assert.deepEqual(ids(l),['dun','a','de','para','kul']);assert.equal(l[0].e,1);
  assert.deepEqual(ids(S.planKur(l,[],[],[{id:'z',son:true}],K,false)),ids(l));                 // sonradan gelen yer değiştirmez
  assert.deepEqual(ids(S.planKur([{t:'k',id:'de'}],[],[],[{id:'a'}],K,false)),['a','de','para','kul']);
  assert.deepEqual(ids(S.planKur(l.slice(1),['dun'],[{id:'dun',e:1}],[],K,false)),['a','de','para','kul']);   // çıkarılan geri gelmez
  assert.deepEqual(ids(S.planKur([],[],[{id:'d',e:1}],[{id:'a'},{id:'s',son:true}],K,true)),['s']);
});
test('seri: serbest gün bozmaz',()=>{const T={de:1,para:1,kul:1};assert.equal(S.ucSeri([{},'serbest',T,T]),2);assert.equal(S.ucSeri(['serbest',T]),1);});

test('arşiv: iki kaynak birleşir, silinen ve yıl dışı sayılmaz',()=>{
  const k={'film|A':{d:'bitti',g:'2027-02-01'},'film|B':{d:'liste',g:'2027-02-01'},'kitap|C':{d:'bitti',g:'2026-12-31'}};
  const a=[{id:'1',tur:'film',ad:'a',g:'2027-03-01'},{id:'2',tur:'restoran',ad:'X',g:'2027-03-02'},{id:'3',tur:'gitar',ad:'Y',g:'2027-03-02',sil:1}];
  assert.deepEqual(S.arsivBirles(k,a,'2027-01-01','2027-12-31').map(x=>x.tur+x.ad),['restoranX','filmA']);
  assert.deepEqual(S.arsivBirles(null,null,'2027-01-01','2027-12-31'),[]);
});
test('hedef temposu',()=>{
  assert.equal(S.hedefTempo(52,'2026-12-27'),0);assert.equal(S.hedefTempo(52,'2027-01-07'),0);
  assert.equal(S.hedefTempo(52,'2027-01-08'),1);assert.equal(S.hedefTempo(26,'2027-12-31'),26);
});
test('hafta hedefleri: hedefi olmayan satır çıkmaz',()=>{
  const g=[{spor:1,sporOk:1},{spor:1},{kosu:1,kosuOk:1,de:1},{},{},{},{}];
  assert.deepEqual(S.haftaHedef(g,{n:0,ok:0},null).map(x=>[x[0],x[2],x[3]]),[['antrenman',1,2],['kosu',1,1],['de',1,5]]);
  assert.equal(S.haftaHedef(g,{n:3,ok:1},{film:2}).length,6);
});

test('sigara: gün, kaçamak ve tasarruf',()=>{
  assert.equal(S.sigaraHesap(null,'2027-01-10'),null);
  assert.deepEqual(S.sigaraHesap({bas:'2027-01-12'},'2027-01-10'),{kala:2});
  assert.deepEqual(S.sigaraHesap({bas:'2027-01-01',gunluk:100},'2027-01-05'),{gun:4,icilen:0,para:400});
  assert.deepEqual(S.sigaraHesap({bas:'2027-01-01',gunluk:100,ic:['2027-01-03','2027-01-03']},'2027-01-05'),{gun:2,icilen:1,para:300});
  assert.equal(S.sigaraHesap({bas:'2027-01-01',ic:['2027-01-05']},'2027-01-05').gun,0);
});
test('ölçüm farkı: 21 gün önceki, yoksa ilk kayıt',()=>{
  assert.equal(S.olcumFark({},'2027-01-10'),null);
  assert.equal(S.olcumFark({'2027-01-01':80},'2027-01-10').fark,null);
  const o=S.olcumFark({'2026-11-01':82,'2026-12-10':81,'2027-01-05':80,'2027-01-08':79.6},'2027-01-10');
  assert.equal(o.ref,'2026-12-10');assert.equal(o.fark,-1.4);
});
test('gider grupları, bütçe ve birikim',()=>{
  const l=[{k:'out',c:'Kira',a:600},{k:'out',c:'Market',a:'300'},{k:'out',c:'Bilinmeyen',a:100},{k:'in',c:'Maaş',a:9999}];
  const g=S.giderGrup(l);assert.equal(g.top,1000);assert.deepEqual(g.l.map(x=>[x.id,x.y]),[['ev',60],['yas',30],['dig',10]]);
  assert.deepEqual(S.butceDurum(l,{Market:200,Kira:1000,Fatura:0}).map(x=>x.ad),['Market','Kira']);
  const b={tur:'aylik',l:[{g:'2027-01-02',a:50},{g:'2026-12-02',a:70}]};
  assert.equal(S.birikimTop(b,'2027-01'),50);assert.equal(S.birikimTop(Object.assign({},b,{tur:'toplam'}),'2027-01'),120);
});

test('haftalık seçki: tema haftası, tekrar yok',()=>{
  assert.deepEqual(S.temaHafta('2027-01-04'),{ay:0,i:0});
  assert.deepEqual(S.temaHafta('2026-12-28'),{ay:11,i:4});
  const L=['a','b','c'],p='2027-01-11',f=k=>S.seckiBul('film',L,1,k,p);
  assert.equal(f({}),'b');
  assert.equal(f({'film|b':{d:'bitti',g:'2027-01-12'}}),'b');
  assert.equal(f({'film|b':{d:'bitti',g:'2027-01-09'}}),'c');
  assert.equal(f({'film|b':{d:'degil'},'film|c':{d:'liste'}}),'a');
  assert.equal(f({'film|a':{d:'degil'},'film|b':{d:'degil'},'film|c':{d:'degil'}}),'');
});
test('ders haftası dönüşümlü, durum kayıttan',()=>{
  assert.deepEqual(['2026-12-28','2027-01-04','2027-01-11','2027-01-18','2027-01-25'].map(p=>S.dersHafta(p)[1][0]),['dj','en','gitar','dj','en']);
  const D=[['x'],['y'],['z']];
  assert.deepEqual(S.dersDurum('ai',D,{'ai-x':{g:'2027-01-05',ok:1},'ai-y':{g:'2027-01-05',ok:1,sil:1},'en-z':{g:'2027-01-05'}},'2027-01-04','2027-01-10'),{n:1,top:3,hafta:1,sira:'y'});
  assert.equal(S.dersDurum('ai',D.slice(0,1),{'ai-x':{g:'2027-01-05',ok:0}},'2027-01-04','2027-01-10').sira,'x');
});
test('dersler.json ve temalar tutarlı',()=>{
  const oku=f=>JSON.parse(readFileSync(new URL('../../'+f,import.meta.url),'utf8')),D=oku('dersler.json').DERS,K=oku('kultur.json');
  for(const a in D){assert.ok(D[a].l.length>=8,a);assert.equal(new Set(D[a].l.map(x=>x[0])).size,D[a].l.length);
    D[a].l.forEach(x=>{assert.ok(x.length===7||x.length===8,x[0]);assert.ok(/^[a-z]+$/.test(x[0]));(x[6]?[x[6]]:[]).concat((x[7]||{}).s||[]).forEach(q=>{assert.equal(q.length,5,x[0]);assert.equal(new Set(q.slice(1,4)).size,3);});});}
  assert.equal(K.TEMA.length,12);
  K.TEMA.forEach(t=>[['FILMS',2,5],['BOOKS',3,3],['ARTISTS',4,5]].forEach(([k,i,n])=>{assert.equal(t[i].length,n);t[i].forEach(ad=>assert.ok(K[k].some(x=>x[0]===ad),ad));}));
});
test('Inner World: 52 hafta tekrarsız soru, yazılar senkrona girmez',()=>{
  const g=(p,n)=>new Date(Date.parse(p)+n*6048e5).toISOString().slice(0,10),L=Array.from({length:52},(_,i)=>S.icHafta(g('2027-01-04',i)));
  assert.deepEqual(L[0],{t:0,s:0});assert.equal(new Set(L.map(x=>x.t+'.'+x.s)).size,52);assert.deepEqual(S.icHafta('2026-12-28'),{t:12,s:3});
  const IC=JSON.parse(readFileSync(new URL('../../kultur.json',import.meta.url),'utf8')).IC;assert.equal(IC.length,13);IC.forEach(x=>assert.equal(x[1].length,4));
  const sk=html.match(/const SYNC_SKIP=.*;/)[0],sy=html.match(/const syncable=.*;/)[0],f=new Function(sk+sy+'return syncable;')();
  ['d:ic:2027-01-04:0.0','d:ic:2027-01-04:x','d:icDek','d:icSil','d:sigara','d:vucut'].forEach(k=>assert.ok(!f(k),k));assert.ok(f('d:uc:2027-01-04'));
});
test('Doremi cümleleri kayda dayanır',()=>{
  assert.equal(S.doremiDun([]),'');assert.equal(S.doremiDun([['Almanca',false]]),'Dünden kayıt yok.');
  assert.equal(S.doremiDun([['antrenman',true],['Almanca',false],['para dersi',false]]),'Dün antrenman tamam, Almanca ve para dersi kaldı.');
  assert.equal(S.doremiDun([['koşu',true],['Almanca',true]]),'Dün koşu ve Almanca tamam.');
  const H=[['antrenman','4 antrenman',4,4],['de','Almanca, 5 gün',1,5],['film','1 film',0,1]];
  assert.equal(S.doremiHafta(H,5).metin,'Önce şuna bak: 1 film (0 / 1).');
  assert.equal(S.doremiHafta(H,2).metin,'Önce şuna bak: 1 film (0 / 1). Almanca 5 gün bu hafta tamamlanmaz; yapabildiğin kadarı yeter.');
  assert.equal(S.doremiHafta(H,0).metin,'1 / 3 hedef tamam. Yarım kalan: Almanca 5 gün (1 / 5). Hiç başlanmayan: 1 film.');
  assert.ok(S.doremiHafta([['de','Almanca, 5 gün',0,5]],0).bos);
});
test('AI dersleri derin, projeler adımlı; gitar adımları geçerli',()=>{
  const D=JSON.parse(readFileSync(new URL('../../dersler.json',import.meta.url),'utf8')).DERS,A=new Function(html.match(/const AKOR=[^;]*;/)[0]+'return AKOR;')();
  D.ai.l.forEach(x=>{const d=x[7];if(d.g){assert.equal(d.g.length,6,x[0]);assert.equal(new Set(d.g.map(g=>g[0])).size,6);}else{assert.equal(d.b.length,3,x[0]);assert.equal(d.s.length,3,x[0]);assert.equal(d.y.length,3,x[0]);}assert.equal(d.o.length,2);});
  Object.keys(A).forEach(k=>{assert.ok(/^[x0-4]{6}$/.test(A[k][0]),k);assert.ok(/^[0-4]{6}$/.test(A[k][1]),k);[...A[k][0]].forEach((p,i)=>assert.equal(p==='x'||p==='0',A[k][1][i]==='0',k));});
  const H={};D.gitar.l.forEach(x=>{const a=x[7].a;assert.equal(a.reduce((t,s)=>t+s[1],0),x[5],x[0]);a.forEach(s=>{(s[3].ak||[]).forEach(k=>assert.ok(A[k],k));if(s[3].vr)assert.ok(/^[DU-]{8}$/.test(s[3].vr));
    if(s[3].tab)assert.equal(new Set(s[3].tab.split('\n').map(l=>l.length)).size,1);const h=s[3].hz;if(h){assert.ok(h[2]<h[3]);if(H[h[0]])assert.deepEqual(H[h[0]],h);H[h[0]]=h;}});});
});
test('gitar hızı son çalışmadan',()=>{
  assert.equal(S.gitarSonraki(null,60,'bpm'),60);assert.equal(S.gitarSonraki({b:60,t:1},50,'bpm'),64);assert.equal(S.gitarSonraki({b:60,t:0},50,'bpm'),56);assert.equal(S.gitarSonraki({b:40,t:0},50,'bpm'),40);assert.equal(S.gitarSonraki({b:22,t:1},15,'geçiş'),22);
});
test('şifreli yedek: son yazan kazanır, silinen geri gelmez',()=>{
  const f=(a,b)=>S.icBirles(a,b);
  assert.deepEqual(f({a:{z:1}},{}),{yaz:['a'],al:[]});assert.deepEqual(f({},{a:{z:1}}),{yaz:[],al:['a']});
  assert.deepEqual(f({a:{z:2}},{a:{z:1}}),{yaz:['a'],al:[]});assert.deepEqual(f({a:{z:1}},{a:{z:2,sil:1}}),{yaz:[],al:['a']});
  assert.deepEqual(f({a:{z:3,sil:1}},{a:{z:2}}),{yaz:['a'],al:[]});assert.deepEqual(f({a:{z:2}},{a:{z:2}}),{yaz:[],al:[]});
  assert.deepEqual(f({a:{z:3,sil:1}},{}),{yaz:[],al:[]});assert.deepEqual(f({},{a:{z:3,sil:1}}),{yaz:[],al:[]});
});
test('bakım adımları: hazır listenin her satırında, doğru kalıpla',()=>{
  const B=new Function(html.match(/const BAKIM_VARS=\[.*?\];/)[0]+html.match(/const BAKIM_NASIL=\[[\s\S]*?\n(?=const bakimNasil)/)[0]+html.match(/const bakimNasil=.*;/)[0]+'return {V:BAKIM_VARS,N:BAKIM_NASIL,f:bakimNasil};')();
  assert.deepEqual(B.V.map(x=>B.N.indexOf(B.f(x.ad))),[0,1,2,3]);assert.equal(B.f('Diş ipi'),null);
  B.N.forEach(n=>{assert.equal(n.length,4);n[2].forEach(a=>assert.equal(a.length,3));});
});
