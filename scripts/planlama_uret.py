"""Üretim Planlama uygulamasını (sipariş, ihtiyaç-stok, satınalma talebi, yönetim raporu, stok,
onaylanan talepler, reçeteler) şifreli olarak bu siteye koyar: planlama.html açılışta şifre sorar.
Kaynak: cataless-uretim-recete/webapp/CATALESS_Uretim_Planlama_cevrimdisi.html (gerçek fiyatlar; açık hali repoya KONMAZ).
Kullanım: SIFRE='<şifre>' python3 scripts/planlama_uret.py [kaynak.html]
Şifre recete.html?k=yonetim-y7ybse ile aynı olmalı (tek girişle ikisi de açılır)."""
import os, sys, json, subprocess, base64
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
src = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Desktop/GitHub/cataless-uretim-recete/webapp/CATALESS_Uretim_Planlama_cevrimdisi.html")
sifre = os.environ.get("SIFRE") or sys.exit("SIFRE ortam değişkeni gerekli")
IC_KOD = "yonetim-y7ybse"; ITER = 300000
h = open(src, encoding="utf-8").read()
def R(a, b):
    global h
    assert h.count(a) == 1, a[:60]; h = h.replace(a, b)
R(re_ := '<span>Çevrimdışı sürüm · kayıtlar bu bilgisayardaki tarayıcıda tutulur (reçeteler 14.12.2026).</span>',
  '<span>Kayıtlar bu cihazın tarayıcısında tutulur · başka cihaza geçerken <b>Yedek al</b> / <b>Yedeği yükle</b> kullanın.</span>')
R('<a href="#recete"><span class="n">7</span>Reçeteler ve Fiyatlar</a>',
  f'<a href="#recete"><span class="n">7</span>Reçeteler ve Fiyatlar</a>\n      <a href="recete.html?k={IC_KOD}"><span class="n">8</span>Ürün Listesi · Fiyat · TDS</a>\n'
  f'      <a href="#" onclick="try{{localStorage.removeItem(\'recete-sifre-{IC_KOD}\');sessionStorage.removeItem(\'recete-sifre-{IC_KOD}\')}}catch(_){{}};location.href=\'planlama.html\';return false">Çıkış</a>')
R('<title>CATALESS Üretim Planlama</title>', '<title>CATALESS Üretim Planlama</title><meta name="robots" content="noindex">')
h = h.replace('border:1px solid #E3A36A;background:#fff;', 'border:1px solid #E3A36A;background:#fff;color:#8A4A12;')
# Hazır ürünler (şarj aleti, ESS aksesuarı): burada yalnız alış fiyatı görünür; kâr/gider eklenmez (ekOran diğer listelerde kullanılır)
R('const GROUP_ORDER = ["FORKLIFT","TRANSPALET","MANLIFT / TEMİZLİK","ESS","E-BIKE"];', 'const GROUP_ORDER = ["FORKLIFT","TRANSPALET","MANLIFT / TEMİZLİK","ESS","E-BIKE","ŞARJ ALETİ"];')
R('const gider={}; for (const [k] of RATE_KEYS) gider[k]=mal*(+R[k]||0);', 'const gider={}, eko=p.ekOran!=null?0:rsum; for (const [k] of RATE_KEYS) gider[k]=p.ekOran!=null?0:mal*(+R[k]||0);')
R('const maliyet=mal*(1+rsum);', 'const maliyet=mal*(1+eko);')
R('ekGider:mal*rsum, maliyet,', 'ekGider:mal*eko, maliyet,')
R('topEk:mal*rsum*adet,', 'topEk:mal*eko*adet,')
R("toplam ${pct(c.rsum)}</span>", "toplam ${pct(c.rsum)} · hazır ürünlerde (şarj aleti, ESS aksesuarı) uygulanmaz</span>")
R('batarya üretilecektir', 'ürün üretilecek / temin edilecektir')
# Talep formu ve yönetim raporu: .html yerine A4'e göre çizilen PDF (assets/planlama-pdf.js)
R('</title><meta name="robots" content="noindex">', '</title><meta name="robots" content="noindex"><script src="assets/planlama-pdf.js?v=1"></script>')
R('<button class="btn" data-act="indir-talep-html">Formu indir (.html)</button>', '<button class="btn primary" data-act="pdf-talep">Formu PDF indir</button><button class="btn" data-act="yazdir-talep">Yazdır</button>')
R("İndirilen .html dosyasını tarayıcıda açıp yazdırabilir veya PDF olarak kaydedebilirsiniz. .csv dosyası Excel'de açılır.", "PDF A4 kâğıda göre hazırlanır; sayfa sayısı kendiliğinden en aza iner. .csv dosyası Excel'de açılır.")
R('<button class="btn" data-act="indir-rapor-html">Raporu indir (.html)</button>', '<button class="btn primary" data-act="pdf-rapor">Raporu PDF indir</button><button class="btn" data-act="yazdir-rapor">Yazdır</button>')
R('data-id="${t._id}">Formu indir</button>', 'data-id="${t._id}">Formu PDF indir</button>')
R('data-id="${t._id}">Raporu indir</button>', 'data-id="${t._id}">Raporu PDF indir</button>')
R('async function download(name, data){', """async function pdfVer(is, tur, s){
  try { if (!window.PlanlamaPdf) throw new Error("PDF kodu yüklenmedi"); toast("PDF hazırlanıyor…"); await PlanlamaPdf[is](tur, s, LOGO, RATE_KEYS); toast(is==="indir"?"İndirildi: "+PlanlamaPdf.ad(tur,s):"Yazdırma sayfası açıldı."); }
  catch(e){ console.error(e); toast("PDF hazırlanamadı. Bağlantıyı kontrol edip sayfayı yenileyin."); }
}
async function download(name, data){""")
R('else if (a==="indir-talep-html"){ const s=snapshot(c); download(`${s.no} Satinalma Talep Formu.html`, standalone(s.no+" Satın Alma Talep Formu", docTalep(s))); }',
  'else if (/^(pdf|yazdir)-(talep|rapor)$/.test(a)){ const [is,tur]=a.split("-"); if (c) pdfVer(is==="pdf"?"indir":"yazdir", tur, snapshot(c)); }')
