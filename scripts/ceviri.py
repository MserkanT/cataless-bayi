"""Reçete sayfası için EN/ES çeviri yardımcıları.
- es_spec(spec_en): İngilizce teknik özellik metnini İspanyolcaya çevirir (sayılar 1.234,5 biçimine).
- malzeme(ad): Türkçe malzeme adını {"en":..., "es":...} olarak verir.
Kullanım: python3 scripts/ceviri.py  → data/ceviri.json'u (malzeme + grup sözlüğü) yeniden yazar
ve data/spek.json'daki her ürüne spec_es / olcu_not_es ekler."""
import json, os, re

R = os.path.join(os.path.dirname(__file__), "..", "data")

# ---------- teknik özellik EN -> ES ----------
SPEC = [
    ("TECHNICAL SPECIFICATIONS", "ESPECIFICACIONES TÉCNICAS"),
    ("Dimensions & Weight", "Dimensiones y peso"),
    ("Cells & Battery Management", "Celdas y gestión de batería"),
    ("Lifetime & Warranty", "Vida útil y garantía"),
    ("Electrical", "Valores eléctricos"),
    ("Overall dimensions (L × W × H)", "Dimensiones totales (L × A × H)"),
    ("Overall dimensions (D × W × H)", "Dimensiones totales (P × A × H)"),
    ("Body (L × W × H)", "Cuerpo (L × A × H)"),
    ("Body (D × W × H)", "Cuerpo (P × A × H)"),
    ("Body height", "Altura del cuerpo"),
    ("Length", "Longitud"), ("Width", "Anchura"), ("Height", "Altura"), ("Weight", "Peso"),
    ("excluding lifting eyes", "sin cáncamos de elevación"),
    ("incl. mounting feet, connectors and handles", "incl. patas de montaje, conectores y asas"),
    ("incl. mounting feet and handles", "incl. patas de montaje y asas"),
    ("incl. connectors and handles", "incl. conectores y asas"),
    ("incl. front handles and rack ears", "incl. asas frontales y orejas de rack"),
    ("incl. connectors", "incl. conectores"),
    ("Nominal voltage", "Tensión nominal"),
    ("Max. charge voltage", "Tensión máx. de carga"),
    ("Min. discharge voltage", "Tensión mín. de descarga"),
    ("Nominal capacity", "Capacidad nominal"),
    ("Nominal energy", "Energía nominal"),
    ("Continuous / peak discharge current", "Corriente de descarga continua / pico"),
    ("Continuous discharge current", "Corriente de descarga continua"),
    ("Continuous charge current", "Corriente de carga continua"),
    ("Cell chemistry", "Química de celda"),
    ("LFP (Lithium Iron Phosphate)", "LFP (litio-ferrofosfato)"),
    ("Integrated smart BMS: voltage, current, short-circuit and temperature protection",
     "BMS inteligente integrado: protección de tensión, corriente, cortocircuito y temperatura"),
    ("Communication: Bluetooth; CANBUS / RS485 optional", "Comunicación: Bluetooth; CANBUS / RS485 opcional"),
    ("Critical voltage warning, insulation monitoring board", "Aviso de tensión crítica, placa de control de aislamiento"),
    ("Display: UDAN display", "Pantalla: pantalla UDAN"),
    ("Display", "Pantalla"),
    ("Power connector", "Conector de potencia"),
    ("Included", "Incluye"),
    ("24V 50A charger", "cargador 24V 50A"),
    ("On/Off switch, rack mounting brackets", "interruptor On/Off, soportes de montaje en rack"),
    ("Rack mounting brackets", "Soportes de montaje en rack"),
    ("On/Off switch", "interruptor On/Off"),
    ("Series-connectable for high-voltage (HV) systems", "Conectable en serie para sistemas de alta tensión (HV)"),
    ("Cycle life", "Vida en ciclos"),
    ("cycles at 80% capacity retention", "ciclos con 80% de capacidad residual"),
    ("charge /", "carga /"), ("discharge)", "descarga)"),
    ("Average service life", "Vida útil media"),
    ("Warranty", "Garantía"),
    ("years", "años"),
    ("(3 s)", "(3 s)"),
]


def sayi_es(t):
    """1,028.5 -> 1.028,5 (yalnız rakam grupları)."""
    return re.sub(r"\d[\d.,]*\d", lambda m: m.group(0).translate(str.maketrans(",.", ".,")), t)


def es_spec(en):
    if not en: return ""
    out = []
    for l in en.split("\n"):
        for a, b in SPEC:
            l = l.replace(a, b)
        out.append(sayi_es(l))
    return "\n".join(out)


