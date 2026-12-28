/* Ürün opsiyonu (24V 210Ah transpalet: 24V 50A standart / 24V 100A OBC). Veri: ürünün `ops` alanı; `fark` = o sayfadaki maliyet/alış farkı.
   Kaynak tutarlar özel depoda (bayi-veri/opsiyonlar.json). Ops.kur(anahtar, render) · sec(u) → seçili ek opsiyon ya da null (standart) */
const Ops=(()=>{ "use strict";
  let K="ops", S={}, ciz=()=>{};
  const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const ekler=u=>(u.ops||[]).filter(o=>!o.dahil);
  const bul=(u,id)=>ekler(u).find(o=>o.id===id)||null;
  // TDS listesi ve toplu fiyatlandırma her zaman standart ürünü gösterir
  const sec=u=>/^#(tds|fiyatlandir)$/.test(location.hash)?null:bul(u,S[u.id]);
  const ad=(o,d)=>o.ad[d]||o.ad.tr;
  return { ekler, bul, sec, ad, fark:u=>{ const o=sec(u); return o?o.fark:0; },
    kur(anahtar,render){ K=anahtar; ciz=render; try{ S=JSON.parse(localStorage.getItem(K))||{}; }catch(_){ S={}; } },
    // müşteri metninde standart şarj cihazı satırı seçilenle değişir
    metin(u,t,d){ if(typeof Genel!=="undefined") t=Genel.metin(u,t,d); const o=u&&sec(u); return o&&t?String(t).split("\n").map(l=>/24V 50A/.test(l)?l.replace(/:.*$/,": "+ad(o,d)):l).join("\n"):t; },
    html(u,etiket,yaz){ if(!ekler(u).length) return ""; const s=sec(u);
      return `<div style="display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:12px 14px;border-top:1px solid var(--line)"><b style="font-size:13px">${esc(etiket)}</b><span style="display:flex;flex-wrap:wrap;gap:8px" role="group" aria-label="${esc(etiket)}">${u.ops.map(o=>{ const on=o.dahil?!s:s===o;
        return `<button type="button" class="btn${on?" primary":""}" data-ops="${esc(u.id)}" data-o="${o.dahil?"":esc(o.id)}" aria-pressed="${on}">${esc(o.kisa)} · ${esc(yaz(o))}</button>`; }).join("")}</span></div>`; },
    _tik(e){ const b=e.target.closest&&e.target.closest("[data-ops]"); if(!b) return; if(b.dataset.o) S[b.dataset.ops]=b.dataset.o; else delete S[b.dataset.ops]; try{ localStorage.setItem(K,JSON.stringify(S)); }catch(_){} ciz(); } };
})();
document.addEventListener("click",Ops._tik);