R('  else if (a==="indir-rapor-html"){ const s=snapshot(c); download(`${s.no} Yonetim Raporu.html`, standalone(s.no+" Yönetim Raporu", docRapor(s))); }\n', '')
R('download(`${t.no} Satinalma Talep Formu.html`, standalone(t.no+" Satın Alma Talep Formu", docTalep(t)));', 'pdfVer("indir","talep",t);')
R('download(`${t.no} Yonetim Raporu.html`, standalone(t.no+" Yönetim Raporu", docRapor(t)));', 'pdfVer("indir","rapor",t);')
# Yazarken sayfa yenilenince alandaki ham metin korunsun ("12," -> "12" olup 125'e dönüşmesin)
R('const act=document.activeElement, fid=act&&act.id,', 'const act=document.activeElement, ham=act&&act.tagName==="INPUT"?act.value:null, fid=act&&act.id,')
R('if (el) { el.focus({preventScroll:true});', 'if (el) { if (ham!=null&&el.inputMode==="decimal") el.value=ham; el.focus({preventScroll:true});')
# SUPA_URL + SUPA_KEY (anon/publishable) verilirse kayıtlar tarayıcı yerine ortak Supabase veritabanında tutulur.
SUPA_URL, SUPA_KEY = os.environ.get("SUPA_URL"), os.environ.get("SUPA_KEY")
if SUPA_URL and SUPA_KEY:
    i = h.index("<script>\n/* Çevrimdışı sürüm"); j = h.index("</script>", i) + len("</script>")
    eski = h[i:j]; seed, _ = json.JSONDecoder().raw_decode(eski[eski.index("SEED=") + 5:])
    js = open(os.path.join(B, "scripts/planlama_ortak.js"), encoding="utf-8").read().split("*/", 1)[1]
    for k, v in (("__URL__", SUPA_URL), ("__KEY__", SUPA_KEY), ("__EPOSTA__", os.environ.get("SUPA_EPOSTA", "planlama@cataless.com")), ("__SEED__", seed)):
        js = js.replace(k, json.dumps(v, ensure_ascii=False).replace("</", "<\\/"))
    lib = os.environ.get("SUPA_LIB") or '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js" integrity="sha384-rwykjmWNwVxboyFmvK9OXN0wj9hnMHA2aAHtits54DuACyCq0M2PrSNxhRb+hvXT" crossorigin="anonymous"></script>'
    h = h[:i] + lib + "\n<script>" + js + "</script>" + h[j:]
    R('<span>Kayıtlar bu cihazın tarayıcısında tutulur · başka cihaza geçerken <b>Yedek al</b> / <b>Yedeği yükle</b> kullanın.</span>',
      '<span>Ortak kayıt · herkes aynı stok, talep ve siparişi görür.</span>')
    R("try{localStorage.removeItem(", "try{localStorage.removeItem('cataless-ortak-oturum');localStorage.removeItem(")
ham = h.encode()
env = {**os.environ, "SIFRE": sifre}
sif = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-salt", "-pass", "env:SIFRE"], input=ham, capture_output=True, check=True, env=env).stdout
geri = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"], input=sif, capture_output=True, check=True, env=env).stdout
assert geri == ham
json.dump({"sifreli": 1, "alg": "openssl-aes-256-cbc-pbkdf2-sha256", "iter": ITER, "veri": base64.b64encode(sif).decode()}, open(os.path.join(B, "data/planlama.json"), "w"))
print(f"data/planlama.json ({len(sif)//1024} KB şifreli)")
