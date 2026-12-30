"""Gelen talepler ekranının (talepler.html) bağlantı bilgisini şifreler → data/talepler.json.
Kullanım: SIFRE='<sayfa şifresi>' SUPA_URL=… SUPA_KEY=… python3 scripts/talepler_uret.py
Şifre Üretim Planlama ile aynı olmalı: aynı şifreyle ortak kayda da (planlama kullanıcısı) girilir."""
import json, os, subprocess, base64
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); E = os.environ; ITER = 300000
ham = json.dumps({"url": E["SUPA_URL"], "key": E["SUPA_KEY"], "eposta": E.get("SUPA_EPOSTA", "planlama@cataless.com")}).encode()
ssl = lambda d, v: subprocess.run(["openssl", "enc", *d, "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"], input=v, capture_output=True, check=True).stdout
sif = ssl(["-salt"], ham); assert ssl(["-d"], sif) == ham
json.dump({"sifreli": 1, "iter": ITER, "veri": base64.b64encode(sif).decode()}, open(os.path.join(B, "data/talepler.json"), "w"))
print("data/talepler.json")
