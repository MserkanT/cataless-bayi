"""ŞİFRELİ satıcı dosyası üretir: data/satici/<kod>.json (sayfa: satici.html?k=<kod>).
İç sürüm (Cataless satış ekibi): SIFRE='…' python3 scripts/satis_uret.py <katalog.json> <kod>
  taban = malzeme × 1,20 (işçilik ve giderler); hazır ürünler (şarj aleti, ESS parçası) alış fiyatı. Ayarlar özel depoda: bayi-veri/satis-ekibi.json
Bayi sürümü: SIFRE='…' python3 scripts/satis_uret.py <katalog.json> <kod> <bayi.json>
  bayi.json: {"ad": "…", "oran": {"FORKLIFT": …}, "istisna": {"<ürün id>": sabit alış fiyatı}} — taban = gerçek maliyet × (1 + sektör oranı). Bayinin dosyasına yalnız taban yazılır;
  gerçek maliyet ve oran YAZILMAZ. bayi.json bu (açık) repoya KONMAZ: cataless-uretim-recete/bayiler/.
Açık veri repoya YAZILMAZ (openssl aes-256-cbc, pbkdf2)."""
import json, os, sys, subprocess, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); ITER, GIDER, GIZLI = 300000, 1.20, 1.05
sifre = os.environ.get("SIFRE") or sys.exit("SIFRE ortam değişkeni gerekli")
K = json.load(open(sys.argv[1], encoding="utf-8")); K = K.get("katalog/v1", K); kod = sys.argv[2]
BAYI = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else None
AILE = {"MANLIFT": "MANLIFT / TEMİZLİK", "TÜMÜ": "MANLIFT / TEMİZLİK"}
V = os.environ.get("BAYI_VERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cataless-uretim-recete", "bayi-veri")  # açık repoda değil
ORAN = (BAYI or json.load(open(f"{V}/satis-ekibi.json")))["oran"]
k_ = lambda grup: 1 + (ORAN[grup] if BAYI else ORAN.get(grup, 0))  # bayide her sektörün oranı yazılı olmalı
assert BAYI or set(ORAN) <= {"FORKLIFT", "TRANSPALET", "MANLIFT / TEMİZLİK", "ESS", "E-BIKE", "ŞARJ ALETİ"}
S = json.load(open(f"{V}/standart.json")); F = json.load(open(f"{V}/fiyatlar.json")); P = json.load(open(f"{R}/spek.json"))
M = {m["id"]: m for m in K["malzemeler"]}; RC = {p["id"]: p for p in K["urunler"]}
assert set(RC) == {u["id"] for u in S["urunler"]}, "katalog ile standart.json ürünleri farklı"
OPS = json.load(open(f"{V}/opsiyonlar.json"))
ops_ = lambda uid, k: {"ops": [{x: o[x] for x in ("id", "kisa", "dahil", "ad") if x in o} | {"fark": round((o["maliyet"] - o.get("duser", 0)) * k, 2)} for o in OPS[uid]]} if uid in OPS else {}  # şarj aleti opsiyonu: maliyet × bayi kârı
urunler = []
for u in S["urunler"]:
    p = RC[u["id"]]; eksik = [M[m]["ad"] for m in p["recete"] if M[m]["fiyat"] is None]
    assert not eksik, f'{u["ad"]}: fiyatsız malzeme {eksik}'
    mal = sum(M[m]["fiyat"] * q for m, q in p["recete"].items()); taban = round(mal * (1 if p.get("hazir") else GIDER) * k_(u["grup"]), 2)
    if BAYI and u["id"] in BAYI.get("istisna", {}): taban = BAYI["istisna"][u["id"]]  # elle verilen bayi alış fiyatı
    sp = P.get(u["id"], {})
    urunler.append({k: u.get(k) for k in ("id", "ad", "grup", "kwh", "V", "Ah", "hucre", "hucreAdet")} | {k: u[k] for k in ("A", "ad_en", "hazir") if k in u} | ops_(u["id"], k_(u["grup"])) | {"model": sp.get("code") or u.get("model"), "taban": taban,
        "spek": {k: sp[k] for k in ("config", "v_nom", "v_charge", "v_cutoff", "spec_tr", "spec_en", "gorsel", "olcu", "olcu_en", "olcu_eks", "olcu_eks_en", "olcu_not", "olcu_not_en", "agirlik_kg") if k in sp}})
# Konfigüratör: fiyatlar.json ortalamalarındaki gizli kâr (×1,05) çıkarılır
fiyat = {a: {x: round(y / GIZLI * k_(AILE.get(a, a)), 6) for x, y in v.items()} | {"hucre": {h["kod"]: round(h["b"] / GIZLI * k_(AILE.get(a, a)), 6) for h in F["hucreler"]}} for a, v in F["aileler"].items()}
paket = {"sistemBolen": F["sistemBolen"], "hucreler": [{x: h[x] for x in ("kod", "ad", "kimya", "tip", "v", "ah", "max", "min")} for h in F["hucreler"]], "fiyat": fiyat}
ham = json.dumps({"mod": "bayi" if BAYI else "ic", "bayi": BAYI["ad"] if BAYI else "Cataless Satış Ekibi", "paket": paket, "guncelleme": S["surum"][:10], "surum": S["surum"], "urunler": urunler}, ensure_ascii=False, separators=(",", ":")).encode()
ssl = lambda d, v: subprocess.run(["openssl", "enc", *d, "-aes-256-cbc", "-pbkdf2", "-iter", str(ITER), "-md", "sha256", "-pass", "env:SIFRE"], input=v, capture_output=True, check=True, env={**os.environ, "SIFRE": sifre}).stdout
sif = ssl(["-salt"], ham); assert ssl(["-d"], sif) == ham
json.dump({"sifreli": 1, "alg": "openssl-aes-256-cbc-pbkdf2-sha256", "iter": ITER, "veri": base64.b64encode(sif).decode()}, open(f"{R}/satici/{kod}.json", "w"))
for u in urunler: print(f'{u["ad"][:38]:38} {u["taban"]:10.2f}')
print(f"satici.html?k={kod}")
