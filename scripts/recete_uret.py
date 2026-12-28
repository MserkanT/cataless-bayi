"""Müşteriye/ortağa verilecek ürün reçetesi + fiyat dökümü dosyasını üretir.
Kullanım: python3 scripts/recete_uret.py <katalog.json> <kod> "<Firma adı>" [carpan=1.05] ['{"FORKLIFT":0.18,...}']
Son değer: sektör başına Cataless kârlılığı. Sayfada alış fiyatı = maliyet × (1 + oran) gösterilir; verilmezse dosyadaki mevcut oranlar korunur.
<katalog.json>: Üretim Planlama veritabanındaki katalog/v1 (gerçek fiyatlar; repoya KONMAZ).
Her malzeme birim fiyatı × carpan yazılır; gider kalemleri (işçilik %12, amortisman/yönetim %3,
garanti %3, finans %2) bu malzeme toplamı üzerinden hesaplanır. E-Bike ürünleri dahil edilmez.
Hazır ürünlerde (hazir=1: şarj aleti, ESS aksesuarı) çarpan ve gider kalemleri uygulanmaz; katalogdaki ekOran kullanılır.
İç notlar (fiyat notu, tahmini/kesin durumu, reçete notu) dosyaya yazılmaz."""
import json, sys, os
R = os.path.join(os.path.dirname(__file__), "..", "data")
kat, kod, firma = sys.argv[1], sys.argv[2], sys.argv[3]
carpan = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
eski = f"{R}/recete/{kod}.json"
oran = json.loads(sys.argv[5]) if len(sys.argv) > 5 else (json.load(open(eski)).get("oran") if os.path.exists(eski) else None)
K = json.load(open(kat)); K = K.get("data", K)
if K["malzemeler"] and isinstance(K["malzemeler"][0], list):  # kısa biçim: [id, ad, birim, fiyat, grup]
    K = {"malzemeler": [dict(zip(("id", "ad", "birim", "fiyat", "grup"), m)) for m in K["malzemeler"]],
         "urunler": [dict(zip(("id", "ad", "grup", "model", "recete"), u)) for u in K["urunler"]]}
S = {u["id"]: u for u in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cataless-uretim-recete", "bayi-veri", "standart.json")))["urunler"]}
P = json.load(open(f"{R}/spek.json"))
M = {m["id"]: m for m in K["malzemeler"]}
GRUP_SIRA = ["Hücreler", "Modül Montaj Malzemeleri", "Alüminyum Baralar", "BMS ve Elektronik", "Güç ve Sinyal Kabloları",
             "Kablo Pabuçları ve Uçları", "Konnektör ve Soketler", "Makaron, Rakor ve Kablo Koruma", "Cıvata, Somun ve Pul",
             "Kasa ve Mekanik Parçalar", "Ambalaj ve Etiket"]
GIDER = [["İşçilik", 0.12], ["Amortisman ve yönetim", 0.03], ["Garanti", 0.03], ["Finans", 0.02]]
OPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cataless-uretim-recete", "bayi-veri", "opsiyonlar.json")))
ops_ = lambda uid, k: {"ops": [{x: o[x] for x in ("id", "kisa", "dahil", "ad") if x in o} | {"fark": round((o["maliyet"] - o.get("duser", 0)) * k, 2)} for o in OPS[uid]]} if uid in OPS else {}  # şarj aleti opsiyonu: maliyet × bayi kârı
urunler = []
for p in K["urunler"]:
    if p["grup"] == "E-BIKE": continue
    satir = []
    if p.get("hazir"):
        ic = os.environ.get("IC") == "1"; o = p.get("ekOran") or 0
        if oran and p["grup"] in oran and p["grup"] == "ŞARJ ALETİ": o = 0  # Cataless kârlılığı sayfada ayrı satırda eklenir
        for mid, q in p["recete"].items():
            m = M[mid]; bf = round(m["fiyat"] * (1 if ic else 1 + o), 4)
            satir.append({"grup": m["grup"], "ad": m["ad"] if ic else p["ad"], "birim": m["birim"], "miktar": q, "fiyat": bf, "tutar": round(q * bf, 4)})
        mal = round(sum(x["tutar"] for x in satir), 2); gider = [{"ad": "Cataless kârı", "oran": o, "tutar": round(mal * o, 2)}] if ic and o else []
        urunler.append({k: p[k] for k in ("id", "ad", "ad_en", "ad_es", "grup", "V", "A", "hs", "hazir") if k in p} | {"model": "", "satirlar": satir, "malzeme": mal, "gider": gider, "toplam": round(mal + sum(g["tutar"] for g in gider), 2)})
        continue
    for mid, q in p["recete"].items():
        m = M[mid]; bf = round((m["fiyat"] or 0) * carpan, 4)
        satir.append({"grup": m["grup"], "ad": m["ad"], "birim": m["birim"], "miktar": round(q, 4), "fiyat": bf, "tutar": round(q * bf, 4), **({"eksik": 1} if not m.get("fiyat") and os.environ.get("IC") == "1" else {})})
    satir.sort(key=lambda x: (GRUP_SIRA.index(x["grup"]) if x["grup"] in GRUP_SIRA else 99, x["ad"]))
    mal = round(sum(x["tutar"] for x in satir), 2)
    gider = [{"ad": a, "oran": o, "tutar": round(mal * o, 2)} for a, o in GIDER]
    u = S.get(p["id"], {}); sp = P.get(p["id"], {})
    urunler.append(ops_(p["id"], 1) | {"id": p["id"], "ad": p["ad"], "grup": p["grup"], "model": sp.get("code") or p["model"],
                    "kwh": u.get("kwh"), "V": u.get("V"), "Ah": u.get("Ah"), "hucre": u.get("hucre"), "hucreAdet": u.get("hucreAdet"),
                    "spek": {k: sp[k] for k in ("config", "v_nom", "v_charge", "v_cutoff", "spec_tr", "spec_en", "spec_es", "gorsel", "olcu", "olcu_en", "olcu_eks", "olcu_eks_en", "olcu_not", "olcu_not_en", "olcu_not_es", "olcu_eks_es", "agirlik_kg") if k in sp},
                    "satirlar": satir, "malzeme": mal, "gider": gider, "toplam": round(mal + sum(g["tutar"] for g in gider), 2)})
out = {"firma": firma, "tarih": "", "para": "USD", **({"oran": oran} if oran else {}), "urunler": urunler}
import datetime; out["tarih"] = datetime.date.today().isoformat()
json.dump(out, open(os.environ.get("RECETE_OUT") or f"{R}/recete/{kod}.json", "w"), ensure_ascii=False, indent=1)
for u in urunler: print(f'{u["model"]:16} {u["ad"][:30]:30} malzeme {u["malzeme"]:9.2f}  toplam {u["toplam"]:9.2f}  ({len(u["satirlar"])} kalem)')
print(f"recete.html?k={kod}")
