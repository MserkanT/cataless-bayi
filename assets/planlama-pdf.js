/* Üretim Planlama belgeleri: Satın Alma Talep Formu ve Yönetim Raporu'nu A4'e göre çizip gerçek PDF üretir.
   Belge önce ferah satır yüksekliğiyle denenir; daha sıkı düzen sayfa sayısını azaltıyorsa o seçilir.
   Fiyat / müşteri verisi içermez: her şey uygulamanın verdiği kayıttan (snapshot) gelir.
   PlanlamaPdf.indir("talep"|"rapor", kayit, logo, oranAdlari) · PlanlamaPdf.yazdir(...) */
(function(){
  const YOL="assets/pdf/", N=[46,59,120], O=[210,119,45], K=[26,26,26], G=[140,140,140], H=[233,236,245], A=[250,250,252], KIR=[178,58,48], YES=[47,122,62];
  const KEN=9, W=210-2*KEN, ALT=297-11;
  const f2=new Intl.NumberFormat("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2}), fq=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:3}), f0=new Intl.NumberFormat("tr-TR",{maximumFractionDigits:0});
  const n2=v=>f2.format(v||0), yuz=v=>v==null||!isFinite(v)?"–":n2(v*100)+" %", tar=s=>String(s||"").slice(0,10).split("-").reverse().join("."), BOS="___ /___ /___";
  const gy=t=>typeof Genel==="undefined"?t:Genel.yaz(t); // görünen ürün/sektör adı (assets/genel.js)
  let hazir=null;
  const js=src=>new Promise((ok,no)=>{ const s=document.createElement("script"); s.src=YOL+src; s.onload=ok; s.onerror=()=>{ s.remove(); no(new Error(src)); }; document.head.appendChild(s); });
  async function b64(ad){ const r=await fetch(YOL+ad); if(!r.ok) throw new Error(ad); const u=new Uint8Array(await r.arrayBuffer()); let t=""; for(let i=0;i<u.length;i+=8192) t+=String.fromCharCode.apply(null,u.subarray(i,i+8192)); return btoa(t); }
  function yukle(){ return hazir=hazir||(async()=>{ await js("jspdf.umd.min.js"); await js("jspdf.plugin.autotable.min.js");
      return Promise.all(["saira-400.ttf","saira-700.ttf","saira-genis-800.ttf"].map(b64)); })().catch(e=>{ hazir=null; throw e; }); }

  // m: sıklık {f: yazı (pt), p: hücre iç boşluğu (mm)}
  function belge(F,logo,m){
    const d=new window.jspdf.jsPDF({unit:"mm",format:"a4",compress:true}); let y=KEN;
    [["a.ttf","normal","Saira"],["b.ttf","bold","Saira"],["c.ttf","normal","SairaG"]].forEach(([a,st,ad],i)=>{ d.addFileToVFS(a,F[i]); d.addFont(a,ad,st); });
    d.setLineWidth(.15);
    const yaz=(t,x,yy,o={})=>{ d.setFont(o.g?"SairaG":"Saira",o.b?"bold":"normal"); d.setFontSize(o.f||m.f); d.setTextColor(...(o.c||K)); d.text(String(t),x,yy,{align:o.h||"left",baseline:"middle"}); };
    const yer=h=>{ if(y+h>ALT){ d.addPage(); y=KEN; } };
    const tablo=o=>{ d.autoTable({theme:"grid",startY:y,margin:{left:KEN,right:KEN,top:KEN,bottom:297-ALT},tableWidth:W,rowPageBreak:"avoid",...o,
        styles:{font:"Saira",fontSize:m.f,textColor:K,lineColor:G,lineWidth:.15,valign:"middle",cellPadding:{top:m.p,bottom:m.p,left:1.3,right:1.3},...(o.styles||{})},
        headStyles:{fillColor:H,textColor:N,fontStyle:"bold",halign:"center",lineWidth:.15,lineColor:G}}); y=d.lastAutoTable.finalY; };
    return { d, yaz, tablo, yer, get y(){return y;}, set y(v){y=v;},
      bas(baslik,meta){ const h=17,sol=40,sag=54; d.setDrawColor(...K); d.setLineWidth(.35); d.rect(KEN,y,W,h);
        d.setDrawColor(...G); d.setLineWidth(.15); d.line(KEN+sol,y,KEN+sol,y+h); d.line(KEN+W-sag,y,KEN+W-sag,y+h);
        const p=d.getImageProperties(logo), lw=sol-6, lh=lw*p.height/p.width; d.addImage(logo,"PNG",KEN+3,y+(h-lh)/2,lw,lh,"logo","FAST");
        yaz(baslik,KEN+sol+(W-sol-sag)/2,y+h/2,{g:1,f:baslik.length>24?12:14,c:N,h:"center"});
        meta.forEach(([a,b],i)=>{ const x=KEN+W-sag, r=h/meta.length, yy=y+i*r; if(i) d.line(x,yy,x+sag,yy); yaz(a,x+1.5,yy+r/2,{f:7,c:[68,68,68]}); yaz(b||"",x+sag-(sag-19)/2,yy+r/2,{f:7.5,b:1,h:"center"}); });
        d.line(KEN+W-sag+19,y,KEN+W-sag+19,y+h); y+=h; d.setFillColor(...O); d.rect(KEN,y,W,.8,"F"); y+=3.6; },
      h3(t,altPay=14){ yer(altPay); y+=3; d.setFillColor(...O); d.rect(KEN,y,1,3.6,"F"); yaz(t,KEN+2.6,y+1.9,{g:1,f:8.5,c:N}); y+=5.2; },
      imza(k){ yer(26); tablo({pageBreak:"avoid",styles:{halign:"center",fontStyle:"bold",fontSize:7.5},columnStyles:{0:{cellWidth:26}},
        body:[[{content:""},...k.map(c=>({content:c.baslik,styles:{fillColor:H,textColor:N}}))],["Tarih :",...k.map(()=>BOS)],["Ad Soyad :",...k.map(c=>c.ad||"")],
          ["Görev / İmza :",...k.map(c=>c.gorev||"")].map(t=>({content:t,styles:{minCellHeight:12,valign:"bottom"}}))]}); },
      son(sag){ const s=d.getNumberOfPages(); for(let i=1;i<=s;i++){ d.setPage(i); yaz("CATALESS · Energy Storage Systems",KEN,297-6.5,{f:6.5,c:[119,119,119]});
          yaz(sag+(s>1?` · Sayfa ${i} / ${s}`:""),KEN+W,297-6.5,{f:6.5,c:[119,119,119],h:"right"}); } return d; } };
  }

  function talep(s,B){
    const f=s.form||{}, al=s.kalemler.filter(k=>k.alinacak>0), kur=+f.usdTl||0, eur=+f.eurTl||0, top=al.reduce((a,k)=>a+(k.tutar||0),0);
    const tl=v=>kur&&v?n2(v*kur)+" ₺":"", eu=v=>kur&&eur&&v?n2(v*kur/eur)+" €":"", us=v=>v?n2(v)+" $":"";
    const kt=kur?(top*kur>=1e7?24:21):14, ke=kur&&eur?21:14; // kur girilmemişse boş ₺/€ sütunları dar kalır
    const say=a=>s.urunler.filter(u=>u.amac===a).reduce((t,u)=>t+u.adet,0), sag={halign:"right"}, orta={halign:"center"};
    B.bas("SATIN ALMA TALEP FORMU",[["Doküman Nr:",f.dokumanNo],["Rev. Nr",f.revNo],["Rev. Tarihi",f.revTarihi]]);
    const e={fontStyle:"bold",fillColor:A}, L=t=>({content:t,styles:e}), ara={content:"",styles:{lineWidth:0}};
    B.tablo({styles:{fontSize:7.5,cellPadding:{top:.75,bottom:.75,left:1.3,right:1.3}},columnStyles:{0:{cellWidth:38},1:{cellWidth:56},2:{cellWidth:6},3:{cellWidth:34}},body:[
      [L("Talep Tarihi:"),tar(s.tarih),ara,L("Aciliyet Durumu:"),f.aciliyet||""],[L("Talep Edenin Adı Soyadı:"),f.talepEden||"",ara,L("İhtiyaç Tarihi:"),f.ihtiyacTarihi||BOS],
      [L("Talep Edenin Görevi:"),f.gorev||"",ara,L("Teslim Yeri:"),f.teslimYeri||""],[L("Talep Edenin Departmanı:"),f.departman||"",ara,L("Önerilen Firma:"),f.onerilenFirma||""],
      [L("Talep Edilen Proje Adı:"),f.proje||"",ara,L("Önerilen İlgili Kişi:"),f.ilgiliKisi||""]]});
    B.y+=4; B.yaz("TALEP NO: "+s.no,KEN,B.y,{g:1,f:9,c:N}); B.yaz(al.length+" kalem · tutarlar KDV hariç",KEN+W,B.y,{f:7,c:[85,85,85],h:"right"}); B.y+=2.6;
    B.tablo({showHead:"everyPage",head:[["No","MALZEME ADI","Firma Bilgisi","MİKTAR","BİRİM","AMAÇ","Tutar ₺","Tutar $","Tutar €"]],
      columnStyles:{0:{cellWidth:8,...orta},1:{fontStyle:"bold"},2:{cellWidth:21},3:{cellWidth:14,...orta},4:{cellWidth:12,...orta},5:{cellWidth:22,...orta},6:{cellWidth:kt,...sag},7:{cellWidth:20,...sag},8:{cellWidth:ke,...sag}},
      body:al.length?al.map((k,i)=>[i+1,gy(k.ad),"",fq.format(k.alinacak),k.birim,k.amac,tl(k.tutar),us(k.tutar),eu(k.tutar)]):[[{content:"Satın alınacak malzeme yok.",colSpan:9,styles:orta}]]});
    // toplam, gerekçe ve imza birlikte kalsın; tek başına toplam satırı sonraki sayfaya düşmesin
    const liste=s.urunler.map(u=>gy(`${u.ad} (${u.model}) × ${f0.format(u.adet)}`)).join(" · ");
    B.yer(39+3*Math.ceil(liste.length/125)); const t={fontStyle:"bold",fillColor:A,halign:"right"};
    B.tablo({columnStyles:{0:{cellWidth:W-20-kt-ke},1:{cellWidth:kt},2:{cellWidth:20},3:{cellWidth:ke}},body:[[{content:"Toplam:",styles:{...sag,fontStyle:"bold",lineWidth:0}},{content:tl(top),styles:t},{content:n2(top)+" $",styles:t},{content:eu(top),styles:t}]]});
    B.y+=2; B.tablo({styles:{halign:"center",fontSize:7.5},head:[["AYRINTILI TALEP GEREKÇESİ"]],body:[[`Üretim planı kapsamındaki malzeme ihtiyacıdır. Satış için ${f0.format(say("SATIŞ"))} adet, stok için ${f0.format(say("STOK"))} adet ürün üretilecek / temin edilecektir.\n`+
      liste]]});
    B.imza([{baslik:"Talep Eden",ad:f.talepEden,gorev:f.gorev},...(f.onaylar||[]).map(o=>({baslik:"Onay Yetkili",...o}))]);
    return B.son([f.dokumanNo,s.no].filter(Boolean).join(" · "));
  }

  function rapor(s,B,oranAd){
    const T=s.toplam, f=s.form||{}, orta={halign:"center"}, sag={halign:"right"}, ad=u=>gy(`${u.grup} – ${u.ad} (${u.model})`), d=B.d;
    B.bas("ÜRETİM – SATIŞ – KÂRLILIK ÖZETİ",[["Tarih:",tar(s.tarih)],["Talep No:",s.no],["Hazırlayan:",f.gorev]]);
    const kp=[["ÜRETİLECEK",f0.format(T.adet)+" adet"],["TOPLAM MALİYET",n2(T.maliyet)+" $"],["TOPLAM SATIŞ",n2(T.satis)+" $"],["TOPLAM KÂR",n2(T.kar)+" $",T.kar<0?KIR:YES],["KÂRLILIK",yuz(T.satis?T.kar/T.satis:null)]], w=W/5;
    d.setDrawColor(...G); d.rect(KEN,B.y,W,11.5); kp.forEach(([a,b,c],i)=>{ const x=KEN+i*w; if(i) d.line(x,B.y,x,B.y+11.5); B.yaz(a,x+2,B.y+3.4,{f:6,c:[85,85,85],b:1}); B.yaz(b,x+2,B.y+7.8,{f:10,b:1,c:c||N}); }); B.y+=14.2;
    B.yaz(`Satış için ${f0.format(s.satisB.adet)} adet · Stok için ${f0.format(s.stokB.adet)} adet · Tutarlar USD, KDV hariç`,KEN,B.y,{f:7,c:[68,68,68]}); B.y+=1;
    B.h3("1) ÜRÜNLER – SATIŞ / STOK");
    B.tablo({head:[["No","Ürün","Adet","Amaç"]],columnStyles:{0:{cellWidth:9,...orta},2:{cellWidth:20,...orta},3:{cellWidth:28,...orta}},body:s.urunler.length?s.urunler.map((u,i)=>[i+1,ad(u),f0.format(u.adet),u.amac]):[[{content:"Ürün yok.",colSpan:4,styles:orta}]]});
    B.h3("2) STOK KONTROLÜ");
    B.tablo({body:[["Depo stok kontrolü yapılmıştır."],[`Eksikler Satın Alma Talep Formu'na yazıldı: ${s.kalemler.filter(k=>k.alinacak>0).length} kalem satın alınacak, ${s.kalemler.filter(k=>k.stoktan>0).length} kalem stoktan karşılanacak.`]]});
    B.h3("3) MALİYET – SATIŞ – KÂRLILIK (PROJEKSİYON)",24);
    const kr=v=>({content:n2(v),styles:v<0?{textColor:KIR}:{}}), top=(t,x,st)=>[{content:t,colSpan:2,styles:{halign:"left"}},f0.format(x.adet),"",n2(x.mal),n2(x.ek),n2(x.maliyet),n2(x.satis),kr(x.kar),x.satis?yuz(x.kar/x.satis):"–"].map(h=>{ const c=typeof h==="object"?h:{content:h}; return {...c,styles:{fontStyle:"bold",...st,...(c.styles||{})}}; });
    B.tablo({showHead:"everyPage",styles:{fontSize:m7(B)},head:[["No","Ürün","Adet","Amaç","Malzeme\nMaliyeti ($)","İşçilik + Genel\nGiderler ($)","Toplam\nMaliyet ($)","Satış Bedeli /\nProjeksiyon ($)","Kâr ($)","Kârlılık\n%"]],
      columnStyles:{0:{cellWidth:7,...orta},2:{cellWidth:11,...orta},3:{cellWidth:14,...orta},4:{cellWidth:20,...sag},5:{cellWidth:20,...sag},6:{cellWidth:20,...sag},7:{cellWidth:21,...sag},8:{cellWidth:19,...sag},9:{cellWidth:14,...sag}},
      body:[...s.urunler.map((u,i)=>[i+1,ad(u),f0.format(u.adet),u.amac,n2(u.topMal),n2(u.topEk),n2(u.topMaliyet),n2(u.topSatis),kr(u.topKar),u.topSatis?yuz(u.topKar/u.topSatis):"–"]),
        top("SATIŞ İÇİN ÜRETİLENLER",s.satisB,{fillColor:A}),top("STOK İÇİN (PROJEKSİYON)",s.stokB,{fillColor:A}),top("GENEL TOPLAM",T,{fillColor:H,textColor:N})]});
    B.h3("4) SATIN ALMA TALEBİ");
    B.tablo({columnStyles:{1:{cellWidth:38,...sag,fontStyle:"bold"}},body:[[`Satın alma talep tutarı (${s.no})`,n2(s.talepTutar)+" $"],[{content:"Gider oranları (malzeme maliyetinin %'si): "+oranAd.map(([k,l])=>l+" "+yuz(+(s.oranlar||{})[k]||0)).join(" · "),colSpan:2,styles:{fontSize:6.8,textColor:[85,85,85],fontStyle:"normal",halign:"left"}}]]});
    B.y+=4; B.imza([{baslik:"Hazırlayan",ad:f.talepEden,gorev:f.gorev},...(f.onaylar||[]).map(o=>({baslik:"Onay",...o}))]);
    return B.son("Yönetim Raporu · "+s.no);
  }
  const m7=B=>Math.min(7.2,B.m.f);

  async function uret(tur,s,logo,oranAd){
    const F=await yukle(); let en=null;
    for(const m of [{f:8,p:1.05},{f:7.6,p:.8},{f:7.2,p:.55},{f:7,p:.4}]){ const B=belge(F,logo,m); B.m=m; const d=tur==="rapor"?rapor(s,B,oranAd||[]):talep(s,B), n=d.getNumberOfPages(); if(!en||n<en.n) en={d,n}; if(n===1) break; }
    en.d.setProperties({title:`${s.no} ${tur==="rapor"?"Yönetim Raporu":"Satın Alma Talep Formu"}`,creator:"CATALESS Üretim Planlama"}); return en.d;
  }
  const ad=(tur,s)=>`${s.no} ${tur==="rapor"?"Yonetim Raporu":"Satinalma Talep Formu"}.pdf`;
  window.PlanlamaPdf={ uret, ad,
    async indir(tur,s,logo,oranAd){ (await uret(tur,s,logo,oranAd)).save(ad(tur,s)); },
    // pencere tıklama anında açılır; yoksa tarayıcı engeller
    async yazdir(tur,s,logo,oranAd){ const p=window.open("","_blank"); try{ const d=await uret(tur,s,logo,oranAd); d.autoPrint(); const u=d.output("bloburl"); if(p) p.location.href=u; else d.save(ad(tur,s)); }catch(e){ if(p) p.close(); throw e; } } };
})();