NOT_ES = {"kaldırma halkaları hariç": "sin cáncamos de elevación",
          "montaj ayakları, konnektör ve kulplar dahil": "incl. patas de montaje, conectores y asas",
          "montaj ayakları ve kulplar dahil": "incl. patas de montaje y asas",
          "konnektör ve kulplar dahil": "incl. conectores y asas",
          "ön kulplar ve rack kulakları dahil": "incl. asas frontales y orejas de rack",
          "konnektörler dahil": "incl. conectores"}

# ---------- malzeme adları ----------
GRUP = {
    "Hücreler": ("Cells", "Celdas"),
    "Modül Montaj Malzemeleri": ("Module assembly materials", "Materiales de montaje del módulo"),
    "Alüminyum Baralar": ("Aluminium busbars", "Barras de aluminio"),
    "BMS ve Elektronik": ("BMS & electronics", "BMS y electrónica"),
    "Güç ve Sinyal Kabloları": ("Power & signal cables", "Cables de potencia y señal"),
    "Kablo Pabuçları ve Uçları": ("Cable lugs & terminals", "Terminales de cable"),
    "Konnektör ve Soketler": ("Connectors & sockets", "Conectores y zócalos"),
    "Makaron, Rakor ve Kablo Koruma": ("Heat-shrink, glands & cable protection", "Termorretráctil, prensaestopas y protección de cables"),
    "Cıvata, Somun ve Pul": ("Bolts, nuts & washers", "Tornillos, tuercas y arandelas"),
    "Kasa ve Mekanik Parçalar": ("Enclosure & mechanical parts", "Carcasa y piezas mecánicas"),
    "Ambalaj ve Etiket": ("Packaging & labels", "Embalaje y etiquetas"),
}

