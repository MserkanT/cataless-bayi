"""Satıcı fiyat dosyalarını üretir: data/satici/<kod>.json
Kullanım (repo kökünde): python3 scripts/satici_uret.py
Kaynaklar: data/standart.json (b = bayinin gördüğü Cataless maliyeti),
           data/bayiler.json (sektör oranı, ürün istisnası, bayi sahibinin minimum kârı),
           data/spek.json (teknik özellikler).
Satıcı dosyasında maliyet ve anlaşılan fiyat YOKTUR; yalnız satıcıya taban fiyat yazılır:
  anlaşılan = istisna[ürün] varsa o, yoksa b × (1 + oran[sektör])
  taban     = anlaşılan × (1 + minKar[sektör])"""
import json, os, glob
R = os.path.join(os.path.dirname(__file__), "..", "data")
S = json.load(open(f"{R}/standart.json")); B = json.load(open(f"{R}/bayiler.json")); P = json.load(open(f"{R}/spek.json"))
os.makedirs(f"{R}/satici", exist_ok=True)
gecerli = set()
for b in B["bayiler"]:
    urunler = []
    for u in S["urunler"]:
        g = u["grup"]; anl = b.get("istisna", {}).get(u["id"]) or u["b"] * (1 + b["oran"].get(g, 0))
        taban = round(anl * (1 + b.get("minKar", {}).get(g, 0)), 2)
        sp = P.get(u["id"], {})
        urunler.append({k: u.get(k) for k in ("id", "ad", "grup", "kwh", "V", "Ah", "hucre", "hucreAdet")} |
                       {"model": sp.get("code") or u.get("model"), "taban": taban,
                        "spek": {k: sp[k] for k in ("config", "v_nom", "v_charge", "v_cutoff", "spec_tr", "spec_en") if k in sp}})
    out = {"bayi": b["ad"], "guncelleme": b.get("guncelleme") or B.get("guncelleme"), "surum": S["surum"], "urunler": urunler}
    json.dump(out, open(f"{R}/satici/{b['kod']}.json", "w"), ensure_ascii=False, indent=1); gecerli.add(b["kod"] + ".json")
    print(f"{b['ad']}: satici.html?k={b['kod']}  ({len(urunler)} ürün)")
for f in glob.glob(f"{R}/satici/*.json"):
    if os.path.basename(f) not in gecerli: os.remove(f); print("silindi:", f)
