"""Cataless satış personeli ve yönetimi için ŞİFRELİ reçete sayfası verisi (gerçek maliyetler).
Kullanım: SIFRE='<şifre>' python3 scripts/ic_uret.py <katalog.json> <kod> ["Firma / başlık"]
- Malzeme birim fiyatları çarpansız (gerçek); gider kalemleri recete_uret.py ile aynı (%20).
- Fiyatı olmayan malzemeler "eksik" işaretlenir, sayfada kırmızı görünür.
- Çıktı data/recete/<kod>.json: AES-256-CBC, PBKDF2-SHA256 (openssl enc biçimi). Açık veri repoya YAZILMAZ.
Sayfa: recete.html?k=<kod> — açılışta şifre sorar. Şifreyi değiştirmek için aynı komutu yeni SIFRE ile çalıştırıp push et."""
import json, os, sys, subprocess, tempfile, base64
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
kat, kod = sys.argv[1], sys.argv[2]
firma = sys.argv[3] if len(sys.argv) > 3 else "Cataless Satış ve Yönetim"
sifre = os.environ.get("SIFRE") or sys.exit("SIFRE ortam değişkeni gerekli")
ITER = 300000
with tempfile.TemporaryDirectory() as td:
    ac = os.path.join(td, "ac.json")
    subprocess.run([sys.executable, os.path.join(B, "scripts/recete_uret.py"), kat, kod, firma, "1"], check=True,
                   env={**os.environ, "RECETE_OUT": ac, "IC": "1"}, stdout=subprocess.DEVNULL)
    D = json.load(open(ac, encoding="utf-8"))
    D["mod"] = "ic"
    for u in D["urunler"]:
        n = sum(1 for s in u["satirlar"] if s.get("eksik"))
        if n: u["eksik"] = n
    ham = json.dumps(D, ensure_ascii=False, separators=(",", ":")).encode()
    sif = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-salt", "-pass", "env:SIFRE"],
                         input=ham, capture_output=True, check=True, env={**os.environ, "SIFRE": sifre}).stdout
    geri = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"],
                          input=sif, capture_output=True, check=True, env={**os.environ, "SIFRE": sifre}).stdout
    assert geri == ham, "şifre çözme denemesi başarısız"
out = {"sifreli": 1, "alg": "openssl-aes-256-cbc-pbkdf2-sha256", "iter": ITER, "tarih": D["tarih"], "veri": base64.b64encode(sif).decode()}
json.dump(out, open(os.path.join(B, "data/recete", kod + ".json"), "w"), indent=0)
for u in D["urunler"]:
    print(f'{u["model"]:16} {u["ad"][:30]:30} malzeme {u["malzeme"]:9.2f}  toplam {u["toplam"]:9.2f}' + (f'  ({u["eksik"]} fiyatsız)' if u.get("eksik") else ""))
print(f"recete.html?k={kod}  ({len(sif)//1024} KB şifreli)")
