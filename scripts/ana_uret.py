"""Ana bayi sayfası (index.html) ve anlaşma listesinin (anlasma.html) ŞİFRELİ verisi: data/ana.json
Kullanım: SIFRE='…' python3 scripts/ana_uret.py
Kaynaklar açık repoda DEĞİL: cataless-uretim-recete/bayi-veri/{standart,fiyatlar,bayiler}.json (BAYI_VERI ile değiştirilebilir)."""
import json, os, sys, subprocess, base64
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V = os.environ.get("BAYI_VERI") or f"{K}/../cataless-uretim-recete/bayi-veri"
sifre = os.environ.get("SIFRE") or sys.exit("SIFRE ortam değişkeni gerekli"); ITER = 300000
ham = json.dumps({a: json.load(open(f"{V}/{a}.json")) for a in ("standart", "fiyatlar", "bayiler")}, ensure_ascii=False, separators=(",", ":")).encode()
ssl = lambda d, v: subprocess.run(["openssl", "enc", *d, "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"], input=v, capture_output=True, check=True, env={**os.environ, "SIFRE": sifre}).stdout
sif = ssl(["-salt"], ham); assert ssl(["-d"], sif) == ham
json.dump({"sifreli": 1, "alg": "openssl-aes-256-cbc-pbkdf2-sha256", "iter": ITER, "veri": base64.b64encode(sif).decode()}, open(f"{K}/data/ana.json", "w"))
print("data/ana.json yazıldı")
