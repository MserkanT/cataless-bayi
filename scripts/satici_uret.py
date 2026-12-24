"""Satıcı fiyat dosyalarını üretir: data/satici/<kod>.json
Kullanım (repo kökünde): python3 scripts/satici_uret.py
Kaynaklar: cataless-uretim-recete/bayi-veri/standart.json (b = bayinin gördüğü Cataless maliyeti),
           bayi-veri/bayiler.json (sektör oranı, ürün istisnası, bayi sahibinin minimum kârı),
           data/spek.json (teknik özellikler).
Satıcı dosyasında maliyet ve anlaşılan fiyat YOKTUR; yalnız satıcıya taban fiyat yazılır:
  anlaşılan = istisna[ürün] varsa o, yoksa b × (1 + oran[sektör])
  taban     = anlaşılan × (1 + minKar[sektör])"""
import json, os, glob
R = os.path.join(os.path.dirname(__file__), "..", "data")
V = os.environ.get("BAYI_VERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cataless-uretim-recete", "bayi-veri")  # açık repoda değil
F = json.load(open(f"{V}/fiyatlar.json")); S = json.load(open(f"{V}/standart.json")); B = json.load(open(f"{V}/bayiler.json")); P = json.load(open(f"{R}/spek.json"))
os.makedirs(f"{R}/satici", exist_ok=True)
OPS = json.load(open(f"{V}/opsiyonlar.json"))
ops_ = lambda uid, k: {"ops": [{x: o[x] for x in ("id", "kisa", "dahil", "ad") if x in o} | {"fark": round((o["maliyet"] - o.get("duser", 0)) * k, 2)} for o in OPS[uid]]} if uid in OPS else {}  # şarj aleti opsiyonu: maliyet × bayi kârı
gecerli = set()
for b in B["bayiler"]:
    urunler = []
    for u in S["urunler"]:
        g = u["grup"]; anl = b.get("istisna", {}).get(u["id"]) or u["b"] * (1 + b["oran"].get(g, 0))
        taban = round(anl * (1 + b.get("minKar", {}).get(g, 0)), 2)
        sp = P.get(u["id"], {})
        urunler.append({k: u.get(k) for k in ("id", "ad", "grup", "kwh", "V", "Ah", "hucre", "hucreAdet")} | {k: u[k] for k in ("A", "ad_en", "hazir") if k in u} | ops_(u["id"], (1 + b["oran"].get(g, 0)) * (1 + b.get("minKar", {}).get(g, 0))) |
                       {"model": sp.get("code") or u.get("model"), "taban": taban,
                        "spek": {k: sp[k] for k in ("config", "v_nom", "v_charge", "v_cutoff", "spec_tr", "spec_en", "gorsel", "olcu", "olcu_en", "olcu_eks", "olcu_eks_en", "olcu_not", "olcu_not_en", "agirlik_kg") if k in sp}})
    # Özel paket: her aile için birim değerler × (1 + sektör oranı) × (1 + min. kâr); maliyet ve oranlar dosyada yok
    AILE = {"FORKLIFT": "FORKLIFT", "TRANSPALET": "TRANSPALET", "MANLIFT": "MANLIFT / TEMİZLİK", "ESS": "ESS", "E-BIKE": "E-BIKE", "TÜMÜ": "MANLIFT / TEMİZLİK"}
    fiyat = {}
    for a, v in F["aileler"].items():
        g = AILE.get(a, "MANLIFT / TEMİZLİK"); k = (1 + b["oran"].get(g, 0)) * (1 + b.get("minKar", {}).get(g, 0))
        fiyat[a] = {x: round(y * k, 4) for x, y in v.items()} | {"hucre": {h["kod"]: round(h["b"] * k, 4) for h in F["hucreler"]}}
    paket = {"sistemBolen": F["sistemBolen"], "hucreler": [{x: h[x] for x in ("kod", "ad", "kimya", "tip", "v", "ah", "max", "min")} for h in F["hucreler"]], "fiyat": fiyat}
    out = {"bayi": b["ad"], "paket": paket, "guncelleme": b.get("guncelleme") or B.get("guncelleme"), "surum": S["surum"], "urunler": urunler}
    json.dump(out, open(f"{R}/satici/{b['kod']}.json", "w"), ensure_ascii=False, indent=1); gecerli.add(b["kod"] + ".json")
    print(f"{b['ad']}: satici.html?k={b['kod']}  ({len(urunler)} ürün)")
for f in glob.glob(f"{R}/satici/*.json"):
    if os.path.basename(f) not in gecerli and not json.load(open(f)).get("sifreli"): os.remove(f); print("silindi:", f)
