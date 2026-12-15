/* Ortak veritabanı (Supabase). Uygulamanın db.doc / db.collection arayüzünü kayitlar(yol, veri) tablosuna bağlar.
   planlama_uret.py bu dosyayı şifreli pakete gömer; __URL__ __KEY__ __EPOSTA__ __SEED__ yer tutucudur. */
(function(){
  const EPOSTA=__EPOSTA__, SK="recete-sifre-yonetim-y7ybse", OTURUM="cataless-ortak-oturum", P="cataless-uretim-yerel:", SEED=__SEED__;
  const C=new Map(), dinle={}; let sb=null;
  const kopya=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
  // jsonb anahtar sırasını değiştirir; karşılaştırma sıradan bağımsız olmalı
  const duz=v=>Array.isArray(v)?v.map(duz):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,duz(v[k])])):v;
  const ayni=(a,b)=>JSON.stringify(duz(a))===JSON.stringify(duz(b));
  const bildir=yol=>{ (dinle[yol]||[]).forEach(f=>f()); (dinle["col:"+yol.split("/")[0]]||[]).forEach(f=>f()); };
  const uyg=(yol,v)=>{ if(v===undefined){ if(!C.has(yol)) return; C.delete(yol); } else { if(C.has(yol)&&ayni(C.get(yol),v)) return; C.set(yol,v); } bildir(yol); };
  const satir=(yol,veri)=>({yol,veri,guncelleme:new Date().toISOString()});
  const yukle=async s=>{ const {error}=await sb.from("kayitlar").upsert(s); if(error) throw error; };
  async function hepsi(){ const m=new Map(); for(let b=0;;b+=1000){ const {data,error}=await sb.from("kayitlar").select("yol,veri").order("yol").range(b,b+999);
      if(error) throw error; data.forEach(r=>m.set(r.yol,r.veri)); if(data.length<1000) return m; } }
  async function tazele(){ const m=await hepsi(); for(const k of new Set([...C.keys(),...m.keys()])) uyg(k,m.get(k)); }
  const yerel=k=>{ try{ const v=localStorage.getItem(P+k); return v==null?undefined:JSON.parse(v); }catch(_){ return undefined; } };
  async function yereldenAktar(){ if(yerel("__aktarildi")) return; const s=[];
    for(const c of ["stok_hareketleri","talepler"]) for(const id of yerel("__ids:"+c)||[]){ const v=yerel(c+"/"+id); if(v!==undefined&&!C.has(c+"/"+id)) s.push(satir(c+"/"+id,v)); }
    if(s.length){ if(!confirm("Bu bilgisayarda ortak kayda geçmeden önce girilmiş "+s.length+" kayıt var (stok hareketi / talep). Ortak kayda aktarılsın mı?")) return;
      await yukle(s); s.forEach(x=>uyg(x.yol,x.veri)); }
    try{ localStorage.setItem(P+"__aktarildi","1"); }catch(_){} }
  const hazir=(async()=>{
    if(!window.supabase) throw new Error("Veritabanı kütüphanesi yüklenemedi");
    sb=window.supabase.createClient(__URL__,__KEY__,{auth:{persistSession:true,autoRefreshToken:true,storageKey:OTURUM}});
    const {data:{session}}=await sb.auth.getSession();
    if(!session){ let pw=""; try{ pw=localStorage.getItem(SK)||sessionStorage.getItem(SK)||""; }catch(_){}
      const {error}=await sb.auth.signInWithPassword({email:EPOSTA,password:pw}); if(error) throw error; }
    (await hepsi()).forEach((v,k)=>C.set(k,v));
    const eksik=Object.entries(SEED).filter(([k])=>!C.has(k));
    if(eksik.length){ const {error}=await sb.from("kayitlar").upsert(eksik.map(([k,v])=>satir(k,v)),{onConflict:"yol",ignoreDuplicates:true}); if(error) throw error; (await hepsi()).forEach((v,k)=>C.set(k,v)); }
    sb.channel("kayitlar").on("postgres_changes",{event:"*",schema:"public",table:"kayitlar"},p=>{
      if(p.eventType==="DELETE") p.old&&p.old.yol&&uyg(p.old.yol,undefined); else uyg(p.new.yol,p.new.veri); }).subscribe();
    document.addEventListener("visibilitychange",()=>{ if(document.visibilityState==="visible") tazele().catch(()=>{}); });
  })();
  hazir.then(()=>setTimeout(()=>yereldenAktar().catch(()=>alert("Eski kayıtlar aktarılamadı; sayfayı yenileyip tekrar deneyin.")),1500),e=>console.error("Ortak kayıt:",e.message));
  function abone(anahtar,f,err){ (dinle[anahtar]=dinle[anahtar]||[]).push(f); hazir.then(f,e=>err&&err(e)); return ()=>{ dinle[anahtar]=dinle[anahtar].filter(x=>x!==f); }; }
  function belge(yol){ return {
    onSnapshot:(cb,err)=>abone(yol,()=>{ const d=C.get(yol); cb({exists:d!==undefined,data:()=>kopya(d),metadata:{fromCache:false}}); },err),
    async set(d){ await hazir; const v=kopya(d); await yukle([satir(yol,v)]); uyg(yol,v); },
    async delete(){ await hazir; const {error}=await sb.from("kayitlar").delete().eq("yol",yol); if(error) throw error; uyg(yol,undefined); } }; }
  const koleksiyon=c=>({
    onSnapshot:(cb,err)=>abone("col:"+c,()=>cb({docs:[...C.keys()].filter(k=>k.startsWith(c+"/")).map(k=>({id:k.slice(c.length+1),data:()=>kopya(C.get(k))}))}),err),
    doc:id=>belge(c+"/"+(id||("y"+Date.now().toString(36)+Math.random().toString(36).slice(2,7)))) });
  const indir=(ad,veri,tur)=>{ const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([veri],{type:tur})); a.download=ad; document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); },1500); };
  const downloads={ async save({filename,data}){ const csv=/\.csv$/i.test(filename); indir(filename,csv?"﻿"+data:data,csv?"text/csv;charset=utf-8":"text/html;charset=utf-8"); } };
  window.claude={ use:async n=>n==="db"?{doc:belge,collection:koleksiyon}:n==="downloads"?downloads:n==="user"?{can:async()=>true}:null };
  window.__yedekAl=async()=>{ try{ await hazir; indir("CATALESS_Uretim_Yedek_"+new Date().toISOString().slice(0,10)+".json",JSON.stringify(Object.fromEntries(C)),"application/json"); }catch(_){ alert("Ortak kayda bağlanılamadı."); } };
  window.__yedekYukle=async dosya=>{ try{ const o=JSON.parse(await dosya.text()); if(!o["katalog/v1"]) throw 0; await hazir;
      if(!confirm("Yedekteki kayıtlar ortak kaydın üzerine yazılacak ve herkeste görünecek. Devam edilsin mi?")) return;
      await yukle(Object.entries(o).filter(([k])=>!k.startsWith("__")).map(([k,v])=>satir(k,v))); location.reload(); }
    catch(_){ alert("Yedek yüklenemedi."); } };
})();
