/* CATALESS özel paket hesaplayıcı (anlaşma ve satıcı sayfaları ortak).
   Paket(el, {veri, anahtar, basamaklar(fiyat, aile) -> {adimlar:[{l,v,s,cls}], satis, alis}, karEtiketi})
   veri: {sistemBolen, hucreler:[{kod,ad,kimya,tip,v,ah,max,min}], fiyat:{AİLE:{hucre:{kod:$}, kasaKwh,bms,modul,bara,civata,kablo,pabuc,konn,makaron,ambalaj}}}
   Hesap: hücre×adet + kWh×kasa + BMS + modül/hücre + bara/kWh + paket başı kalemler. */
(function(){
"use strict";
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const nf2=new Intl.NumberFormat("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2}), nf1=new Intl.NumberFormat("tr-TR",{minimumFractionDigits:1,maximumFractionDigits:1});
const nfq=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:3}), nf0=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:0});
const usd=v=>v==null||!isFinite(v)?"–":nf2.format(v)+" $", tl=v=>v==null||!isFinite(v)?"–":nf2.format(v)+" ₺";
const num=x=>{ if(x==null) return null; x=String(x).trim().replace(/\s|%|\$/g,""); if(!x) return null; if(x.includes(",")) x=x.replace(/\./g,"").replace(",","."); else if(/^\d{1,3}(\.\d{3})+$/.test(x)) x=x.replace(/\./g,""); const n=Number(x); return isNaN(n)?null:n; };
const fin=v=>v==null||v===""?"":String(+(+v).toFixed(6)).replace(".",",");
const UYG=[["FORKLIFT","Forklift"],["TRANSPALET","Transpalet / istif"],["MANLIFT","Manlift / temizlik / genel kullanım"],["ESS","Enerji depolama (ESS)"],["E-BIKE","E-bike / hafif mobilite"],["TÜMÜ","Diğer"]];
const HW=[["modul","hucre"],["bara","kwh"],["civata","paket"],["kablo","paket"],["pabuc","paket"],["konn","paket"],["makaron","paket"],["ambalaj","paket"]];
const opt=(v,l,cur)=>`<option value="${esc(v)}"${String(v)===String(cur)?" selected":""}>${esc(l)}</option>`;

