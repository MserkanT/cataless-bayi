/* Genel Kullanım Bataryası (eski adı "Manlift / Temizlik"): ürün adları ve uygulama alanları tek yerden.
   Verideki sektör anahtarı "MANLIFT / TEMİZLİK" DEĞİŞMEZ (bayi oranları ona bağlı); yalnız görünen ad değişir.
   Uygulama metinlerini değiştirmek için UYG'yi düzenleyin. */
const Genel=(()=>{ "use strict";
  const G="MANLIFT / TEMİZLİK";
  const UYG={24:{tr:["Karavan","Marin","Temizlik makinesi","Manlift"],en:["Motorhome","Marine","Cleaning machine","Manlift"],es:["Autocaravana","Náutica","Máquina de limpieza","Plataforma elevadora"]},
    48:{tr:["Golf cart","Shuttle araç","Marin","Manlift"],en:["Golf cart","Shuttle vehicle","Marine","Manlift"],es:["Carrito de golf","Vehículo shuttle","Náutica","Plataforma elevadora"]}};
  const BAS={tr:"Uygulama Alanları",en:"Applications",es:"Aplicaciones"};
  const ON=/^(Eklemli Manlift|Genel Kullanım)\s*/i;
  const mi=u=>!!u&&u.grup===G&&!u.hazir;
  const uyg=(u,d)=>{ const x=mi(u)&&UYG[parseInt(u.V,10)]; return x?(x[d]||x.tr).join(" · "):""; };
  document.head.appendChild(Object.assign(document.createElement("style"),{textContent:".uyg{display:block;font-size:12.5px;line-height:1.35;font-weight:600;color:var(--ink-2)}"}));
  const yaz=t=>String(t).replaceAll(G,"GENEL KULLANIM BATARYASI").replace(/(Eklemli Manlift|(?<=Kasa )Manlift)(?= )/g,"Genel Kullanım");
  return { G, mi, uyg, yaz,
    temel:ad=>String(ad).replace(ON,""),
    // yüklenen ürün listesinde görünen adı değiştirir (aynı liste ikinci kez gelirse bir şey yapmaz)
    duzelt(L){ for(const u of L||[]) if(mi(u)) u.ad="Genel Kullanım "+u.ad.replace(ON,""); return L; },
    html:(u,d)=>{ const t=uyg(u,d||"tr"); return t?`<span class="uyg">${t}</span>`:""; },
    // teknik özellik metnine "Uygulama Alanları" bölümü ekler
    metin:(u,t,d)=>{ const x=uyg(u,d); return x&&t?String(t).replace(/\s+$/,"")+"\n\n"+(BAS[d]||BAS.tr)+"\n• "+x:t; },
    // Üretim Planlama: kayıtlar eski anahtarla kalır, ekrandaki yazı değişir
    izle(){ const dugum=n=>{ if(n.nodeType===3){ const p=n.parentNode; if(!p||/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.nodeName)||(p.nodeName==="OPTION"&&!p.hasAttribute("value"))) return; const y=yaz(n.data); if(y!==n.data) n.data=y; return; }
        if(n.nodeType!==1) return; if(n.nodeName==="OPTGROUP"){ const y=yaz(n.label); if(y!==n.label) n.label=y; } n.childNodes.forEach(dugum); };
      new MutationObserver(M=>{ for(const m of M) m.type==="characterData"?dugum(m.target):m.addedNodes.forEach(dugum); }).observe(document,{childList:true,characterData:true,subtree:true}); } };
})();
