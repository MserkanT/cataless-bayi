/* CATALESS — ürün TDS'si (yazdır / PDF) ve teknik broşürler (datasheet). Bayi, satıcı ve anlaşma sayfalarında ortak.
   Kaynak: data/spek.json (teknik özellikler; fiyat içermez) ve assets/brosur/*.pdf.
   Kullanım: Tds.yukle().then(render); Tds.kur({fiyat:u=>({f,adet})|null, toast}); Tds.kutu(u) · Tds.kisa(u) · Tds.sayfa(urunler, SEKTOR)
   Fiyat TDS'ye yalnızca kullanıcı "Fiyatı ekle" kutusunu işaretlerse yazılır. */
(()=>{
"use strict";
const DILLER=["tr","en","es"], LOC={tr:"tr-TR",en:"en-US",es:"es-ES"};
const esc=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const TUR={tr:{FORKLIFT:"Forklift Aküsü",TRANSPALET:"Transpalet Aküsü",EM:"Eklemli Manlift Aküsü",ML:"Manlift Aküsü",ESS:"Enerji Depolama Ünitesi","E-BIKE":"E-Bike Aküsü",X:"Lityum Akü"},
  en:{FORKLIFT:"Forklift Battery",TRANSPALET:"Pallet Truck Battery",EM:"Articulated Manlift Battery",ML:"Manlift Battery",ESS:"Energy Storage Unit","E-BIKE":"E-Bike Battery",X:"Lithium Battery"},
  es:{FORKLIFT:"Batería para carretilla",TRANSPALET:"Batería para transpaleta",EM:"Batería para plataforma articulada",ML:"Batería para plataforma",ESS:"Unidad de almacenamiento de energía","E-BIKE":"Batería para e-bike",X:"Batería de litio"}};
const L={tr:{ust:"TEKNİK VERİ SAYFASI",urun:"Ürün",cfg:"Konfigürasyon",bf:"Birim fiyat",adet:"Adet",top:"Toplam",kosul:"USD, KDV hariç · Adana fabrika teslim (EXW)",br:"Teknik broşür"},
  en:{ust:"TECHNICAL DATA SHEET",urun:"Product",cfg:"Configuration",bf:"Unit price",adet:"Quantity",top:"Total",kosul:"USD, excl. VAT · ex-works Adana (EXW)",br:"Technical brochure"},
  es:{ust:"FICHA TÉCNICA",urun:"Producto",cfg:"Configuración",bf:"Precio unitario",adet:"Cantidad",top:"Total",kosul:"USD, sin IVA · en fábrica Adana (EXW)",br:"Folleto técnico"}};
const BROSUR={forklift48:"48V Forklift",forklift80:"80V Ağır Hizmet Forklift",transpalet24:"24V İstif ve Transpalet",manlift:"Manlift ve Platform",temizlik:"Temizlik Makinaları",ess:"Enerji Depolama (ESS)"};
const URUN_BROSUR={p01:["forklift48"],p02:["forklift48"],p03:["forklift80"],p04:["forklift80"],p21:["forklift80"],p05:["transpalet24"],p06:["transpalet24"],
  p07:["manlift","temizlik"],p08:["manlift","temizlik"],p09:["manlift","temizlik"],p10:["manlift"],p11:["manlift"],p12:["manlift"],p13:["manlift"],p20:["manlift","temizlik"],
  p14:["ess"],p15:["ess"],p16:["ess"],p17:["ess"]};
const CSS=`.tds-kutu{border:1px solid var(--line);border-radius:6px;margin:0 16px 14px;overflow:hidden;background:var(--surface)}
.tds-bas{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:9px 12px;background:var(--surface-2);border-bottom:1px solid var(--line)}.tds-bas b{flex:1;min-width:180px;color:var(--accent)}
.tds-bas .seg button{padding:3px 10px;font-size:11.5px}.tds-sat{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:9px 12px}.tds-sat+.tds-sat,.tds-kutu details{border-top:1px solid var(--line-2)}
.tds-sat>b{flex:1;min-width:120px;font-weight:600}.tds-sat label{display:flex;gap:6px;align-items:center;font-size:13px}.tds-sat a.btn,.tds-mini a{text-decoration:none}
.tds-kutu summary{cursor:pointer;padding:8px 12px;font-size:13px;color:var(--ink-2)}.tds-kutu pre{margin:0;padding:10px 12px;white-space:pre-wrap;font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--surface-2);max-height:360px;overflow:auto}
.tds-mini{display:flex;flex-wrap:wrap;gap:3px 12px;margin-top:5px;font-size:12px;color:var(--ink-3)}.tds-mini span{display:inline-flex;gap:7px;align-items:center}
.tds-mini a,.tds-mini button{font:inherit;font-weight:700;color:var(--accent);background:none;border:0;padding:3px 1px;cursor:pointer;text-decoration:underline;text-underline-offset:2px}
.ath .tds-mini a{display:inline;width:auto;height:auto;min-width:0;flex:none;border:0}.tds-grup{display:inline-flex;gap:8px;flex:none}.dk .tds-kutu{margin-top:12px}.tds-liste td{vertical-align:middle}.tds-liste .btns{flex-wrap:wrap}.tds-liste a.btn{text-decoration:none}.tds-yok{color:var(--ink-3);font-size:12.5px}`;
document.head.appendChild(Object.assign(document.createElement("style"),{textContent:CSS}));

let SPEK={}, ayar={}, dil="tr", fiyatli=false; const U=new Map();
try{ const s=localStorage.getItem("cataless-tds-dil"); if(DILLER.includes(s)) dil=s; }catch(_){}
const toast=m=>ayar.toast?ayar.toast(m):alert(m);
const link=(a,d)=>`assets/brosur/${a}_${d}.pdf`, abs=p=>new URL(p,location.href).href;
const spek=u=>SPEK[u.id]||null, kod=u=>(spek(u)||{}).code||"";
const metin=(sp,d)=>(d==="tr"?sp.spec_tr:d==="en"?sp.spec_en:sp.spec_es)||sp.spec_en||sp.spec_tr||"";
function ad(u,d){ if(u.hazir) return (d==="en"?u.ad_en:d==="es"?u.ad_es:u.ad)||u.ad;
  const ek=/^Eklemli Manlift/i.test(u.ad), t=u.ad.replace(/^Eklemli Manlift\s*/i,"").replace(/\s*\(T\d+\)\s*$/,"").trim(), k=u.grup==="MANLIFT / TEMİZLİK"?(ek?"EM":"ML"):(TUR[d][u.grup]?u.grup:"X");
  return "Cataless "+t+" "+TUR[d][k]; }
const metinU=(u,sp,d)=>typeof Ops==="undefined"?metin(sp,d):Ops.metin(u,metin(sp,d),d); // seçili opsiyon
function fiyat(u){ if(!fiyatli||!ayar.fiyat) return null; const r=ayar.fiyat(u); return r&&r.f>0?{f:r.f,a:Math.max(1,Math.round(r.adet)||1)}:null; }
const n2=d=>new Intl.NumberFormat(LOC[d],{minimumFractionDigits:2,maximumFractionDigits:2});
function tdsMetni(u,d){ const sp=spek(u), l=L[d], h=fiyat(u), b=(URUN_BROSUR[u.id]||[])[0];
  return `CATALESS — ${l.ust} (TDS)\n${l.urun}: ${ad(u,d)}\n`+(kod(u)?`Model: ${kod(u)}\n`:"")+(sp.config?`${l.cfg}: ${sp.config}\n`:"")+"\n"+metinU(u,sp,d).split(/\n\s*\n/).slice(1).join("\n\n")
    +(h?`\n\n${l.bf}: ${n2(d).format(h.f)} USD`+(h.a>1?`\n${l.adet}: ${h.a}\n${l.top}: ${n2(d).format(h.f*h.a)} USD`:"")+`\n${l.kosul}`:"")+(b?`\n\n${l.br}: ${abs(link(b,d))}`:""); }
function bloklar(txt){ return txt.split(/\n\s*\n/).slice(1).map(b=>{ const S=b.split("\n"), h=S.shift(), it=[];
  for(const s of S){ if(/^\s*•/.test(s)) it.push(s.replace(/^\s*•\s*/,"")); else if(it.length) it[it.length-1]+=" "+s.trim(); }
  return `<section><h3>${esc(h)}</h3><table>${it.map(i=>{ const k=i.indexOf(":"); return k>0&&k<48?`<tr${/^(Ağırlık|Weight|Peso)$/.test(i.slice(0,k).trim())?' class="v"':""}><td>${esc(i.slice(0,k))}</td><td>${esc(i.slice(k+1).trim())}</td></tr>`:`<tr><td colspan="2">${esc(i)}</td></tr>`; }).join("")}</table></section>`; }); }
function belge(u,d){ const sp=spek(u), l=L[d], h=fiyat(u), B=bloklar(metinU(u,sp,d)), nf=n2(d), yan=sp.gorsel?B.slice(0,1):B.slice(0,0), alt=B.slice(yan.length);
  const t=new Date(), p=x=>String(x).padStart(2,"0"), gun=d==="en"?`${p(t.getMonth()+1)}/${p(t.getDate())}/${t.getFullYear()}`:`${p(t.getDate())}.${p(t.getMonth()+1)}.${t.getFullYear()}`;
  return `<!doctype html><html lang="${d}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CATALESS_${esc(kod(u)||u.id)}_TDS_${d.toUpperCase()}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira:wdth,wght@100..125,400..800&display=swap">
<style>@page{size:A4;margin:14mm}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{font-family:Saira,Arial,sans-serif;color:#1b2340;margin:0 auto;max-width:190mm;background:#fff}header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid #e5783a;padding-bottom:8px}
header img{height:40px}header div{text-align:right}header b{display:block;font-size:12px;letter-spacing:.2em;color:#e5783a}header span{font-size:11px;color:#6a7190}
h1{font-size:22px;margin:16px 0 2px;color:#1f2d64}.kod{color:#6a7190;font-size:13px;margin-bottom:12px}.ust{display:grid;grid-template-columns:1.1fr 1fr;gap:18px;align-items:start}
.ust img{width:100%;max-height:260px;object-fit:contain;border:1px solid #e3e6ef;border-radius:6px;padding:6px;box-sizing:border-box}section{break-inside:avoid}h3{font-size:12.5px;color:#e5783a;margin:12px 0 4px;letter-spacing:.04em;text-transform:uppercase}
table{width:100%;border-collapse:collapse;font-size:12.5px}td{padding:4px 6px;border-bottom:1px solid #eceef4}td+td{text-align:right;font-weight:600}tr.v td{background:#e5783a;color:#fff;font-weight:700}
.fiyat{break-inside:avoid;margin-top:16px;border:2px solid #1f2d64;border-radius:6px;padding:10px 14px;display:flex;justify-content:space-between;align-items:center}.fiyat b{font-size:22px}.fiyat small{display:block;color:#6a7190;font-size:11px}
footer{margin-top:18px;font-size:10.5px;color:#6a7190;border-top:1px solid #e3e6ef;padding-top:6px;display:flex;justify-content:space-between;gap:12px}@media screen{body{padding:16px}}</style></head><body>
<header><img src="${abs("assets/logo.png")}" alt="CATALESS"><div><b>${l.ust}</b><span>${gun}</span></div></header>
<h1>${esc(ad(u,d))}</h1><div class="kod">${[kod(u),sp.config].filter(Boolean).map(esc).join(" · ")}</div>
${sp.gorsel?`<div class="ust"><div><img src="${abs(sp.gorsel)}" alt=""></div><div>${yan.join("")}</div></div>`:""}${alt.join("")}
${h?`<div class="fiyat"><div>${l.bf}<small>${l.kosul}</small></div><div style="text-align:right"><b>${nf.format(h.f)} USD</b>${h.a>1?`<small>${l.adet}: ${h.a} · ${l.top}: ${nf.format(h.f*h.a)} USD</small>`:""}</div></div>`:""}
<footer><span>CATALESS Batarya Enerji San. Tic. Ltd. Şti. · Acıdere OSB, Baklalı Cad. No: 17, Sarıçam – Adana / Türkiye</span><span>info@cataless.com · cataless.com</span></footer>
<script>window.onload=()=>setTimeout(()=>window.print(),400)<\/script></body></html>`; }
function ac(u,d){ const w=window.open("","_blank"); if(!w){ toast("Tarayıcı yeni pencereyi engelledi; açılır pencereye izin verin."); return; } w.document.write(belge(u,d)); w.document.close(); }

const tut=u=>{ U.set(u.id,u); return u; };
const brosurDugme=(a,d)=>`<a class="btn sm" href="${link(a,d)}" target="_blank" rel="noopener" title="${esc(BROSUR[a])} · ${d.toUpperCase()}">${d.toUpperCase()}</a>`;
function ic(u){ const sp=spek(u), br=URUN_BROSUR[u.id]||[];
  return `<div class="tds-bas"><b>TDS ve datasheet</b><span class="seg" role="group" aria-label="TDS dili">${DILLER.map(d=>`<button type="button" data-tdsdil="${d}" aria-pressed="${d===dil}">${d.toUpperCase()}</button>`).join("")}</span></div>
  <div class="tds-sat"><b>Teknik veri sayfası (TDS)</b>${ayar.fiyat?`<label><input type="checkbox" data-tdsfiyat${fiyatli?" checked":""}> Satış fiyatını ekle</label>`:""}<button type="button" class="btn sm" data-tdskopya="${esc(u.id)}">Metni kopyala</button><button type="button" class="btn sm primary" data-tdsac="${esc(u.id)}">Yazdır / PDF</button></div>
  ${br.map(a=>`<div class="tds-sat"><b>Datasheet: ${esc(BROSUR[a])}</b><span class="tds-grup">${DILLER.map(d=>brosurDugme(a,d)).join("")}</span></div>`).join("")}
  <details><summary>TDS metnini göster</summary><pre>${esc(tdsMetni(u,dil))}</pre></details>`; }
function kutu(u){ tut(u); return spek(u)?`<div class="tds-kutu" data-tdskutu="${esc(u.id)}">${ic(u)}</div>`:""; }
function kisa(u){ tut(u); if(!spek(u)) return ""; const br=URUN_BROSUR[u.id]||[];
  return `<div class="tds-mini"><span>TDS: ${DILLER.map(d=>`<button type="button" data-tdsac="${esc(u.id)}" data-d="${d}">${d.toUpperCase()}</button>`).join("")}</span>${br.map(a=>`<span>Datasheet${br.length>1?" ("+esc(BROSUR[a])+")":""}: ${DILLER.map(d=>`<a href="${link(a,d)}" target="_blank" rel="noopener">${d.toUpperCase()}</a>`).join("")}</span>`).join("")}</div>`; }
function sayfa(urunler,sektor){ const G=[...new Set(urunler.map(u=>u.grup))];
  return `<h1 class="view">TDS ve datasheet</h1><p class="lead">Ürünlerin teknik veri sayfaları (TDS) ve teknik broşürleri; Türkçe, İngilizce ve İspanyolca. TDS açılınca yazdırabilir ya da PDF olarak kaydedebilirsiniz. Bu belgelerde fiyat yer almaz.</p>`
  +G.map(g=>{ const S=urunler.filter(u=>u.grup===g&&spek(u)); if(!S.length) return "";
    return `<section class="sektor"><div class="sh"><h2>${esc(sektor[g]||g)}</h2><span class="note">${S.length} ürün</span></div><div class="panel"><div class="tablebox"><table class="t tds-liste"><thead><tr><th>Ürün</th><th>TDS</th><th>Datasheet (broşür)</th></tr></thead><tbody>
    ${S.map(u=>{ tut(u); const br=URUN_BROSUR[u.id]||[]; return `<tr><td><b>${esc(u.ad)}</b><div class="note">${esc(kod(u))}</div></td><td><div class="btns">${DILLER.map(d=>`<button type="button" class="btn sm" data-tdsac="${esc(u.id)}" data-d="${d}" data-fiyatsiz>${d.toUpperCase()}</button>`).join("")}</div></td>
      <td>${br.length?br.map(a=>`<div class="btns" style="margin:2px 0;align-items:center">${DILLER.map(d=>brosurDugme(a,d)).join("")}<span class="note">${esc(BROSUR[a])}</span></div>`).join(""):'<span class="tds-yok">Broşürü yok</span>'}</td></tr>`; }).join("")}</tbody></table></div></div></section>`; }).join(""); }
function yenile(){ for(const k of document.querySelectorAll("[data-tdskutu]")){ const u=U.get(k.dataset.tdskutu), acik=k.querySelector("details")?.open; if(!u) continue; k.innerHTML=ic(u); if(acik) k.querySelector("details").open=true; } }
document.addEventListener("click",async e=>{ const t=e.target.closest&&e.target.closest("[data-tdsdil],[data-tdsac],[data-tdskopya]"); if(!t) return;
  if(t.dataset.tdsdil){ dil=t.dataset.tdsdil; try{ localStorage.setItem("cataless-tds-dil",dil); }catch(_){} yenile(); return; }
  const u=U.get(t.dataset.tdsac||t.dataset.tdskopya); if(!u) return;
  if(t.dataset.tdsac){ const eski=fiyatli; if("fiyatsiz" in t.dataset) fiyatli=false; ac(u,t.dataset.d||dil); fiyatli=eski; return; }
  try{ await navigator.clipboard.writeText(tdsMetni(u,dil)); toast("TDS metni kopyalandı."); }catch(_){ toast("Kopyalanamadı; metni açıp elle kopyalayın."); } });
document.addEventListener("change",e=>{ if(e.target.matches&&e.target.matches("[data-tdsfiyat]")){ fiyatli=e.target.checked; yenile(); } });
window.Tds={kur:a=>{ ayar=a||{}; }, kutu, kisa, sayfa, belge:(id,d)=>belge(U.get(id),d),
  yukle:async()=>{ try{ const r=await fetch("data/spek.json?t="+Date.now(),{cache:"no-store"}); if(r.ok) SPEK=await r.json(); }catch(_){} }};
})();
