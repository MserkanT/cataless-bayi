"""Doğrudan satış müşterisi için ŞİFRELİ ürün + alış fiyatı sayfası (recete.html?k=<kod>).
Kullanım: python3 scripts/dogrudan_uret.py <katalog.json> <kod>
- Ayar özel depoda: cataless-uretim-recete/dogrudan/<kod>.json {"ad", "oran": {sektör: oran, "diger": oran}, "nakliye": palet başına $, "carpan": ham maliyet çarpanı}; bu (açık) repoya KONMAZ.
- Şifre: ~/.cataless-bayi-sifreler.json → "<kod>". Talep ekranı anahtarı: "<kod>:talep".
- Müşterinin dosyasına yalnız alış fiyatı ve fiyatsız reçete içeriği yazılır; maliyet, birim fiyat ve oran YAZILMAZ.
- SUPA_URL + SUPA_KEY verilirse talepler ortak kayda düşer (talepler.html); verilmezse yalnız e-posta gider.
- Çıktı data/recete/<kod>.json: openssl aes-256-cbc / pbkdf2."""
import json, os, sys, subprocess, tempfile, base64
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); ITER = 300000
kat, kod = sys.argv[1], sys.argv[2]
A = json.load(open(os.path.join(B, "../cataless-uretim-recete/dogrudan", kod + ".json"), encoding="utf-8"))
P = json.load(open(os.path.expanduser("~/.cataless-bayi-sifreler.json"))); sifre = P[kod]
CARPAN = A.get("carpan", 1)  # giderlerden önce ham maliyete uygulanır; hazır ürün ve opsiyonda alış fiyatına
oran = lambda g: A["oran"].get(g, A["oran"]["diger"])
K = json.load(open(kat, encoding="utf-8")); K = K.get("katalog/v1", K)
with tempfile.TemporaryDirectory() as td:
    k2, ac = os.path.join(td, "k.json"), os.path.join(td, "ac.json"); json.dump(K, open(k2, "w"))
    env = {k: v for k, v in os.environ.items() if k != "IC"} | {"RECETE_OUT": ac}
    # şarj aletinde katalogdaki ekOran yerine buradaki oran geçerli
    subprocess.run([sys.executable, os.path.join(B, "scripts/recete_uret.py"), k2, kod, A["ad"], str(CARPAN), json.dumps({"ŞARJ ALETİ": 1})], check=True, env=env, stdout=subprocess.DEVNULL)
    D = json.load(open(ac, encoding="utf-8"))
M = {m["id"]: m for m in K["malzemeler"]}
for p in K["urunler"]:
    if p["grup"] != "E-BIKE": assert all(M[m]["fiyat"] for m in p["recete"]), p["ad"] + ": fiyatsız malzeme var"
U = []
for u in D["urunler"]:
    c = 1 + oran(u["grup"]); hz = CARPAN if u.get("hazir") else 1  # recete_uret hazır ürüne çarpan uygulamaz
    y = {k: v for k, v in u.items() if k not in ("malzeme", "gider", "toplam", "satirlar", "ops")}
    y["alis"] = round(u["toplam"] * hz * c, 2)
    y["satirlar"] = [] if u.get("hazir") else [{k: s[k] for k in ("grup", "ad", "birim", "miktar")} for s in u["satirlar"]]
    if "ops" in u: y["ops"] = [o | {"fark": round(o["fark"] * CARPAN * c, 2)} for o in u["ops"]]
    U.append(y); print(f'{u["grup"][:18]:18} {u["ad"][:36]:36} maliyet {u["toplam"]:9.2f}  alış {y["alis"]:9.2f}')
out = {"mod": "dogrudan", "firma": A["ad"], "tarih": D["tarih"], "para": "USD", "nakliye": A.get("nakliye", 0), "urunler": U}
if os.environ.get("SUPA_URL") and os.environ.get("SUPA_KEY"):
    out["talep"] = {"url": os.environ["SUPA_URL"], "key": os.environ["SUPA_KEY"], "anahtar": P[kod + ":talep"]}
ham = json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode()
assert not any(x in ham.decode() for x in ('"fiyat"', '"tutar"', '"oran"', '"malzeme"', '"gider"', '"toplam"'))
ssl = lambda d, v: subprocess.run(["openssl", "enc", *d, "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"], input=v, capture_output=True, check=True, env={**os.environ, "SIFRE": sifre}).stdout
sif = ssl(["-salt"], ham); assert ssl(["-d"], sif) == ham
json.dump({"sifreli": 1, "alg": "openssl-aes-256-cbc-pbkdf2-sha256", "iter": ITER, "tarih": D["tarih"], "veri": base64.b64encode(sif).decode()}, open(os.path.join(B, "data/recete", kod + ".json"), "w"), indent=0)
print(f"recete.html?k={kod}  talep ekranı: {'ortak kayıt + e-posta' if 'talep' in out else 'yalnız e-posta'}")
