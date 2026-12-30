/* Talep kaydı (Supabase): müşteri talebi gönderir, Cataless ürün başına stok ve termin yazar (talepler.html), müşteri "Taleplerim"de görür.
   Bağlantı bilgisi şifreli sayfa verisinden gelir. Müşteri tabloya erişemez; yalnız kendi anahtarıyla iki işlev çağırır:
   bayi_talep_gonder, bayi_talep_liste. Veritabanı kurulumu özel depoda: cataless-uretim-recete/dogrudan/kurulum.sql */
const TalepKayit=(()=>{ "use strict";
  const LOC={tr:"tr-TR",en:"en-US",es:"es-ES"};
  const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const RENK={yeni:"info",inceleniyor:"warn",onaylandi:"ok",uretimde:"warn",hazir:"ok",teslim:"mute",iptal:"bad"};
  const L={
   tr:{sekme:"Taleplerim",lead:"Gönderdiğiniz talepler ile Cataless'in ürün başına yazdığı stok ve termin bilgisi.",nak:"Nakliye bedeli",palet:"palet",durum:{yeni:"Gönderildi",inceleniyor:"İnceleniyor",onaylandi:"Onaylandı",uretimde:"Üretimde",hazir:"Hazır",teslim:"Teslim edildi",iptal:"İptal"},
     stok:{var:"Stokta var",kismi:"Kısmen stokta",yok:"Stokta yok, üretilecek"},urun:"Ürün",adet:"Adet",tutar:"Tutar",st:"Stok",termin:"Termin",bekle:"Cevap bekleniyor",istek:"Özel talep",not:"Cataless notu",yok:"Henüz talep göndermediniz.",hata:"Talepler yüklenemedi. Bağlantıyı kontrol edip yenileyin.",yenile:"Yenile",yuk:"Yükleniyor…",cevap:"Son cevap",ad:"adet",toplam:"Toplam"},
   en:{sekme:"My requests",lead:"The requests you have sent, with the stock and lead time Cataless has given for each product.",nak:"Freight",palet:"pallet(s)",durum:{yeni:"Sent",inceleniyor:"Under review",onaylandi:"Confirmed",uretimde:"In production",hazir:"Ready",teslim:"Delivered",iptal:"Cancelled"},
     stok:{var:"In stock",kismi:"Partly in stock",yok:"Not in stock, to be produced"},urun:"Product",adet:"Qty",tutar:"Amount",st:"Stock",termin:"Lead time",bekle:"Awaiting reply",istek:"Special request",not:"Note from Cataless",yok:"You have not sent any requests yet.",hata:"Could not load the requests. Check the connection and refresh.",yenile:"Refresh",yuk:"Loading…",cevap:"Last reply",ad:"pcs",toplam:"Total"},
   es:{sekme:"Mis solicitudes",lead:"Las solicitudes enviadas, con el stock y el plazo que Cataless ha indicado para cada producto.",nak:"Transporte",palet:"palé(s)",durum:{yeni:"Enviada",inceleniyor:"En revisión",onaylandi:"Confirmada",uretimde:"En producción",hazir:"Lista",teslim:"Entregada",iptal:"Cancelada"},
     stok:{var:"En stock",kismi:"Parcialmente en stock",yok:"Sin stock, se fabricará"},urun:"Producto",adet:"Cant.",tutar:"Importe",st:"Stock",termin:"Plazo",bekle:"Pendiente de respuesta",istek:"Petición especial",not:"Nota de Cataless",yok:"Aún no ha enviado solicitudes.",hata:"No se pudieron cargar las solicitudes. Compruebe la conexión y actualice.",yenile:"Actualizar",yuk:"Cargando…",cevap:"Última respuesta",ad:"uds.",toplam:"Total"}};
  const para=(v,d)=>new Intl.NumberFormat(LOC[d||"tr"],{minimumFractionDigits:2,maximumFractionDigits:2}).format(v)+" $";
  const gun=(s,d,saat)=>s?new Date(/^\d{4}-\d\d-\d\d$/.test(s)?s+"T12:00:00":s).toLocaleString(LOC[d||"tr"],{day:"2-digit",month:"2-digit",year:"numeric",...(saat?{hour:"2-digit",minute:"2-digit"}:{})}):"";
  const chip=(durum,d)=>`<span class="chip ${RENK[durum]||"mute"}">${esc(L[d||"tr"].durum[durum]||durum)}</span>`;
  async function rpc(c,ad,veri){ const r=await fetch(c.url+"/rest/v1/rpc/"+ad,{method:"POST",cache:"no-store",signal:AbortSignal.timeout?AbortSignal.timeout(20000):undefined,headers:{apikey:c.key,"Content-Type":"application/json"},body:JSON.stringify({p_anahtar:c.anahtar,...veri})});
    if(!r.ok) throw new Error("kayıt "+r.status); return r.json(); }
  let sayac=0;
  const kutu=(t,d)=>{ const X=L[d], S=t.veri.satirlar||[], C=(t.cevap&&t.cevap.satirlar)||{};
    return `<div class="panel" style="margin-bottom:14px"><div class="ph" style="flex-wrap:wrap"><h2>${esc(t.no)}</h2>${chip(t.durum,d)}<span class="note" style="margin-left:auto">${esc(gun(t.olusturma,d,true))}${t.cevap_zamani?` · ${esc(X.cevap)}: ${esc(gun(t.cevap_zamani,d,true))}`:""}</span></div>
      <div class="tablebox"><table class="t"><thead><tr><th>${X.urun}</th><th class="num">${X.adet}</th><th class="num">${X.tutar}</th><th>${X.st}</th><th>${X.termin}</th></tr></thead><tbody>${S.map((s,i)=>{ const c=C[i]||{}, dolu=c.stok||c.adet||c.termin||c.not;
        return `<tr><td><b>${esc(s.ad)}</b>${s.ozel?`<div class="note">${esc(X.istek)}: ${esc(s.ozel)}</div>`:""}</td><td class="num">${esc(s.n)}</td><td class="num">${s.f!=null?para(s.f*s.n,d):"–"}</td>`
          +(dolu?`<td>${c.stok?`<b>${esc(X.stok[c.stok]||c.stok)}</b>`:""}${c.adet?` ${esc(c.adet)} ${X.ad}`:""}${c.not?`<div class="note">${esc(c.not)}</div>`:""}</td><td><b>${esc(gun(c.termin,d))||"–"}</b></td>`:`<td colspan="2"><span class="note">${esc(X.bekle)}</span></td>`)+`</tr>`; }).join("")}
      ${t.veri.nakliye?`<tr><td><b>${esc(X.nak)}</b></td><td class="num">${esc(t.veri.nakliye.palet)} ${esc(X.palet)}</td><td class="num">${para(t.veri.nakliye.palet*t.veri.nakliye.birim,d)}</td><td colspan="2"></td></tr>`:""}${t.veri.top?`<tr class="ara"><td colspan="2">${X.toplam}</td><td class="num"><b>${para(t.veri.top,d)}</b></td><td colspan="2"></td></tr>`:""}</tbody></table></div>
      ${t.cevap&&t.cevap.not?`<div style="padding:12px 14px;border-top:1px solid var(--line)"><b>${esc(X.not)}:</b> <span style="white-space:pre-wrap">${esc(t.cevap.not)}</span></div>`:""}</div>`; };
  // müşterinin kendi talepleri; ekran açık kaldıkça dakikada bir yenilenir
  function taleplerim(kap,c,d){ const X=L[d]||L.tr, ben=++sayac; let son=null;
    kap.innerHTML=`<div class="sayfa-bas"><div class="grow"><h1 class="view">${X.sekme}</h1></div><button type="button" class="btn" data-tky>${X.yenile}</button></div><p class="lead">${X.lead}</p><div data-tkl><div class="panel"><div class="empty">${X.yuk}</div></div></div>`;
    const yaz=async()=>{ const l=kap.querySelector("[data-tkl]"); try{ const R=await rpc(c,"bayi_talep_liste",{}), s=JSON.stringify(R); if(ben!==sayac||!kap.isConnected||s===son) return; son=s;
        l.innerHTML=R.length?R.map(t=>kutu(t,d)).join(""):`<div class="panel"><div class="empty"><b>${X.yok}</b></div></div>`; }
      catch(_){ if(ben===sayac&&son===null&&l) l.innerHTML=`<div class="banner bad">${X.hata}</div>`; } };
    kap.querySelector("[data-tky]").onclick=()=>{ son=null; yaz(); }; yaz();
    const z=setInterval(()=>{ if(ben!==sayac||!kap.isConnected) return clearInterval(z); if(document.visibilityState==="visible") yaz(); },60000); }
  return { L, esc, para, gun, chip, taleplerim, ad:d=>(L[d]||L.tr).sekme, gonder:(c,no,veri)=>rpc(c,"bayi_talep_gonder",{p_no:no,p_veri:veri}) };
})();
