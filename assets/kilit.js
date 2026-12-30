/* Şifreli veri + giriş ekranı (ana bayi sayfası ve anlaşma listesi). Dosya: scripts/ana_uret.py (openssl aes-256-cbc / pbkdf2).
   Kullanım: const D=await Kilit.ac("data/ana.json", {baslik, app, durum}); Kilit.yenile() → değiştiyse yeni veri, değişmediyse null. */
const Kilit=(()=>{ "use strict";
  let SK="ana-sifre", url, sifre=null, son=null;
  const oku=()=>{ try{ return localStorage.getItem(SK)||sessionStorage.getItem(SK); }catch(_){ return null; } };
  const sil=()=>{ try{ localStorage.removeItem(SK); sessionStorage.removeItem(SK); }catch(_){} };
  async function coz(v,pw){ const raw=Uint8Array.from(atob(v.veri),c=>c.charCodeAt(0)), km=await crypto.subtle.importKey("raw",new TextEncoder().encode(pw),"PBKDF2",false,["deriveBits"]);
    const b=new Uint8Array(await crypto.subtle.deriveBits({name:"PBKDF2",salt:raw.slice(8,16),iterations:v.iter,hash:"SHA-256"},km,384)), k=await crypto.subtle.importKey("raw",b.slice(0,32),"AES-CBC",false,["decrypt"]);
    return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:"AES-CBC",iv:b.slice(32)},k,raw.slice(16)))); }
  async function getir(){ const r=await fetch(url+"?t="+Date.now(),{cache:"no-store"}); if(!r.ok) throw new Error("veri"); return r.json(); }
  const ekran=(baslik,hata)=>`<div class="panel" style="max-width:420px;margin:40px auto"><div class="ph"><h2>${baslik} · şifre</h2></div><form id="kilit" style="display:flex;flex-direction:column;gap:12px;padding:16px">
    <label style="display:flex;flex-direction:column;gap:5px;font-weight:600;font-size:13px">Şifre<input class="inp" id="sifre" type="password" autocomplete="current-password" style="font-size:16px;padding:8px 10px;width:100%;text-align:left"></label>
    <label style="display:flex;gap:8px;align-items:center;font-size:13px"><input type="checkbox" id="hatirla" checked> Bu cihazda hatırla</label>
    ${hata?'<div class="banner bad" style="margin:0">Şifre yanlış.</div>':""}<button class="btn primary" type="submit">Aç</button></form></div>`;
  async function ac(u,o){ url=u; if(o.sk) SK=o.sk; // sk: başka bir sayfayla ortak giriş
    const v=await getir(); son=v.veri; const p=oku();
    if(p){ try{ const D=await coz(v,p); sifre=p; return D; }catch(_){ sil(); } }
    o.durum("","Şifre ile korunuyor"); o.app.innerHTML=ekran(o.baslik,false);
    return new Promise(tamam=>{ const dinle=async e=>{ if(e.target.id!=="kilit") return; e.preventDefault(); const f=e.target, pw=f.querySelector("#sifre").value.trim(), h=f.querySelector("#hatirla").checked, b=f.querySelector("button"); b.disabled=true; b.textContent="Açılıyor…";
      let D; try{ D=await coz(v,pw); }catch(_){ o.app.innerHTML=ekran(o.baslik,true); return; }
      sifre=pw; try{ (h?localStorage:sessionStorage).setItem(SK,pw); }catch(_){} o.app.removeEventListener("submit",dinle); tamam(D); }; o.app.addEventListener("submit",dinle); }); }
  // şifre değişmişse çözülemez → sayfa yenilenir, giriş ekranı gelir
  async function yenile(){ if(sifre==null) return null; const v=await getir(); if(v.veri===son) return null; let D; try{ D=await coz(v,sifre); }catch(_){ sil(); location.reload(); return null; } son=v.veri; return D; }
  document.addEventListener("click",e=>{ if(e.target.closest&&e.target.closest("[data-cikis]")){ e.preventDefault(); sil(); location.reload(); } });
  return {ac, yenile, sifre:()=>sifre, acik:()=>sifre!=null};
})();