# Sıra önemli: uzun ifadeler önce. (tr, en, es)
KELIME = [
    ("ALÜMİNYUM ATLAMA BARASI BÜKÜMLÜ", "aluminium jumper busbar, bent", "barra puente de aluminio, doblada"),
    ("ALÜMİNYUM PARALELLEME BARASI", "aluminium parallel busbar", "barra de paralelo de aluminio"),
    ("ATLAMA BARASI KISA", "jumper busbar, short", "barra puente, corta"),
    ("ATLAMA BARASI UZUN", "jumper busbar, long", "barra puente, larga"),
    ("KUTUP BARASI", "terminal busbar", "barra de polo"),
    ("KUTUP BARA", "terminal busbar", "barra de polo"),
    ("SERİ BARASI", " series busbar", " barra serie"),
    ("SERİ BARA", "series busbar", "barra serie"),
    ("Modüller Arası Kısa", "inter-module, short", "entre módulos, corta"),
    ("Modüller Arası Uzun", "inter-module, long", "entre módulos, larga"),
    ("Modül İçi Kısa", "intra-module, short", "dentro del módulo, corta"),
    ("Modül İçi Uzun", "intra-module, long", "dentro del módulo, larga"),
    ("15kWh Modül Barası", "15kWh module busbar", "Barra de módulo 15kWh"),
    ("Alüminyum Bara", "Aluminium busbar", "Barra de aluminio"),
    ("– Kutup", "– terminal", "– polo"), ("– Seri", "– series", "– serie"),
    ("Ambalaj 5kWh", "Packaging 5kWh", "Embalaje 5kWh"),
    ("Etiket COM Haberleşme", "Label COM communication", "Etiqueta COM comunicación"),
    ("Etiket Güvenlik Uyarı", "Label safety warning", "Etiqueta advertencia de seguridad"),
    ("Etiket Lityum Power", "Label Lithium Power", "Etiqueta Lithium Power"),
    ("Etiket On-Off", "Label On-Off", "Etiqueta On-Off"),
    ("Etiket Pozitif / Negatif", "Label positive / negative", "Etiqueta positivo / negativo"),
    ("Etiket Seti Kalite Kontrol", "Quality control label set", "Juego de etiquetas de control de calidad"),
    ("Koli", "Carton box", "Caja de cartón"),
    ("Strafor Levha", "EPS foam sheet", "Plancha de EPS"),
    ("UV Baskı", "UV print", "Impresión UV"),
    ("Ürün Etiketi", "Product label", "Etiqueta de producto"),
    ("BMS Ekranı", "BMS display", "Pantalla BMS"),
    ("BMS UDAN + PDU Seti", "BMS UDAN + PDU set", "Juego BMS UDAN + PDU"),
    ("BMU GCE HV (Kablaj Dahil Set)", "BMU GCE HV (set incl. wiring)", "BMU GCE HV (juego con cableado)"),
    ("Buton On-Off", "On-Off button", "Pulsador On-Off"),
    ("Buton Push", "Push button", "Pulsador"),
    ("Sigorta", "Fuse", "Fusible"),
    ("Wi-Fi Modülü", "Wi-Fi module", "Módulo Wi-Fi"),
    ("Şarj Aleti 24V 50A", "Charger 24V 50A", "Cargador 24V 50A"),
    ("Altıköşe Başlı İnox A2", "hex head, stainless A2", "cabeza hexagonal, inox A2"),
    ("Altıköşe Başlı Krom", "hex head, chrome", "cabeza hexagonal, cromado"),
    ("Altıköşe Başlı (AKB)", "hex head", "cabeza hexagonal"),
    ("Havşa Başlı İmbus", "countersunk hex socket", "avellanado allen"),
    ("Flanşlı Bombe Başlı Torx", "flanged button head Torx", "cabeza redonda con brida Torx"),
    ("Bombe Başlı Torx", "button head Torx", "cabeza redonda Torx"),
    ("Havşa Başlı Torx", "countersunk Torx", "avellanado Torx"),
    ("Yıldız Silindir Başlı (YSB)", "cheese head Phillips", "cabeza cilíndrica Phillips"),
    ("İmbus Yarım Diş", "hex socket, half thread", "allen, rosca parcial"),
    ("İmbus", "hex socket", "allen"),
    ("Cıvata", "Bolt", "Tornillo"),
    ("Pop Perçin", "Blind rivet", "Remache ciego"),
    ("Pul M6 Kalın (2 mm)", "Washer M6 thick (2 mm)", "Arandela M6 gruesa (2 mm)"),
    ("Pul M5", "Washer M5", "Arandela M5"),
    ("Rondela M10 Yaylı", "Spring washer M10", "Arandela de muelle M10"),
    ("Rondela M4 Tırtıklı", "Serrated washer M4", "Arandela dentada M4"),
    ("Somun M6 Flanşlı Fiberli", "Nut M6 flanged, nylon insert", "Tuerca M6 con brida, autoblocante"),
    ("Somun ve Pul Somun M8 Flanşlı Fiberli", "Nut M8 flanged, nylon insert", "Tuerca M8 con brida, autoblocante"),
    ("Somun ve Pul Somun M8", "Nut M8", "Tuerca M8"),
    ("Somun Perçin", "Rivet nut", "Tuerca remachable"),
    ("Yükseltme Somunu", "Standoff", "Separador roscado"),
    ("Spacer", "Spacer", "Separador"),
    ("Kablo Power (Şebeke) 3x1.5 mm²", "Mains power cable 3x1.5 mm²", "Cable de red 3x1,5 mm²"),
    ("Kablo Sense (Sinyal) 0.5 mm²", "Sense (signal) cable 0.5 mm²", "Cable de señal (sense) 0,5 mm²"),
    ("Kablo DT8 (Haberleşme)", "DT8 cable (communication)", "Cable DT8 (comunicación)"),
    ("Kablo SİAF Silikon", "SiAF silicone cable", "Cable de silicona SiAF"),
    ("Kablo Pabucu Bakır", "Copper cable lug", "Terminal de cobre"),
    ("Kablo Pabucu İzoleli", "Insulated cable lug", "Terminal aislado"),
    ("Kablo Pabucu İzolesiz 4 mm (Gwest)", "Non-insulated terminal 4 mm (Gwest)", "Terminal sin aislar 4 mm (Gwest)"),
    ("Kablo Rakoru", "Cable gland", "Prensaestopas"),
    ("Kablo Çorabı", "Braided sleeve", "Malla protectora"),
    ("Kablo", "Cable", "Cable"),
    ("LFP Prizmatik Hücre", "LFP prismatic cell", "Celda prismática LFP"),
    ("Destek Parçası PETG (3D Baskı)", "Support part PETG (3D printed)", "Pieza de soporte PETG (impresión 3D)"),
    ("Kasa Forklift 80V 304Ah Ağırlıklı (Tek Parça, 650 kg)", "Enclosure forklift 80V 304Ah, ballasted (one piece, 650 kg)", "Carcasa carretilla 80V 304Ah, con lastre (una pieza, 650 kg)"),
    ("Kasa Manlift 24V 304Ah (Ağırlıksız)", "Enclosure general purpose 24V 304Ah (no ballast)", "Carcasa uso general 24V 304Ah (sin lastre)"),
    ("Kasa Manlift", "Enclosure general purpose", "Carcasa uso general"),
    ("Kasa Parçası REMA DIN 320 Kapağı (Forklift)", "REMA DIN 320 cover (forklift)", "Tapa REMA DIN 320 (carretilla)"),
    ("Kasa Parçası REMA DIN 320 Tutucu (Forklift)", "REMA DIN 320 holder (forklift)", "Soporte REMA DIN 320 (carretilla)"),
    ("Kasa", "Enclosure", "Carcasa"),
    ("Kulp Katlanabilir Uzun", "Handle, folding, long", "Asa plegable larga"),
    ("Kulp Krom", "Handle, chrome", "Asa cromada"),
    ("Kulp Kısa Katlanır", "Handle, folding, short", "Asa plegable corta"),
    ("Kulp Plastik Gömme", "Handle, recessed plastic", "Asa empotrada de plástico"),
    ("Kutu Seti Transpalet 24V (Şarj Aletli)", "Enclosure set pallet truck 24V (with charger)", "Juego de carcasa transpaleta 24V (con cargador)"),
    ("Kutu Seti Forklift", "Enclosure set forklift", "Juego de carcasa carretilla"),
    ("Kutu Seti", "Enclosure set", "Juego de carcasa"),
    ("Mapa", "Eye bolt", "Cáncamo"),
    ("REMA Yuvası Metal", "REMA housing, metal", "Alojamiento REMA metálico"),
    ("REMA Haberleşme Pin Seti (Dişi + Erkek)", "REMA communication pin set (female + male)", "Juego de pines de comunicación REMA (hembra + macho)"),
    ("Konnektör Mike 8'li", "Connector Mike 8-pin", "Conector Mike 8 pines"),
    ("Konnektör Weipu IP68 LV 5 Pin – Soket", "Connector Weipu IP68 LV 5-pin – socket", "Conector Weipu IP68 LV 5 pines – zócalo"),
    ("Konnektör", "Connector", "Conector"),
    ("Soket Power – On-Off Butonlu", "Power socket with On-Off switch", "Zócalo de red con interruptor On-Off"),
    ("Makaron", "Heat-shrink tube", "Tubo termorretráctil"),
    ("CCS Hücre Bağlantı Sistemi", "CCS cell contacting system", "Sistema de conexión de celdas CCS"),
    ("EVA İzolasyon Hücre Arası", "EVA inter-cell insulation", "Aislamiento EVA entre celdas"),
    ("End Plate", "End plate", "Placa final"),
    ("Modül Çemberi DPP Mavi", "Module strap DPP blue", "Fleje de módulo DPP azul"),
    ("Modül", "module", "módulo"),
    ("FR4 Epoksi Levha", "FR4 epoxy sheet", "Placa epoxi FR4"),
    ("Kırmızı", "red", "rojo"), ("Siyah", "black", "negro"), ("Turuncu", "orange", "naranja"),
    ("Dişi", "female", "hembra"), ("Erkek", "male", "macho"),
    ("Ekranı", "display", "pantalla"),
]