window.Paket=function(el,O){
  const D=O.veri, K="cataless-paket-"+O.anahtar;
  const ls={ get(d){ try{ const v=localStorage.getItem(K); return v==null?d:JSON.parse(v); }catch(_){ return d; } }, set(v){ try{ localStorage.setItem(K,JSON.stringify(v)); }catch(_){} } };
  const ilkH=D.hucreler.find(h=>h.kimya==="LFP")||D.hucreler[0];
  const c=Object.assign({kimya:"LFP",hucre:ilkH.kod,uyg:"MANLIFT",hedefV:48,P:1,seriElle:null,adet:1,kar:null,kdv:20,kur:null,musteri:""},ls.get({}));
  if(!D.hucreler.find(h=>h.kod===c.hucre)) c.hucre=ilkH.kod;

  function hesap(){
    const cell=D.hucreler.find(h=>h.kod===c.hucre), f=D.fiyat[c.uyg]||D.fiyat["TÜMÜ"]; if(!cell||!f) return null;
    const bol=+D.sistemBolen[cell.kimya]||cell.v;
    const S=+c.seriElle>0?Math.round(+c.seriElle):Math.max(1,Math.round((+c.hedefV||0)/bol)), P=Math.max(1,Math.round(+c.P||1));
    const n=S*P, V=S*cell.v, Ah=P*cell.ah, kwh=V*Ah/1000, q={hucre:n,kwh,paket:1};
    let t=n*(+f.hucre[cell.kod]||0)+kwh*(+f.kasaKwh||0)+(+f.bms||0); for(const [k,b] of HW) t+=(+f[k]||0)*q[b];
    return {cell,S,P,n,V,Vmax:S*cell.max,Vmin:S*cell.min,Ah,kwh,fiyat:t};
  }
  function render(ham){
    const r=hesap(), act=document.activeElement, fid=act&&act.id, ss=act&&act.selectionStart;
    if(!r){ el.innerHTML=`<div class="panel"><div class="empty">Hücre fiyatları yüklenemedi.</div></div>`; return; }
    const B=O.basamaklar(r.fiyat,c.uyg), kar=c.kar==null?0:+c.kar, sat=B.alis*(1+kar/100), kdv=+c.kdv||0, kdvli=sat*(1+kdv/100), adet=Math.max(1,Math.round(+c.adet||1)), kur=+c.kur||0;
    const ad="CATALESS "+nf1.format(r.V).replace(",0","")+"V "+nf0.format(r.Ah)+"Ah "+r.cell.kimya;
    const hs=D.hucreler.filter(h=>h.kimya===c.kimya).map(h=>opt(h.kod,h.ad+" · "+nf2.format(h.v)+" V "+nfq.format(h.ah)+" Ah",c.hucre)).join("");
    const bol=+D.sistemBolen[c.kimya]||3;
    const adimlar=[...B.adimlar,
      {l:"Müşteriye satış",v:sat,s:"KDV hariç · "+(O.karEtiketi||"kârınız")+" %"+nf1.format(kar)+" = "+usd(sat-B.alis)+(kur?"<br>"+tl(sat*kur):""),cls:"sat"},
      {l:"KDV dahil",v:kdvli,s:"%"+nf0.format(kdv)+" KDV"+(kur?"<br>"+tl(kdvli*kur):"")}];
    el.innerHTML=`<div class="kpis">
      <div class="kpi"><div class="l">Konfigürasyon</div><div class="v cfg">${r.S}S${r.P}P</div><div class="s">${nf0.format(r.n)} hücre · ${nf1.format(r.V)} V</div></div>
      <div class="kpi"><div class="l">Enerji</div><div class="v">${nf2.format(r.kwh)} kWh</div><div class="s">${nfq.format(r.Ah)} Ah</div></div>
      <div class="kpi"><div class="l">Müşteriye birim fiyat</div><div class="v">${usd(sat)}</div><div class="s">${usd(r.kwh?sat/r.kwh:0)} / kWh · KDV hariç</div></div>
      <div class="kpi"><div class="l">${nf0.format(adet)} adet toplam</div><div class="v">${usd(sat*adet)}</div><div class="s">${kur?tl(sat*adet*kur):"KDV hariç"}</div></div></div>
    <div class="panel"><div class="ph"><h2>Paket</h2></div><div class="pb formedit">
      <label>Hücre kimyası<span class="seg" role="group" aria-label="Hücre kimyası"><button type="button" data-kimya="LFP" aria-pressed="${c.kimya==="LFP"}">LFP</button><button type="button" data-kimya="NMC" aria-pressed="${c.kimya==="NMC"}">NMC</button></span></label>
      <label for="pk-hucre" style="grid-column:span 2">Hücre<select class="inp" id="pk-hucre" data-c="hucre">${hs}</select></label>
      <label for="pk-uyg">Kullanım alanı<select class="inp" id="pk-uyg" data-c="uyg">${UYG.map(([k,l])=>opt(k,l,c.uyg)).join("")}</select></label>
      <label for="pk-v">Hedef voltaj (V)<input class="inp" id="pk-v" data-c="hedefV" inputmode="decimal" value="${fin(c.hedefV)}"><span class="hint">${nf0.format(+c.hedefV||0)} V sınıfı → ${Math.max(1,Math.round((+c.hedefV||0)/bol))}S</span></label>
      <label for="pk-p">Paralel (P)<input class="inp" id="pk-p" data-c="P" inputmode="numeric" value="${fin(c.P)}"></label>
      <label for="pk-s">Seri elle (S)<input class="inp" id="pk-s" data-c="seriElle" inputmode="numeric" placeholder="otomatik: ${r.S}" value="${fin(c.seriElle)}"></label>
      <label for="pk-adet">Adet<input class="inp" id="pk-adet" data-c="adet" inputmode="numeric" value="${fin(c.adet)}"></label>
      <label for="pk-kar">${esc(O.karBaslik||"Kârınız")} (%)<input class="inp" id="pk-kar" data-c="kar" inputmode="decimal" placeholder="ör. 15" value="${fin(c.kar)}"></label>
      <label for="pk-kdv">KDV (%)<input class="inp" id="pk-kdv" data-c="kdv" inputmode="decimal" value="${fin(c.kdv)}"></label>
      <label for="pk-kur">USD / TL kur<input class="inp" id="pk-kur" data-c="kur" inputmode="decimal" placeholder="ör. 42,50" value="${fin(c.kur)}"></label>
      <label for="pk-m" style="grid-column:span 2">Müşteri / proje<input class="inp" id="pk-m" data-c="musteri" placeholder="isteğe bağlı" value="${esc(c.musteri)}"></label>
    </div></div>
    <div class="dk" style="margin-top:14px"><div class="dh"><div class="grow"><h3>${esc(ad)}</h3><div class="note">${esc(UYG.find(x=>x[0]===c.uyg)[1])} · ${esc(r.cell.ad)} × ${nf0.format(r.n)}</div></div><button class="btn sm primary" data-pk="paylas">Özeti paylaş</button></div>
      <dl class="oz"><div><dt>Konfigürasyon</dt><dd>${r.S}S${r.P}P</dd></div><div><dt>Nominal gerilim</dt><dd>${nf1.format(r.V)} V</dd></div><div><dt>Şarj / kesme gerilimi</dt><dd>${nf1.format(r.Vmax)} / ${nf1.format(r.Vmin)} V</dd></div>
        <div><dt>Kapasite</dt><dd>${nfq.format(r.Ah)} Ah</dd></div><div><dt>Enerji</dt><dd>${nf2.format(r.kwh)} kWh</dd></div><div><dt>Hücre</dt><dd>${esc(r.cell.ad)} · ${esc(r.cell.tip)}</dd></div></dl>
      <div class="merdiven" style="grid-template-columns:repeat(${adimlar.length},minmax(0,1fr))">${adimlar.map(a=>`<div class="adim ${a.cls||""}"><div class="l">${esc(a.l)}</div><div class="v">${usd(a.v)}</div><div class="s">${a.s||""}</div></div>`).join("")}</div>
      <div class="girdi"><label>Birim satış (KDV hariç)<span class="tut">${usd(sat)}</span></label><label>${nf0.format(adet)} adet (KDV hariç)<span class="tut">${usd(sat*adet)}</span></label><label>${nf0.format(adet)} adet (KDV dahil)<span class="tut">${usd(kdvli*adet)}</span></label></div></div>
    <p class="note" style="margin-top:12px">Konfigüratör fiyatı, seçilen hücre ve kullanım alanındaki ortalama kasa, BMS ve montaj malzemesi maliyetlerinden hesaplanan tahmini fiyattır; kesin fiyat için Cataless'ten teyit alın. Tutarlar USD, Adana fabrika teslim, kargo hariç.</p>`;
    const sel=el.querySelector('[data-c="hucre"]'); if(sel) sel.value=c.hucre;
    if(fid){ const e=document.getElementById(fid); if(e){ if(ham!=null) e.value=ham; e.focus({preventScroll:true}); try{ e.setSelectionRange(ss,ss); }catch(_){} } }
    el._son={r,B,sat,kdvli,adet,kur,kdv,ad};
  }
  function alan(t){ const k=t.dataset.c; if(!k) return false; let v=t.value;
    if(!["hucre","uyg","musteri"].includes(k)){ v=num(v); if((k==="seriElle"||k==="kur")&&!(v>0)) v=null; }
    c[k]=v; if(k==="hucre"){ const h=D.hucreler.find(x=>x.kod===v); if(h) c.kimya=h.kimya; } ls.set(c); return true; }
  el.addEventListener("input",e=>{ if(e.target.tagName!=="SELECT"&&alan(e.target)) render(e.target.value); });
  el.addEventListener("change",e=>{ if(e.target.tagName==="SELECT"&&alan(e.target)) render(); });
  el.addEventListener("click",async e=>{
    const kb=e.target.closest("[data-kimya]"); if(kb){ const k=kb.dataset.kimya; if(c.kimya!==k){ c.kimya=k; const h=D.hucreler.find(x=>x.kimya===k); c.hucre=h?h.kod:c.hucre; c.hedefV=k==="NMC"?36:48; if(k==="NMC"&&h&&h.tip==="Silindirik") c.uyg="E-BIKE"; if(k==="LFP"&&c.uyg==="E-BIKE") c.uyg="MANLIFT"; ls.set(c); render(); } return; }
    if(e.target.closest('[data-pk="paylas"]')){ const s=el._son; if(!s) return; if(O.karZorunlu&&c.kar==null){ O.toast&&O.toast("Önce kâr oranını girin; yoksa müşteriye kârsız fiyat gider."); return; }
      const t=[s.ad+(c.musteri?" — "+c.musteri:""),"Konfigürasyon: "+s.r.S+"S"+s.r.P+"P · "+s.r.cell.ad+" × "+nf0.format(s.r.n),"Nominal "+nf1.format(s.r.V)+" V · "+nfq.format(s.r.Ah)+" Ah · "+nf2.format(s.r.kwh)+" kWh",
        "Birim fiyat: "+usd(s.sat)+" + %"+nf0.format(s.kdv)+" KDV"+(s.adet>1?" · "+nf0.format(s.adet)+" adet: "+usd(s.sat*s.adet):""),"Adana teslim, kargo hariç",s.kur?"TL karşılığı (KDV hariç): "+tl(s.sat*s.adet*s.kur):""].filter(Boolean).join("\n");
      let ok=false; try{ if(navigator.share){ await navigator.share({title:"CATALESS teklif",text:t}); ok=true; } }catch(err){ if(err&&err.name==="AbortError") ok=true; }
      if(!ok){ try{ await navigator.clipboard.writeText(t); O.toast&&O.toast("Özet panoya kopyalandı."); }catch(_){ O.toast&&O.toast("Paylaşılamadı."); } } } });
  render();
};
window.Paket.SEKTOR_AILE={"FORKLIFT":"FORKLIFT","TRANSPALET":"TRANSPALET","MANLIFT":"MANLIFT / TEMİZLİK","ESS":"ESS","E-BIKE":"E-BIKE","TÜMÜ":"MANLIFT / TEMİZLİK"};
})();