def malzeme(ad):
    en, es = ad, ad
    for tr, e, s in KELIME:
        if tr in en: en = en.replace(tr, e)
        if tr in es: es = es.replace(tr, s)
    en, es = re.sub(r"\s+", " ", en).strip(), re.sub(r"\s+", " ", es).strip()
    es = re.sub(r"(\d)\.(\d)", r"\1,\2", es)
    return {"en": en, "es": es}


if __name__ == "__main__":
    P = json.load(open(f"{R}/spek.json", encoding="utf-8"))
    for k, sp in P.items():
        if sp.get("spec_en"): sp["spec_es"] = es_spec(sp["spec_en"])
        if sp.get("olcu_not"): sp["olcu_not_es"] = NOT_ES.get(sp["olcu_not"], sp.get("olcu_not_en", ""))
        if sp.get("olcu"): sp["olcu_es"] = sp["olcu"]
        if sp.get("olcu_eks_en"): sp["olcu_eks_es"] = sp["olcu_eks_en"].replace("W", "A").replace("D ×", "P ×")
    json.dump(P, open(f"{R}/spek.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ad = set()
    import glob
    for f in glob.glob(f"{R}/recete/*.json"):
        for u in json.load(open(f, encoding="utf-8"))["urunler"]:
            for s in u["satirlar"]: ad.add(s["ad"])
    C = {"grup": {k: {"en": v[0], "es": v[1]} for k, v in GRUP.items()}, "malzeme": {a: malzeme(a) for a in sorted(ad)}}
    json.dump(C, open(f"{R}/ceviri.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kalan = [a for a, v in C["malzeme"].items() if re.search(r"[ğışçöüİĞŞÇÖÜ]", v["en"] + v["es"])]
    print(len(C["malzeme"]), "malzeme; Türkçe karakter kalan:", kalan)
