"""Cataless teknik broşürleri (TR / EN / ES) — 2 sayfa A4 PDF.
Kullanım: python3 scripts/brosur_uret.py [aile ...]
Çıktı: assets/brosur/<aile>_<dil>.pdf   (Google Chrome headless ile basılır)
Bayi markalı sürüm: MARKA=vt python3 scripts/brosur_uret.py → üstte bayinin logosu, altta Cataless; çıktı assets/vt/brosur/
Kaynak görseller: scripts/brosur_kaynak/ (fotoğraf, logo, sertifika küçük resimleri) ve assets/urun/ (3D görünüşler)."""
import os, sys, shutil, subprocess, html, tempfile

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KAY = os.path.join(KOK, "scripts", "brosur_kaynak")
URUN = os.path.join(KOK, "assets", "urun")
# MARKA: bayi kısa adı → (üst satır, dosya başlığı). Logo: assets/<marka>/logo.png (beyaz zeminli)
MARKALAR = {"vt": ("VT INDUSTRIAL SOLUTION S.L.", "VT Industrial")}
MARKA = os.environ.get("MARKA", "")
UST_SATIR, BASLIK = MARKALAR[MARKA] if MARKA else ("CATALESS ENERGY STORAGE SYSTEMS", "Cataless")
LOGO1 = os.path.join(KOK, "assets", MARKA, "logo.png") if MARKA else os.path.join(KAY, "logo_beyaz_t.png")
LOGO2 = LOGO1 if MARKA else os.path.join(KAY, "logo_renkli.png")
CIKTI = os.path.join(KOK, "assets", MARKA, "brosur") if MARKA else os.path.join(KOK, "assets", "brosur")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if not os.path.exists(CHROME): CHROME = shutil.which("google-chrome") or shutil.which("chromium") or CHROME
DILLER = ("tr", "en", "es")


def L(tr, en=None, es=None):
    return {"tr": tr, "en": en if en is not None else tr, "es": es if es is not None else tr}


def t(v, d):
    return v[d] if isinstance(v, dict) else v


def num(s, d):
    if isinstance(s, dict): return s[d]
    """Türkçe sayı yazımı (1.028,5) -> EN (1,028.5); ES Türkçe ile aynı."""
    if d != "en": return s
    import re
    return re.sub(r"\d[\d.,]*\d", lambda m: m.group(0).translate(str.maketrans(",.", ".,")), s)


e = html.escape

# ---------------- ortak metinler ----------------
O = {
    "garanti": L("YIL GARANTİ", "YEAR WARRANTY", "AÑOS DE GARANTÍA"),
    "lityum": L("LİTYUM AKÜ", "LITHIUM BATTERY", "BATERÍA DE LITIO"),
    "gam": (L("ÜRÜN", "PRODUCT", "GAMA DE"), L("GAMI", "RANGE", "PRODUCTOS")),
    "ortak": (L("ORTAK", "COMMON", "DATOS"), L("TEKNİK ÖZELLİKLER", "TECHNICAL DATA", "TÉCNICOS COMUNES")),
    "olcu": (L("ÖLÇÜ ve", "DIMENSIONS &", "DIMENSIONES Y"), L("AĞIRLIK", "WEIGHT", "PESO")),
    "model": L("MODEL", "MODEL", "MODELO"),
    "dis_olcu": L("Dış ölçü U × G × Y (mm)", "Overall size L × W × H (mm)", "Medidas L × A × H (mm)"),
    "agirlik": L("Ağırlık", "Weight", "Peso"),
    "talep": L("teklifte", "on request", "bajo consulta"),
    "olcu_not": L("Ölçüler teknik resimden alınmıştır; ölçüsü belirtilmeyen modellerin teknik resmi teklif aşamasında paylaşılır.",
                  "Dimensions are taken from the technical drawings; drawings of models without listed dimensions are shared with the quotation.",
                  "Medidas tomadas de los planos técnicos; los planos de los modelos sin medidas se facilitan con la oferta."),
    "banner": L("<b>Türkiye'de istif makinaları lityum aküsünde</b> <em>CE, IEC 62133-1, IEC 62619 ve UN 38.3 belgelerinin tamamına sahip tek marka.</em>",
                "<b>The only brand in Türkiye holding</b> <em>CE, IEC 62133-1, IEC 62619 and UN 38.3 certification</em> <b>for material-handling lithium batteries.</b>",
                "<b>La única marca de Turquía con certificación</b> <em>CE, IEC 62133-1, IEC 62619 y UN 38.3</em> <b>en baterías de litio para equipos de manutención.</b>"),
    "sertifika": (L("SERTİFİKA ve", "CERTIFICATES &", "CERTIFICADOS Y"), L("STANDARTLAR", "STANDARDS", "NORMAS")),
    "cert_lbl": (L("CE Onayı", "CE approval", "Aprobación CE"), L("UN 38.3 Onayı", "UN 38.3 approval", "Aprobación UN 38.3"), L("Hücre MSDS", "Cell MSDS", "MSDS de celda")),
    "cert_txt": L("PTC Technical Inspection and Certification · 24.09.2026 · CE onayı no 2026-PTC-7155, UN 38.3 onayı no 2026-PTCBULGARIA-0011. Onay dayanağı: TS EN 62133-1, EN IEC 62619:2022, EN 61000-6-1, EN 61000-6-3. Belgelerin tam metni talep üzerine gönderilir.",
                  "PTC Technical Inspection and Certification · 24.09.2026 · CE approval no. 2026-PTC-7155, UN 38.3 approval no. 2026-PTCBULGARIA-0011. Basis: TS EN 62133-1, EN IEC 62619:2022, EN 61000-6-1, EN 61000-6-3. Full certificates available on request.",
                  "PTC Technical Inspection and Certification · 24.09.2026 · aprobación CE n.º 2026-PTC-7155, aprobación UN 38.3 n.º 2026-PTCBULGARIA-0011. Base: TS EN 62133-1, EN IEC 62619:2022, EN 61000-6-1, EN 61000-6-3. Certificados completos disponibles bajo petición."),
    "merkez": L("MERKEZ", "HEADQUARTERS", "SEDE CENTRAL"), "fabrika": L("FABRİKA", "FACTORY", "FÁBRICA"), "iletisim": L("İLETİŞİM", "CONTACT", "CONTACTO"),
    "tel": L("Tel : (0322) 999 04 14", "Tel : +90 322 999 04 14", "Tel. : +90 322 999 04 14"),
    "eposta": L("E-posta", "E-mail", "E-mail"),
    "brosur": L("Teknik Broşürü", "Technical Brochure", "Folleto Técnico"),
    "uyum": L("Uyumluluk", "Compatibility", "Compatibilidad"),
    "maxsarj": L("Max. şarj akımı", "Max. charge current", "Corriente máx. de carga"),
    "sarjsure": L("Şarj süresi", "Charging time", "Tiempo de carga"),
    "sarj_cihazi": L("ŞARJ CİHAZI", "CHARGER", "CARGADOR"),
    "secim": L("SEÇİM KRİTERİ", "SELECTION GUIDE", "CRITERIO DE SELECCIÓN"),
    "saat": L("saat", "h", "h"),
}
ADRES = {"merkez": ["Güzelevler Mah. Mobilyacılar Sitesi", "2046 Sk. No: 51", "Yüreğir – ADANA / TÜRKİYE"],
         "fabrika": ["Acıdere OSB, Baklalı Cad. No: 17", "Hacı Sabancı OSB", "01410 Sarıçam – ADANA / TÜRKİYE"]}

# ortak özellik satırları
R = {
    "kimya": (L("Hücre kimyası", "Cell chemistry", "Química de celda"), "LiFePO4 (LFP)"),
    "kullan": (L("Kullanılabilir kapasite", "Usable capacity", "Capacidad utilizable"), L("> %90", "> 90%", "> 90 %")),
    "verim": (L("Çevrim verimi", "Round-trip efficiency", "Eficiencia de ciclo"), L("> %95", "> 95%", "> 95 %")),
    "self": (L("Self deşarj", "Self-discharge", "Autodescarga"), L("< %3 / ay", "< 3% / month", "< 3 % / mes")),
    "termal": (L("Termal yönetim", "Thermal management", "Gestión térmica"), L("Pasif termal yönetim sistemi", "Passive thermal management system", "Sistema pasivo de gestión térmica")),
    "can": (L("Haberleşme", "Communication", "Comunicación"), "CAN Bus / RS485"),
    "ip54": (L("Koruma sınıfı", "Protection class", "Grado de protección"), "IP54"),
    "din": (L("Kazan standardı", "Tray standard", "Estándar de cofre"), L("DIN normu — tak-çalıştır", "DIN standard — plug & play", "Norma DIN — plug & play")),
    "t_sarj": (L("Çalışma sıcaklığı — şarj", "Operating temp. — charge", "Temp. de trabajo — carga"), "0 … +45 °C"),
    "t_desarj": (L("Çalışma sıcaklığı — deşarj", "Operating temp. — discharge", "Temp. de trabajo — descarga"), "−20 … +55 °C"),
    "omur": (L("Tasarım ömrü", "Design life", "Vida de diseño"), L("15 – 18 yıl", "15 – 18 years", "15 – 18 años")),
    "garanti": (L("Garanti", "Warranty", "Garantía"), L("7 yıl", "7 years", "7 años")),
}
GUVENLIK = [L("Kısa devre koruması", "Short-circuit protection", "Protección contra cortocircuito"),
            L("Aşırı / düşük sıcaklık koruması", "Over / under-temperature protection", "Protección contra sobre / baja temperatura"),
            L("Düşük / yüksek voltaj koruması", "Under / over-voltage protection", "Protección contra baja / sobretensión"),
            L("Şarj / deşarj aşırı akım koruması", "Charge / discharge over-current protection", "Protección contra sobrecorriente de carga / descarga"),
            L("Derin deşarj koruması", "Deep-discharge protection", "Protección contra descarga profunda"),
            L("Hücre dengeleme (balanslama)", "Cell balancing", "Equilibrado de celdas")]
BMS_FL = [L("500 A sürekli şarj / deşarj akımı", "500 A continuous charge / discharge current", "500 A de corriente continua de carga / descarga"),
          L("Çift kontaktörlü güç kesme (ana hat + şarj hattı)", "Dual-contactor power disconnect (main + charge line)", "Desconexión con doble contactor (línea principal + carga)"),
          L("Ön-şarj (pre-charge) devresi — ark ve yapışma korumalı", "Pre-charge circuit — arc and contact-welding protection", "Circuito de precarga — protección contra arco y soldadura de contactos"),
          L("Uyarlanabilir dokunmatik renkli ekran", "Adaptive colour touchscreen", "Pantalla táctil a color adaptable"),
          L("Hücre bazında gerilim ve sıcaklık izleme", "Cell-level voltage and temperature monitoring", "Supervisión de tensión y temperatura por celda"),
          L("CAN 2.0B haberleşme (CANopen · SAE J1939)", "CAN 2.0B communication (CANopen · SAE J1939)", "Comunicación CAN 2.0B (CANopen · SAE J1939)"),
          L("SOC / SOH ve kalan çalışma süresi hesabı", "SOC / SOH and remaining run-time calculation", "Cálculo de SOC / SOH y autonomía restante"),
          L("İzolasyon direnci ve kontaktör teşhisi", "Insulation resistance and contactor diagnostics", "Diagnóstico de resistencia de aislamiento y contactores"),
          L("Olay ve arıza kaydı (event log)", "Event and fault log", "Registro de eventos y fallos")]
STAT_FL = [("15–18", L("YIL", "YRS", "AÑOS"), L("Beklenen tasarım ömrü", "Expected design life", "Vida de diseño esperada")),
           (">4.000", "", L("%80 kapasiteye kadar tam çevrim", "Full cycles to 80% capacity", "Ciclos completos hasta 80 % de capacidad")),
           (">6.000", "", L("Kullanım ömrü boyunca tam çevrim", "Full cycles over service life", "Ciclos completos en la vida útil")),
           ("7", L("YIL", "YRS", "AÑOS"), L("Standart garanti süresi", "Standard warranty", "Garantía estándar"))]
SEC_YOGUN = L("İki vardiyaya kadar YOĞUN ve üç vardiyaya kadar olan uygulamalar için idealdir.",
              "Ideal for HEAVY duty up to two shifts and applications of up to three shifts.",
              "Ideal para uso INTENSIVO hasta dos turnos y aplicaciones de hasta tres turnos.")
SEC_SIDDET = L("Üç vardiya ŞİDDETLİ YOĞUN çalışılan; soğuk hava (−20 °C) ve sıcak ortam hızlı şarj uygulamaları için idealdir.",
               "Ideal for EXTREME three-shift duty, cold stores (−20 °C) and fast charging in hot environments.",
               "Ideal para servicio MUY INTENSIVO a tres turnos, cámaras frigoríficas (−20 °C) y carga rápida en ambientes cálidos.")
NOT_FL = [L("Kazan ölçüleri ve ağırlıkları DIN normuna uygundur; denge ağırlığı forklift üreticisinin gerektirdiği değere göre ayarlanır. Şarj süreleri %0 → %90 aralığı içindir.",
            "Tray dimensions and weights comply with DIN; counterweight is adjusted to the value required by the truck manufacturer. Charging times are for 0 → 90%.",
            "Medidas y pesos del cofre según norma DIN; el contrapeso se ajusta al valor exigido por el fabricante de la carretilla. Tiempos de carga para 0 → 90 %."),
          L("Farklı kapasite, gerilim ve ölçü seçenekleri için satış temsilcimizden bilgi alınız.",
            "Contact our sales team for other capacity, voltage and size options.",
            "Consulte a nuestro equipo comercial para otras capacidades, tensiones y medidas.")]

UYUM_BAS = (L("TRAKSİYONER KURŞUN ASİT AKÜ (DIN)", "TRACTION LEAD-ACID BATTERY (DIN)", "BATERÍA PLOMO-ÁCIDO DE TRACCIÓN (DIN)"),
            L("CATALESS LİTYUM AKÜ", "CATALESS LITHIUM BATTERY", "BATERÍA DE LITIO CATALESS"),
            [L("KAPASİTE", "CAPACITY", "CAPACIDAD"), L("BOY", "LENGTH", "LARGO"), L("EN", "WIDTH", "ANCHO"), L("YÜKSEKLİK", "HEIGHT", "ALTO")])
UYUM_T = (L("KURŞUN ASİT", "LEAD-ACID", "COMPATIBILIDAD"), L("UYUMLULUK TABLOSU", "COMPATIBILITY TABLE", "CON PLOMO-ÁCIDO"))
RANGE_COLS = [L("MODEL", "MODEL", "MODELO"), L("KAPASİTE", "CAPACITY", "CAPACIDAD"), L("ENERJİ", "ENERGY", "ENERGÍA"), L("NOMİNAL", "NOMINAL", "NOMINAL"), L("ÇALIŞMA ARALIĞI", "OPERATING RANGE", "RANGO DE TRABAJO")]

# ---------------- aileler ----------------
F = {}

F["forklift48"] = dict(
    baslik=L("48V FORKLİFT", "48V FORKLIFT", "CARRETILLA 48V"), kisa=L("48V Forklift", "48V Forklift", "Carretilla 48V"),
    alt=L("LiFePO4 · 51,2 V (16S) · 420 Ah / 608 Ah · DIN normu kazan · Entegre BMS", "LiFePO4 · 51.2 V (16S) · 420 Ah / 608 Ah · DIN-standard tray · Integrated BMS",
          "LiFePO4 · 51,2 V (16S) · 420 Ah / 608 Ah · Cofre norma DIN · BMS integrado"),
    rozet=("7", O["garanti"]), banner=True, foto="foto_48V_Forklift.jpg",
    foto_alt=L("48V serisi forklift lityum aküsü<br>DIN kazan · 4 köşe kaldırma halkası · 4,2\" TFT", "48V series forklift lithium battery<br>DIN tray · 4 corner lifting eyes · 4.2\" TFT",
               "Batería de litio serie 48V para carretilla<br>Cofre DIN · 4 cáncamos de elevación · TFT 4,2\""),
    range_cols=RANGE_COLS,
    range=[["CL48FL420", "420 Ah", "21,5 kWh", "51,2 V", "42 – 57,6 V"], ["CL48FL608", "608 Ah", "31,1 kWh", "51,2 V", "42 – 57,6 V"]],
    olcu_gorsel="f48420.jpg",
    olculer=[["CL48FL420", "830 × 630 × 593,5", "920 kg"], ["CL48FL608", "830 × 740 × 593,5", "1.200 kg"]],
    olcu_ek=L("Ölçüler kaldırma halkaları hariçtir.", "Dimensions exclude lifting eyes.", "Medidas sin cáncamos de elevación."),
    ozellik=[R["kimya"], (L("Hücre dizilimi", "Cell configuration", "Configuración"), "16S"), (L("Hücre", "Cell", "Celda"), L("EVE prizmatik LiFePO4", "EVE prismatic LiFePO4", "EVE prismática LiFePO4")),
             R["kullan"], R["verim"], R["self"], R["termal"], R["can"],
             (L("Gösterge", "Display", "Indicador"), L("Uyarlanabilir dokunmatik renkli ekran", "Adaptive colour touchscreen", "Pantalla táctil a color adaptable")),
             (L("BMS sürekli akım", "BMS continuous current", "Corriente continua BMS"), "500 A"), R["ip54"], R["din"], R["t_sarj"], R["t_desarj"], R["omur"], R["garanti"]],
    stat=STAT_FL,
    uyum=dict(modeller=["CL48FL420", "CL48FL608"], ah=["420 Ah", "608 Ah"], satir=[
        ("375", "827", "411", "627", 0, 0), ("420", "977", "598", "495", 1, 0), ("465", "832", "413", "784", 1, 0), ("465", "970", "529", "575", 1, 0),
        ("465", "1032", "350", "784", 1, 0), ("480", "925", "770", "505", 1, 1), ("480", "970", "710", "465", 1, 0), ("500", "827", "519", "627", 1, 0),
        ("500", "970", "529", "575", 1, 0), ("560", "1030", "775", "495", 1, 1), ("620", "1220", "352", "784", 1, 1), ("625", "1027", "527", "627", 1, 1),
        ("625", "827", "627", "627", 1, 0), ("640", "980", "845", "465", 1, 1), ("700", "831", "631", "784", 1, 1), ("750", "827", "735", "627", 1, 1),
        ("775", "831", "631", "784", 1, 1), ("775", "1220", "424", "784", 1, 1)]),
    sarj=[dict(ad="CLC48-200", uyum=[1, 1], akim=["200 A", "300 A"], sure=["~ 1,5", "~ 2,5"])],
    secim=[("420 Ah", SEC_YOGUN), ("608 Ah", SEC_SIDDET)],
    kartlar=[("navy", L("BATARYA YÖNETİM SİSTEMİ — CATALESS BMS", "BATTERY MANAGEMENT SYSTEM — CATALESS BMS", "SISTEMA DE GESTIÓN DE BATERÍA — CATALESS BMS"), BMS_FL, "o"),
             ("orange", L("GÜVENLİK TERTİBATI", "SAFETY FEATURES", "DISPOSITIVOS DE SEGURIDAD"), GUVENLIK, "n")],
    sertifika=True, notlar=NOT_FL)

F["forklift80"] = dict(F["forklift48"],
    baslik=L("80V AĞIR HİZMET FORKLİFT", "80V HEAVY-DUTY FORKLIFT", "CARRETILLA 80V SERVICIO PESADO"), kisa=L("80V Ağır Hizmet Forklift", "80V Heavy-Duty Forklift", "Carretilla 80V servicio pesado"),
    alt=L("LiFePO4 · 80,0 V (25S) · 420 Ah / 608 Ah · DIN normu kazan · Entegre BMS", "LiFePO4 · 80.0 V (25S) · 420 Ah / 608 Ah · DIN-standard tray · Integrated BMS",
          "LiFePO4 · 80,0 V (25S) · 420 Ah / 608 Ah · Cofre norma DIN · BMS integrado"),
    foto="foto_80V_Forklift.jpg",
    foto_alt=L("80V serisi forklift lityum aküsü<br>DIN kazan · 4 köşe kaldırma halkası · 4,2\" TFT", "80V series forklift lithium battery<br>DIN tray · 4 corner lifting eyes · 4.2\" TFT",
               "Batería de litio serie 80V para carretilla<br>Cofre DIN · 4 cáncamos de elevación · TFT 4,2\""),
    range=[["CL80FL420", "420 Ah", "33,6 kWh", "80,0 V", "65,6 – 90,0 V"], ["CL80FL608", "608 Ah", "48,7 kWh", "80,0 V", "65,6 – 90,0 V"]],
    olcu_gorsel="f80420.jpg",
    olculer=[["CL80FL420", "1.028 × 711 × 592", "1.200 kg"], ["CL80FL608", None, None]],
    ozellik=[R["kimya"], (L("Hücre dizilimi", "Cell configuration", "Configuración"), "25S")] + F["forklift48"]["ozellik"][2:],
    uyum=dict(modeller=["CL80FL420", "CL80FL608"], ah=["420 Ah", "608 Ah"], satir=[
        ("465", "1025", "564", "784", 1, 0), ("500", "1023", "705", "627", 1, 0), ("620", "1025", "708", "784", 1, 1), ("625", "1023", "849", "627", 1, 1),
        ("750", "1023", "995", "627", 1, 1), ("775", "1025", "851", "784", 1, 1), ("840", "1025", "995", "784", 1, 1), ("930", "1025", "995", "784", 1, 1),
        ("1240", "1164", "1109", "845", 1, 1)]),
    sarj=[dict(ad="CLC80-200", uyum=[1, 1], akim=["200 A", "300 A"], sure=["~ 2", "~ 3"])])

F["transpalet24"] = dict(
    baslik=L("24V İSTİF ve TRANSPALET", "24V STACKER & PALLET TRUCK", "APILADOR Y TRANSPALETA 24V"), kisa=L("24V İstif ve Transpalet", "24V Stacker & Pallet Truck", "Apilador y transpaleta 24V"),
    alt=L("LiFePO4 · 25,6 V · 105 Ah / 210 Ah · DIN normu kazan · Entegre BMS", "LiFePO4 · 25.6 V · 105 Ah / 210 Ah · DIN-standard tray · Integrated BMS", "LiFePO4 · 25,6 V · 105 Ah / 210 Ah · Cofre norma DIN · BMS integrado"),
    rozet=("7", O["garanti"]), banner=True, foto="foto_24V_Istif_Transpalet.jpg",
    foto_alt=L("CL24 serisi kartuş tipi lityum akü<br>Taşıma kolu · LCD gösterge · DIN kazan", "CL24 series cartridge-type lithium battery<br>Carry handle · LCD gauge · DIN tray",
               "Batería de litio tipo cartucho serie CL24<br>Asa de transporte · indicador LCD · cofre DIN"),
    range_cols=RANGE_COLS,
    range=[["CL24TR105", "105 Ah", "2,7 kWh", "25,6 V", "21 – 28,8 V"], ["CL24TR210", "210 Ah", "5,4 kWh", "25,6 V", "21 – 28,8 V"]],
    olcu_gorsel="tp.jpg",
    olculer=[["CL24TR105", "620 × 147 × 534,6", None], ["CL24TR210", "620 × 147 × 534,6", None]],
    olcu_ek=L("Yükseklik konnektör ve kulplar dahildir; gövde yüksekliği 502 mm.", "Height incl. connector and handles; body height 502 mm.", "Altura incl. conector y asas; altura del cuerpo 502 mm."),
    ozellik=[R["kimya"], (L("Hücre", "Cell", "Celda"), "EVE LF105 — 3,2 V / 105 Ah / 336 Wh"), (L("Nominal gerilim", "Nominal voltage", "Tensión nominal"), L("25,6 V (24 V sınıfı)", "25.6 V (24 V class)", "25,6 V (clase 24 V)")),
             R["kullan"], R["verim"], R["self"], R["termal"], R["can"],
             (L("Gösterge", "Display", "Indicador"), L("LCD kapasite göstergesi (standart)", "LCD state-of-charge gauge (standard)", "Indicador LCD de carga (estándar)")),
             R["ip54"], R["din"], R["t_sarj"], R["t_desarj"], R["omur"], R["garanti"]],
    stat=STAT_FL,
    uyum=dict(modeller=["CL24TR105", "CL24TR210"], ah=["105 Ah", "210 Ah"], satir=[
        ("155", "650", "145", "590", 1, 1), ("180", "621", "209", "537", 1, 1), ("195", "647", "147", "687", 1, 1), ("195", "763", "169", "670", 1, 1),
        ("230", "645", "196", "570", 1, 1), ("240", "827", "216", "462", 1, 1), ("250", "621", "209", "627", 1, 1), ("270", "621", "281", "537", 0, 1),
        ("345", "621", "281", "627", 0, 1), ("375", "621", "281", "627", 0, 1)]),
    sarj=[dict(ad="CLC24-30", uyum=[1, 1], akim=["30 A", "30 A"], sure=["~ 3,5", "~ 7"]),
          dict(ad="CLC24-50", uyum=[1, 1], akim=["50 A", "60 A"], sure=["~ 2", "~ 3,5"]),
          dict(ad="CLC24-100", uyum=[0, 1], akim=["—", "95 A"], sure=["—", "~ 2"])],
    secim=[("105 Ah", L("Tek vardiya ve orta yoğunluklu transpalet / istifleyici uygulamaları için idealdir.", "Ideal for single-shift, medium-duty pallet truck / stacker applications.",
                        "Ideal para transpaletas / apiladores a un turno y uso medio.")),
           ("210 Ah", L("İki vardiyaya kadar yoğun çalışan, ara şarj imkânı sınırlı uygulamalar için idealdir.", "Ideal for heavy use up to two shifts with limited opportunity charging.",
                        "Ideal para uso intensivo hasta dos turnos con pocas posibilidades de carga intermedia."))],
    kartlar=[("navy", L("AKILLI ÖZELLİKLER", "SMART FEATURES", "FUNCIONES INTELIGENTES"),
              [L("LCD kapasite göstergesi", "LCD state-of-charge gauge", "Indicador LCD de carga"), L("Sesli ve görsel uyarı sistemi", "Audible and visual warning system", "Sistema de aviso acústico y visual"),
               L("CAN Bus / RS485 haberleşme", "CAN Bus / RS485 communication", "Comunicación CAN Bus / RS485"), L("PC üzerinden durum izleme ve kayıt", "Status monitoring and logging via PC", "Supervisión y registro vía PC"),
               L("Tak–çalıştır kazan tasarımı", "Plug & play tray design", "Diseño de cofre plug & play"), L("Uzaktan izleme altyapısına hazır", "Ready for remote monitoring", "Preparada para supervisión remota")], "o"),
             ("orange", L("GÜVENLİK TERTİBATI", "SAFETY FEATURES", "DISPOSITIVOS DE SEGURIDAD"),
              [L("Entegre batarya yönetim sistemi (BMS)", "Integrated battery management system (BMS)", "Sistema de gestión de batería (BMS) integrado")] + GUVENLIK, "n")],
    sertifika=True,
    notlar=[L("Kartuş serisi Cataless lityum akülerde LCD kapasite göstergesi ve kablo takımı standarttır. Kazan ölçüleri ve ağırlıkları DIN normuna uygundur; denge ağırlığı araç üreticisinin gerektirdiği değere göre ayarlanır.",
              "LCD gauge and cable set are standard on Cataless cartridge batteries. Tray dimensions and weights comply with DIN; counterweight is adjusted to the truck manufacturer's requirement.",
              "El indicador LCD y el juego de cables son estándar en las baterías cartucho Cataless. Medidas y pesos según DIN; el contrapeso se ajusta a lo exigido por el fabricante."),
            L("Şarj süreleri %0 → %90 aralığı içindir. Farklı kapasite, gerilim ve ölçü seçenekleri için bilgi alınız.", "Charging times are for 0 → 90%. Ask us for other capacity, voltage and size options.",
              "Tiempos de carga para 0 → 90 %. Consúltenos para otras capacidades, tensiones y medidas.")])

LISTE_GUV = [L("Entegre batarya yönetim sistemi (BMS)", "Integrated battery management system (BMS)", "Sistema de gestión de batería (BMS) integrado")] + GUVENLIK
F["temizlik"] = dict(
    baslik=L("TEMİZLİK MAKİNALARI", "CLEANING MACHINE", "BATERÍA PARA MÁQUINAS"), kisa=L("Temizlik Makinaları", "Cleaning Machines", "Máquinas de limpieza"),
    baslik2=L("LİTYUM AKÜ", "LITHIUM BATTERY", "DE LIMPIEZA"),
    alt=L("LiFePO4 · 24V (25,6 V) · 72 / 105 / 210 / 304 Ah · IP54 · 1C şarj–deşarj", "LiFePO4 · 24V (25.6 V) · 72 / 105 / 210 / 304 Ah · IP54 · 1C charge–discharge",
          "LiFePO4 · 24V (25,6 V) · 72 / 105 / 210 / 304 Ah · IP54 · carga–descarga 1C"),
    rozet=("7", O["garanti"]), banner=True, foto="foto_Temizlik_Makinalari.jpg",
    foto_alt=L("Tek gövde, dört kapasite seçeneği<br>IP54 çelik kasa · taşıma kolu · montaj ayağı", "One body, four capacity options<br>IP54 steel case · carry handle · mounting feet",
               "Un cuerpo, cuatro capacidades<br>Carcasa de acero IP54 · asa · patas de montaje"),
    range_cols=[L("MODEL", "MODEL", "MODELO"), L("KAPASİTE", "CAPACITY", "CAPACIDAD"), L("ENERJİ", "ENERGY", "ENERGÍA"), L("1C AKIM", "1C CURRENT", "CORRIENTE 1C"), L("HÜCRE", "CELL", "CELDA")],
    range=[["CL24GP072", "72 Ah", "1,8 kWh", "72 A", "CALB"], ["CL24GP105", "105 Ah", "2,7 kWh", "105 A", "EVE"], ["CL24GP210", "210 Ah", "5,4 kWh", "210 A", "EVE"], ["CL24GP304", "304 Ah", "7,8 kWh", "304 A", "EVE"]],
    olcu_gorsel="t17.jpg",
    olculer=[["CL24GP072", "308 × 200 × 195,6", None], ["CL24GP105", "504 × 180 × 253", None], ["CL24GP210", "500 × 320 × 253", None], ["CL24GP304", None, None]],
    olcu_ek=L("Ölçüler montaj ayakları, kulplar ve konnektörler dahildir.", "Dimensions incl. mounting feet, handles and connectors.", "Medidas incl. patas de montaje, asas y conectores."),
    ozellik=[R["kimya"], (L("Hücre dizilimi", "Cell configuration", "Configuración"), "8S"), (L("Nominal gerilim", "Nominal voltage", "Tensión nominal"), L("25,6 V (24 V sistem)", "25.6 V (24 V system)", "25,6 V (sistema 24 V)")),
             (L("Çalışma gerilim aralığı", "Operating voltage range", "Rango de tensión"), "22,4 – 29,2 V"), (L("Sürekli şarj / deşarj", "Continuous charge / discharge", "Carga / descarga continua"), "1C"),
             (L("Şarj süresi", "Charging time", "Tiempo de carga"), L("~ 1 saat (1C) · ~ 2 saat (0,5C)", "~ 1 h (1C) · ~ 2 h (0.5C)", "~ 1 h (1C) · ~ 2 h (0,5C)")), R["kullan"],
             (L("Batarya yönetim sistemi", "Battery management system", "Sistema de gestión"), L("Entegre BMS", "Integrated BMS", "BMS integrado")), R["can"],
             (L("Kritik voltaj ikazı / ekran", "Critical-voltage alarm / display", "Alarma de tensión crítica / pantalla"), L("Sesli + görsel · ekran çıkışı opsiyonel", "Audible + visual · display output optional", "Acústica + visual · salida de pantalla opcional")),
             (L("Koruma sınıfı / gövde", "Protection / housing", "Protección / carcasa"), L("IP54 · çelik, elektrostatik toz boyalı", "IP54 · steel, powder-coated", "IP54 · acero con pintura en polvo")),
             (L("Çalışma sıcaklığı (deşarj)", "Operating temp. (discharge)", "Temp. de trabajo (descarga)"), "−20 °C … +55 °C"), R["omur"], R["garanti"]],
    stat=[("IP54", "", L("Toza ve su sıçramasına karşı koruma", "Dust and splash protection", "Protección contra polvo y salpicaduras")),
          ("1C", "", L("Sürekli şarj / deşarj oranı", "Continuous charge / discharge rate", "Tasa continua de carga / descarga")),
          (">4.000", "", L("%80 kapasiteye kadar tam çevrim", "Full cycles to 80% capacity", "Ciclos completos hasta 80 % de capacidad")),
          ("7", L("YIL", "YRS", "AÑOS"), L("Standart garanti süresi", "Standard warranty", "Garantía estándar"))],
    kartlar=[("orange", L("UYGULAMA ALANLARI", "APPLICATIONS", "APLICACIONES"),
              [L("Zemin temizlik makinaları (scrubber / sweeper)", "Floor cleaning machines (scrubber / sweeper)", "Fregadoras y barredoras"),
               L("Otel, hastane ve kampüs araçları", "Hotel, hospital and campus vehicles", "Vehículos de hotel, hospital y campus"),
               L("Golf aracı / golf arabası", "Golf carts", "Carritos de golf"), L("Personel ve yük taşıma araçları", "Personnel and cargo carriers", "Vehículos de transporte de personal y carga"),
               L("Karavan ve kamp araçları", "Caravans and RVs", "Caravanas y autocaravanas"), L("Deniz araçları (servis ve yardımcı güç)", "Marine (service and auxiliary power)", "Náutica (servicio y energía auxiliar)"),
               L("Elektrikli çekici ve platformlar", "Electric tow tractors and platforms", "Tractores eléctricos y plataformas"),
               L("Transpalet, istifleyici ve depo araçları", "Pallet trucks, stackers and warehouse vehicles", "Transpaletas, apiladores y vehículos de almacén"),
               L("Otonom taşıma aracı (AGV)", "Automated guided vehicles (AGV)", "Vehículos de guiado automático (AGV)"), L("Solar ve off-grid yedekleme", "Solar and off-grid backup", "Respaldo solar y off-grid")], "o"),
             ("navy", L("AKILLI ÖZELLİKLER", "SMART FEATURES", "FUNCIONES INTELIGENTES"),
              [L("Sesli ve görsel kritik voltaj ikaz sistemi", "Audible and visual critical-voltage alarm", "Alarma acústica y visual de tensión crítica"), L("CAN Bus / RS485 haberleşme", "CAN Bus / RS485 communication", "Comunicación CAN Bus / RS485"),
               L("Harici ekran çıkışı (opsiyonel)", "External display output (optional)", "Salida para pantalla externa (opcional)"), L("SOC, gerilim, akım ve sıcaklık izleme", "SOC, voltage, current and temperature monitoring", "Supervisión de SOC, tensión, corriente y temperatura"),
               L("PC üzerinden durum izleme ve kayıt", "Status monitoring and logging via PC", "Supervisión y registro vía PC"), L("Uygulamaya özel yazılım çözümleri", "Application-specific software", "Software a medida de la aplicación"),
               L("Uzaktan izleme altyapısına hazır", "Ready for remote monitoring", "Preparada para supervisión remota")], "o"),
             ("navy", L("GÜVENLİK TERTİBATI", "SAFETY FEATURES", "DISPOSITIVOS DE SEGURIDAD"), LISTE_GUV, "n"),
             ("orange", L("STANDART DONANIM", "STANDARD EQUIPMENT", "EQUIPAMIENTO ESTÁNDAR"),
              [L("IP54 koruma sınıflı çelik kasa", "IP54 steel case", "Carcasa de acero IP54"), L("Çift taşıma kolu", "Two carry handles", "Dos asas de transporte"),
               L("Flanşlı montaj ayakları", "Flanged mounting feet", "Patas de montaje con brida"), L("Güç konnektörü ve ayrı şarj soketi", "Power connector and separate charge socket", "Conector de potencia y toma de carga independiente"),
               L("Açma / kapama anahtarı ve sigorta grubu", "On / off switch and fuse group", "Interruptor on / off y grupo de fusibles"), L("Haberleşme ve ekran çıkış portu", "Communication and display port", "Puerto de comunicación y pantalla"),
               L("Servis ve güvenlik etiketleri", "Service and safety labels", "Etiquetas de servicio y seguridad")], "n")],
    sertifika=True,
    notlar=[L("ÖZEL ÜRETİM — Farklı kapasite (Ah), gerilim ve kasa ölçülerinde üretilebilir; araç / sistem marka ve modeline göre ölçü alınarak projelendirilir. Şarj süreleri %0 → %90 aralığı içindir.",
              "CUSTOM BUILD — Available in other capacities (Ah), voltages and case sizes, engineered to the vehicle / system make and model. Charging times are for 0 → 90%.",
              "FABRICACIÓN A MEDIDA — Disponible en otras capacidades (Ah), tensiones y medidas de carcasa, según marca y modelo del vehículo / sistema. Tiempos de carga para 0 → 90 %.")])

F["manlift"] = dict(
    baslik=L("MANLİFT ve PLATFORM", "MANLIFT & AERIAL PLATFORM", "BATERÍA PARA PLATAFORMAS"), kisa=L("Manlift ve Platform", "Manlift & Aerial Platform", "Plataformas elevadoras"),
    baslik2=L("LİTYUM AKÜ", "LITHIUM BATTERY", "ELEVADORAS"),
    alt=L("LiFePO4 · 24V / 48V · 72 – 420 Ah · Eklemli ve makaslı platformlar · Entegre BMS", "LiFePO4 · 24V / 48V · 72 – 420 Ah · Articulated and scissor platforms · Integrated BMS",
          "LiFePO4 · 24V / 48V · 72 – 420 Ah · Plataformas articuladas y de tijera · BMS integrado"),
    rozet=("7", O["garanti"]), banner=False, foto="foto_Temizlik_Makinalari.jpg",
    foto_alt=L("T serisi çelik gövde<br>Taşıma kolu · montaj ayağı · LCD gösterge", "T-series steel body<br>Carry handle · mounting feet · LCD gauge", "Cuerpo de acero serie T<br>Asa · patas de montaje · indicador LCD"),
    range_cols=[L("MODEL", "MODEL", "MODELO"), L("GERİLİM", "VOLTAGE", "TENSIÓN"), L("KAPASİTE", "CAPACITY", "CAPACIDAD"), L("ENERJİ", "ENERGY", "ENERGÍA"), L("HÜCRE", "CELL", "CELDA")],
    range=[["CL24EM72-T15", "25,6 V", "72 Ah", "1,84 kWh", "CALB 72Ah"], ["CL24EM105-T16", "25,6 V", "105 Ah", "2,69 kWh", "EVE LF105"],
           ["CL24EM210-T17", "25,6 V", "210 Ah", "5,38 kWh", "EVE LF105"], ["CL24ML304", "25,6 V", "304 Ah", "7,78 kWh", "EVE LF304"],
           ["CL48EM105-T17", "51,2 V", "105 Ah", "5,38 kWh", "EVE LF105"], ["CL48EM210-T18", "51,2 V", "210 Ah", "10,75 kWh", "EVE LF105"],
           ["CL48ML315", "51,2 V", "315 Ah", "16,1 kWh", "EVE LF105"], ["CL48ML420", "51,2 V", "420 Ah", "21,5 kWh", "EVE LF105"]],
    olcu_gorsel="t18.jpg",
    olculer=[["CL24EM72-T15", "308 × 200 × 195,6", None], ["CL24EM105-T16", "504 × 180 × 253", None], ["CL24EM210-T17", "500 × 320 × 253", None], ["CL48EM105-T17", "500 × 320 × 253", None],
             ["CL48EM210-T18", "793,6 × 300 × 273", None], ["CL24ML304", None, None], ["CL48ML315", None, None], ["CL48ML420", None, None]],
    olcu_ek=O["olcu_not"],
    ozellik=[R["kimya"],
             (L("Nominal gerilim", "Nominal voltage", "Tensión nominal"), "25,6 V (8S) · 51,2 V (16S)"),
             (L("Şarj / kesme gerilimi", "Charge / cut-off voltage", "Tensión carga / corte"), "28,8 / 22,4 V · 57,6 / 44,8 V"),
             (L("Sürekli deşarj akımı", "Continuous discharge", "Descarga continua"), "40 – 300 A"),
             (L("Batarya yönetim sistemi", "Battery management system", "Sistema de gestión"), L("Dahili akıllı BMS", "Integrated smart BMS", "BMS inteligente integrado")),
             (L("Gösterge", "Display", "Indicador"), "JK LCD · UDAN"),
             (L("Haberleşme", "Communication", "Comunicación"), L("Bluetooth; CAN Bus / RS485 opsiyonel", "Bluetooth; CAN Bus / RS485 optional", "Bluetooth; CAN Bus / RS485 opcional")),
             (L("Güç konnektörü", "Power connector", "Conector de potencia"), "Bolt M6 120A · Bolt M10 · REMA DIN 320A"),
             (L("Çevrim ömrü", "Cycle life", "Vida en ciclos"), L("6.000 çevrim sonunda %80 kapasite", "6,000 cycles at 80% capacity", "6.000 ciclos con 80 % de capacidad")),
             R["garanti"]],
    stat=[("8", "", L("Model · 24V ve 48V", "Models · 24V and 48V", "Modelos · 24V y 48V")), ("6.000", "", L("Çevrim sonunda %80 kapasite", "Cycles to 80% capacity", "Ciclos hasta 80 % de capacidad")),
          ("15", L("YIL", "YRS", "AÑOS"), L("Ortalama kullanım ömrü", "Average service life", "Vida útil media")), ("7", L("YIL", "YRS", "AÑOS"), L("Standart garanti süresi", "Standard warranty", "Garantía estándar"))],
    model_tablo=dict(baslik=(L("MODEL", "MODEL", "DETALLE"), L("DETAYLARI", "DETAILS", "DE MODELOS")),
                     cols=[L("MODEL", "MODEL", "MODELO"), L("SÜREKLİ DEŞARJ", "CONT. DISCHARGE", "DESCARGA CONT."), L("KONNEKTÖR", "CONNECTOR", "CONECTOR"), L("GÖSTERGE", "DISPLAY", "INDICADOR")],
                     satir=[["CL24EM72-T15", "40 A", "Bolt M6 120A", "—"], ["CL24EM105-T16", "200 A", "Bolt M6 120A", "—"], ["CL24EM210-T17", "200 A", "Bolt M6 120A", "JK LCD"],
                            ["CL24ML304", "200 A", "Bolt M6 120A", "—"], ["CL48EM105-T17", "—", "Bolt M6 120A", "JK LCD"], ["CL48EM210-T18", "—", "Bolt M10", "—"],
                            ["CL48ML315", "300 A / 600 A*", "REMA DIN 320A", "UDAN"], ["CL48ML420", "300 A / 600 A*", "REMA DIN 320A", "UDAN"]],
                     not_=L("* 600 A tepe akımı, 3 sn. T serisi modellerde On/Off butonu pakete dahildir.", "* 600 A peak for 3 s. On/Off switch included with T-series models.",
                            "* 600 A de pico durante 3 s. Interruptor On/Off incluido en la serie T.")),
    kartlar=[("orange", L("UYGULAMA ALANLARI", "APPLICATIONS", "APLICACIONES"),
              [L("Eklemli personel yükseltme platformları (manlift)", "Articulated boom lifts (manlift)", "Plataformas articuladas (manlift)"),
               L("Makaslı platformlar", "Scissor lifts", "Plataformas de tijera"), L("Dikey direkli platformlar", "Vertical mast lifts", "Plataformas de mástil vertical"),
               L("Kurşun asit akülü platformların lityuma dönüşümü", "Lead-acid to lithium conversion of platforms", "Conversión de plataformas de plomo-ácido a litio")], "o"),
             ("navy", L("GÜVENLİK TERTİBATI", "SAFETY FEATURES", "DISPOSITIVOS DE SEGURIDAD"), LISTE_GUV, "n")],
    sertifika=False, olcu_s2=True,
    notlar=[L("Ölçüleri belirtilmeyen modellerin teknik resmi teklif aşamasında paylaşılır. Mevcut akü bölmesine göre özel ölçülendirme yapılabilir.",
              "Drawings of models without listed dimensions are shared with the quotation. Custom sizing to the existing battery compartment is available.",
              "Los planos de los modelos sin medidas se facilitan con la oferta. Posibilidad de dimensionado a medida del compartimento existente.")])

F["ess"] = dict(
    baslik=L("ENERJİ DEPOLAMA", "ENERGY STORAGE", "ALMACENAMIENTO"), kisa=L("Enerji Depolama (ESS)", "Energy Storage (ESS)", "Almacenamiento de energía (ESS)"),
    baslik2=L("SİSTEMLERİ", "SYSTEMS", "DE ENERGÍA"),
    alt=L("LiFePO4 · 51,2 V (16S) · 5,12 kWh rack modül · 15,6 kWh ünite · HV ve LV seçenekleri", "LiFePO4 · 51.2 V (16S) · 5.12 kWh rack module · 15.6 kWh unit · HV and LV options",
          "LiFePO4 · 51,2 V (16S) · módulo rack 5,12 kWh · unidad 15,6 kWh · opciones HV y LV"),
    rozet=("16S", L("LiFePO4", "LiFePO4", "LiFePO4")), banner=False, foto=None, foto_render="ess5.jpg",
    foto_alt=L("5 kWh rack tipi enerji depolama modülü<br>Ön kulplar · rack kulakları", "5 kWh rack-type energy storage module<br>Front handles · rack ears", "Módulo de almacenamiento tipo rack 5 kWh<br>Asas frontales · orejas de rack"),
    range_cols=[L("MODEL", "MODEL", "MODELO"), L("TİP", "TYPE", "TIPO"), L("KAPASİTE", "CAPACITY", "CAPACIDAD"), L("ENERJİ", "ENERGY", "ENERGÍA"), L("HÜCRE", "CELL", "CELDA")],
    range=[["CL48ES100-HV", "HV", "100 Ah", "5,12 kWh", "EVE LF100LA"], ["CL48ES100-LVP", "LV Pro", "100 Ah", "5,12 kWh", "EVE LF100LA"],
           ["CL48ES100-LVE", "LV Eco", "100 Ah", "5,12 kWh", "EVE LF100LA"], ["CL48ES304-LV", "LV", "304 Ah", "15,6 kWh", "EVE LF304"]],
    olcu_gorsel="ess5.jpg",
    olculer=[["CL48ES100-HV / LVP / LVE", "592,2 × 486,1 × 159,2", None], ["CL48ES304-LV", None, None]],
    olcu_ek=L("D × G × Y; ön kulplar ve rack kulakları dahil. Gövde 552,2 × 446,5 × 159,2 mm.", "D × W × H; incl. front handles and rack ears. Body 552.2 × 446.5 × 159.2 mm.",
              "P × A × H; incl. asas frontales y orejas de rack. Cuerpo 552,2 × 446,5 × 159,2 mm."),
    ozellik=[R["kimya"], (L("Hücre dizilimi", "Cell configuration", "Configuración"), "16S"), (L("Nominal gerilim", "Nominal voltage", "Tensión nominal"), "51,2 V"),
             (L("Maks. şarj gerilimi", "Max. charge voltage", "Tensión máx. de carga"), "57,6 V"), (L("Min. deşarj gerilimi", "Min. discharge voltage", "Tensión mín. de descarga"), "44,8 V"),
             (L("Sürekli deşarj akımı", "Continuous discharge current", "Descarga continua"), L("100 A (5 kWh LV) · 200 A (15 kWh)", "100 A (5 kWh LV) · 200 A (15 kWh)", "100 A (5 kWh LV) · 200 A (15 kWh)")),
             (L("HV kullanım", "HV use", "Uso HV"), L("Seri bağlanarak yüksek gerilim sistemi oluşturur (BMU)", "Series-connectable for high-voltage systems (BMU)", "Conectable en serie para sistemas de alta tensión (BMU)")),
             (L("Batarya yönetim sistemi", "Battery management system", "Sistema de gestión"), L("Dahili akıllı BMS", "Integrated smart BMS", "BMS inteligente integrado")),
             (L("Koruma", "Protection", "Protección"), L("Gerilim, akım, kısa devre, sıcaklık", "Voltage, current, short-circuit, temperature", "Tensión, corriente, cortocircuito, temperatura")),
             (L("Güç konnektörü", "Power connector", "Conector de potencia"), "CN06 120A · Bolt M6 120A · CN08 250A"),
             (L("Montaj", "Mounting", "Montaje"), L("Rack kulakları (5 kWh)", "Rack ears (5 kWh)", "Orejas de rack (5 kWh)"))],
    stat=[("5,12", "kWh", L("Rack modül enerjisi", "Rack module energy", "Energía del módulo rack")), ("15,6", "kWh", L("Tek ünite enerjisi", "Single unit energy", "Energía de la unidad")),
          ("HV", "", L("Seri bağlantı ile yüksek gerilim", "High voltage by series connection", "Alta tensión mediante conexión en serie")), ("LFP", "", L("Güvenli lityum demir fosfat", "Safe lithium iron phosphate", "Litio-ferrofosfato seguro"))],
    model_tablo=dict(baslik=(L("VERSİYON", "VERSION", "COMPARATIVA"), L("KARŞILAŞTIRMASI", "COMPARISON", "DE VERSIONES")),
                     cols=[L("MODEL", "MODEL", "MODELO"), L("YÖNETİM", "MANAGEMENT", "GESTIÓN"), L("KONNEKTÖR", "CONNECTOR", "CONECTOR"), L("PAKETE DAHİL", "INCLUDED", "INCLUYE")],
                     satir=[["CL48ES100-HV", L("BMU · HV seri", "BMU · HV series", "BMU · serie HV"), "CN06 120A", L("Rack kulakları", "Rack ears", "Orejas de rack")],
                            ["CL48ES100-LVP", "BMS 100 A", "CN06 120A", L("On/Off · rack kulakları", "On/Off · rack ears", "On/Off · orejas de rack")],
                            ["CL48ES100-LVE", "BMS 100 A", "Bolt M6 120A", L("On/Off · rack kulakları", "On/Off · rack ears", "On/Off · orejas de rack")],
                            ["CL48ES304-LV", "BMS 200 A", "CN08 250A", L("On/Off buton", "On/Off switch", "Interruptor On/Off")]],
                     not_=L("LV modeller paralel bağlanarak kapasite artırılabilir; HV model seri bağlanarak yüksek gerilimli invertörlerle çalışır.",
                            "LV models can be paralleled for more capacity; the HV model is series-connected for high-voltage inverters.",
                            "Los modelos LV pueden conectarse en paralelo; el modelo HV se conecta en serie para inversores de alta tensión.")),
    kartlar=[("orange", L("UYGULAMA ALANLARI", "APPLICATIONS", "APLICACIONES"),
              [L("Konut ve ticari güneş enerjisi depolama", "Residential and commercial solar storage", "Almacenamiento solar residencial y comercial"),
               L("Hibrit ve off-grid invertör sistemleri", "Hybrid and off-grid inverter systems", "Sistemas con inversor híbrido y off-grid"),
               L("Kesintisiz / yedek güç", "Uninterruptible / backup power", "Energía ininterrumpida / de respaldo"),
               L("Rack tipi modüler kurulum", "Modular rack installation", "Instalación modular en rack")], "o"),
             ("navy", L("GÜVENLİK TERTİBATI", "SAFETY FEATURES", "DISPOSITIVOS DE SEGURIDAD"), LISTE_GUV, "n")],
    sertifika=False, olcu_s2=True,
    notlar=[L("15 kWh ünitenin teknik resmi teklif aşamasında paylaşılır. İnvertör uyumluluğu için satış temsilcimizden bilgi alınız.",
              "The drawing of the 15 kWh unit is shared with the quotation. Contact our sales team for inverter compatibility.",
              "El plano de la unidad de 15 kWh se facilita con la oferta. Consulte la compatibilidad con inversores a nuestro equipo comercial.")])


# ---------------- HTML ----------------
CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Poppins',sans-serif;color:#1b2340;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}
.hero{height:100mm;background:linear-gradient(135deg,#1c2a5e 0%,#283a7c 60%,#22306a 100%);color:#fff;padding:14mm 14mm 0;position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;right:52mm;top:-20mm;width:22mm;height:240mm;background:linear-gradient(180deg,rgba(230,120,60,.0),rgba(230,120,60,.35));transform:rotate(25deg)}
.hero .logo{height:14mm}
.hero .logo.bayi{height:21mm;background:#fff;border-radius:2.5mm;padding:2mm 4mm;margin:-3.5mm 0;display:block}
.rozet{position:absolute;right:14mm;top:10mm;width:25mm;height:25mm;border:2.2px solid #e5783a;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center}
.rozet b{font-size:20pt;font-weight:800;line-height:1}.rozet span{font-size:6pt;letter-spacing:.08em;font-weight:600;margin-top:1mm;text-align:center}
.eyebrow{margin-top:10mm;font-size:7.4pt;letter-spacing:.42em;color:#aab4d8;font-weight:600}
h1{margin:2.5mm 0 0;font-size:27pt;line-height:1.02;font-weight:800;letter-spacing:-.01em}
h1 em{display:block;font-style:normal;color:#e5783a}
.alt{margin-top:4mm;font-size:9.6pt;color:#dfe4f5}
.banner{margin-top:7mm;border:1px solid #e5783a;border-radius:2.5mm;padding:3mm 5mm;font-size:8.4pt;position:relative;background:rgba(255,255,255,.03)}
.banner em{font-style:normal;color:#f08a4b;font-weight:700}
.govde{display:grid;grid-template-columns:80mm 1fr;gap:7mm;padding:7mm 14mm 0}
.kart{border:1px solid #dfe3ee;border-radius:3mm;overflow:hidden}
.foto img{display:block;width:100%;height:50mm;object-fit:contain;background:#fff}
.foto .cap{border-top:1px solid #e3e6ef;padding:2.5mm;text-align:center;font-size:7.2pt;color:#5a6384;line-height:1.45}
h2{margin:0 0 2.5mm;padding-bottom:1.6mm;border-bottom:1.2px solid #e5783a;font-size:11.5pt;font-weight:800;color:#1f2d64}
h2 em{font-style:normal;color:#e5783a}
table{border-collapse:collapse;width:100%}
.rt th{background:#273a7a;color:#fff;font-size:7pt;font-weight:700;padding:2mm 1.5mm;text-align:center;border:1px solid #fff}
.rt th:first-child{background:#e5783a}
.rt td{font-size:7.6pt;padding:1.4mm 1mm;text-align:center;border:1px solid #fff;background:#f2f4f9}
.rt.sik td{padding:.9mm 1mm;font-size:7.2pt}
.rt td:first-child{font-weight:700;color:#1f2d64}
.st td{font-size:7.3pt;padding:1.05mm 2.5mm;line-height:1.3;border:1px solid #fff;background:#f2f4f9}
.st td:last-child{text-align:center}
.olc{margin-top:4mm}
.olc .ust{padding:2mm 3mm 1mm}
.olc img{display:block;margin:0 auto 1mm;width:100%;height:24mm;object-fit:contain}
.olc table td{font-size:7.2pt;padding:1.1mm 1.2mm;border-bottom:1px solid #eceef4}
.olc table td.n{text-align:right;white-space:nowrap;font-weight:600}
.olc table td.kg{text-align:right;color:#fff;background:#e5783a;font-weight:800;border-radius:1mm;white-space:nowrap}
.olc table td.yok{color:#9aa0b5;font-weight:400;font-style:italic}
.olc.genis .ust{display:grid;grid-template-columns:55mm 1fr;gap:6mm;align-items:center}.olc.genis img{height:38mm}
.olc .not{padding:0 3mm 3mm;font-size:6.6pt;color:#6a7190}
.olc h3{margin:0;padding:2.4mm 3mm;background:#273a7a;color:#fff;font-size:8.4pt;font-weight:700}
.stat{position:absolute;left:14mm;right:14mm;bottom:14mm;height:21mm;border-radius:3mm;background:linear-gradient(90deg,#1c2a5e,#2a3d82);display:grid;grid-template-columns:repeat(4,1fr);color:#fff;align-items:center}
.stat div{text-align:center;border-right:1px solid rgba(255,255,255,.25);padding:0 2mm}.stat div:last-child{border:0}
.stat b{font-size:17pt;font-weight:800}.stat b small{font-size:7.5pt;color:#e5783a;margin-left:1mm}
.stat span{display:block;font-size:6.6pt;color:#d6dbf0}
.alt1{position:absolute;left:14mm;right:14mm;bottom:7mm;display:flex;justify-content:space-between;font-size:7pt}
.alt1 .p{letter-spacing:.3em;color:#e5783a;font-weight:700}.alt1 .f{font-weight:700;color:#1f2d64}.alt1 .w{color:#6a7190}
.bas2{display:flex;justify-content:space-between;align-items:flex-end;padding:9mm 14mm 3mm;border-bottom:1.5px solid #e6e9f1;margin:0 0 4mm}
.bas2 img{height:11mm}.bas2 b{display:block;text-align:right;font-size:12pt;color:#1f2d64;font-weight:800}.bas2 span{display:block;text-align:right;font-size:8pt;color:#e5783a;font-weight:600}
.ic{padding:0 14mm}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:6mm;align-items:start}
.ut th{background:#273a7a;color:#fff;font-size:6.6pt;padding:1.5mm 1mm;border:1px solid #fff;font-weight:700}
.ut th.o{background:#e5783a}
.ut td{font-size:7.1pt;text-align:center;padding:.6mm 1mm;border:1px solid #fff;background:#f2f4f9}
.ut td.k{font-weight:700;color:#1f2d64}.ut .ok{color:#2e9b5b;font-weight:700}.ut .no{color:#d0533d;font-weight:700}
.kt{border:1px solid #dfe3ee;border-radius:2.5mm;overflow:hidden;margin-bottom:3mm}
.kt h3{margin:0;padding:1.9mm 4mm;font-size:8.6pt;font-weight:700;color:#fff;background:#273a7a}
.kt.orange h3{background:#e5783a}
.kt ul{list-style:none;margin:0;padding:1.8mm 4mm 2.2mm}
.kt li{font-size:7.3pt;padding:.45mm 0 .45mm 5mm;position:relative;line-height:1.35}
.kt li:before{content:"✓";position:absolute;left:0;font-weight:700}
.kt.co li:before{color:#e5783a}.kt.cn li:before{color:#273a7a}
.sj td{font-size:7.2pt;padding:1.2mm 1.2mm;border:1px solid #fff;background:#f2f4f9;text-align:center}
.sj th{background:#273a7a;color:#fff;font-size:7pt;padding:1.8mm;border:1px solid #fff}.sj th.o{background:#e5783a}
.sj td.ad{font-weight:800;color:#1f2d64;background:#fff}
.sc{display:grid;grid-template-columns:22mm 1fr;border-top:1px solid #e6e9f1}
.sc b{background:#273a7a;color:#fff;display:flex;align-items:center;justify-content:center;font-size:8pt}
.sc span{padding:1.6mm 3mm;font-size:7.4pt;line-height:1.4}
.mt th{background:#273a7a;color:#fff;font-size:6.8pt;padding:1.8mm 1mm;border:1px solid #fff}.mt th:first-child{background:#e5783a}
.mt td{font-size:7.4pt;padding:1.6mm 1.2mm;border:1px solid #fff;background:#f2f4f9;text-align:center}.mt td:first-child{font-weight:700;color:#1f2d64}
.mt-not{font-size:6.8pt;color:#6a7190;margin:1.5mm 0 4mm}
.cert{display:flex;gap:3mm;align-items:flex-start;margin-top:1mm}
.cert figure{margin:0;width:20mm;flex:none;border:1px solid #dfe3ee;border-radius:1.5mm;overflow:hidden;text-align:center}
.cert figure img{width:100%;height:14mm;object-fit:cover;display:block}.cert figcaption{font-size:5.2pt;font-weight:700;padding:.8mm 0}
.chips{display:flex;flex-wrap:wrap;gap:2mm}.chips span{border:1.3px solid #e5783a;border-radius:1.5mm;padding:1.6mm 3mm;font-size:8pt;font-weight:700;color:#1f2d64}
.ctxt{font-size:6.6pt;color:#6a7190;margin-top:2mm;line-height:1.45}
.notlar{font-size:6.6pt;color:#4a5272;margin:2mm 0 0;line-height:1.4}
.ayak{position:absolute;left:14mm;right:14mm;bottom:7mm;height:23mm;border-radius:3mm;background:linear-gradient(90deg,#1c2a5e,#2a3d82);color:#fff;display:grid;grid-template-columns:1.15fr 1.15fr 1fr 1.05fr;padding:4mm 6mm;gap:4mm}
.ayak h4{margin:0 0 1.5mm;font-size:6.6pt;letter-spacing:.3em;color:#e5783a}.ayak p{margin:0;font-size:6.8pt;line-height:1.5;color:#e4e8f6}
.ayak .sag{text-align:right;font-size:7pt;font-weight:700}.ayak .sag small{display:block;font-weight:400;color:#aab4d8;font-size:6.6pt;margin-top:1.5mm}
"""


def h2(pair, d): return f"<h2>{e(t(pair[0], d))} <em>{e(t(pair[1], d))}</em></h2>"


def olc_kart(f, d, genis=False):
    agir = any(o[2] for o in f["olculer"])
    orow = "".join(f"<tr><td>{e(o[0])}</td>" + (f"<td class='n'>{e(num(o[1], d))}</td>" if o[1] else f"<td class='n yok'>{e(t(O['talep'], d))}</td>")
                   + ((f"<td class='kg'>{e(num(o[2], d))}</td>" if o[2] else "<td class='n yok'>—</td>") if agir else "") + "</tr>" for o in f["olculer"])
    img = "" if (f.get("foto_render") == f["olcu_gorsel"] and not genis) else f'<img src="file://{URUN}/{f["olcu_gorsel"]}">'
    return f'''<div class="kart olc{' genis' if genis else ''}"><h3>{e(t(O['olcu'][0], d))} {e(t(O['olcu'][1], d))}</h3><div class="ust">{img}
<table><tr><td style="font-size:6.4pt;color:#6a7190">{e(t(O['model'], d))}</td><td class="n" style="font-size:6.4pt;color:#6a7190;font-weight:400">{e(t(O['dis_olcu'], d))}</td>{f'<td class="n" style="font-size:6.4pt;color:#6a7190;font-weight:400">{e(t(O["agirlik"], d))}</td>' if agir else ''}</tr>{orow}</table></div>
<div class="not">{e(t(f['olcu_ek'], d))}</div></div>'''


def sayfa1(f, d):
    B = f.get("baslik2", O["lityum"])
    rows = "".join("<tr>" + "".join(f"<td>{e(num(c, d))}</td>" for c in r) + "</tr>" for r in f["range"])
    cols = "".join(f"<th>{e(t(c, d))}</th>" for c in f["range_cols"])
    oz = "".join(f"<tr><td>{e(t(k, d))}</td><td>{e(num(v, d))}</td></tr>" for k, v in f["ozellik"])
    foto = f.get("foto") and os.path.join(KAY, f["foto"]) or os.path.join(URUN, f["foto_render"])
    st = "".join(f"<div><b>{e(num(a, d))}{f'<small>{e(t(b, d))}</small>' if t(b, d) else ''}</b><span>{e(t(c, d))}</span></div>" for a, b, c in f["stat"])
    return f"""<section class="pg"><div class="hero">
<img class="logo{' bayi' if MARKA else ''}" src="file://{LOGO1}">
<div class="rozet"><b>{e(f['rozet'][0])}</b><span>{e(t(f['rozet'][1], d))}</span></div>
<div class="eyebrow">{UST_SATIR}</div>
<h1>{e(t(f['baslik'], d))}<em>{e(t(B, d))}</em></h1>
<div class="alt">{e(t(f['alt'], d))}</div>
{f'<div class="banner">{t(O["banner"], d)}</div>' if f.get('banner') else ''}
</div>
<div class="govde"><div>
<div class="kart foto"><img src="file://{foto}"><div class="cap">{t(f['foto_alt'], d)}</div></div>
{"" if f.get("olcu_s2") else olc_kart(f, d)}
</div><div>
{h2(O['gam'], d)}<table class="rt{' sik' if len(f['range']) > 5 else ''}"><tr>{cols}</tr>{rows}</table>
<div style="height:6mm"></div>{h2(O['ortak'], d)}<table class="st">{oz}</table>
</div></div>
<div class="stat">{st}</div>
<div class="alt1"><span class="p">PIONEER OF LITHIUM</span><span class="f">CATALESS Batarya Enerji San. Tic. Ltd. Şti.</span><span class="w">cataless.com · V1 · 2026</span></div>
</section>"""


def liste(k, d):
    renk, bas, items, ic = k
    return f"<div class='kt {renk} c{ic}'><h3>{e(t(bas, d))}</h3><ul>{''.join(f'<li>{e(t(i, d))}</li>' for i in items)}</ul></div>"


def sayfa2(f, d):
    sol, sag = [], []
    if f.get("uyum"):
        u = f["uyum"]; b1, b2, cc = UYUM_BAS
        r = "".join(f"<tr><td class='k'>{a}</td><td>{b}</td><td>{c}</td><td>{dd}</td>" + "".join(f"<td class='{'ok' if x else 'no'}'>{'✓' if x else '✕'}</td>" for x in (x1, x2)) + "</tr>"
                    for a, b, c, dd, x1, x2 in u["satir"])
        sol.append(h2(UYUM_T, d) + f"""<table class="ut"><tr><th colspan="4">{e(t(b1, d))}</th><th colspan="2" class="o">{e(t(b2, d))}</th></tr>
<tr>{''.join(f'<th>{e(t(c, d))}</th>' for c in cc)}<th class="o">{u['modeller'][0]}</th><th class="o">{u['modeller'][1]}</th></tr>
<tr><th>Ah</th><th>mm</th><th>mm</th><th>mm</th><th class="o">{u['ah'][0]}</th><th class="o">{u['ah'][1]}</th></tr>{r}</table>""")
        sj = ""
        ah = u["ah"]
        for s in f["sarj"]:
            sj += (f"<tr><td class='ad' rowspan='3'>{s['ad']}</td><td>{e(t(O['uyum'], d))}</td>" + "".join(f"<td class='{'ok' if x else 'no'}' style='color:{'#2e9b5b' if x else '#d0533d'}'>{'✓' if x else '✕'}</td>" for x in s['uyum']) + "</tr>"
                   + f"<tr><td>{e(t(O['maxsarj'], d))}</td>" + "".join(f"<td>{a}</td>" for a in s['akim']) + "</tr>"
                   + f"<tr><td>{e(t(O['sarjsure'], d))}</td>" + "".join(f"<td>{e(num(x, d))}{(' ' + t(O['saat'], d)) if x != '—' else ''}</td>" for x in s['sure']) + "</tr>")
        sag.append(f"<table class='sj'><tr><th colspan='2'>{e(t(O['sarj_cihazi'], d))}</th><th class='o'>{ah[0]}</th><th class='o'>{ah[1]}</th></tr>{sj}</table><div style='height:4mm'></div>")
        sag.append(f"<div class='kt orange'><h3 style='text-align:center'>{e(t(O['secim'], d))}</h3>" + "".join(f"<div class='sc'><b>{a}</b><span>{e(t(x, d))}</span></div>" for a, x in f["secim"]) + "</div>")
        for k in f["kartlar"]: sag.append(liste(k, d))
        sol.append("<div class='notlar' style='margin-top:5mm'>" + "".join(f"› {e(t(n, d))}<br>" for n in f.get("notlar", [])) + "</div>")
        govde = f"<div class='g2' style='grid-template-columns:1.12fr 1fr'><div>{''.join(sol)}</div><div>{''.join(sag)}</div></div>"
    else:
        ust = ""
        if f.get("model_tablo"):
            m = f["model_tablo"]
            ust = h2(m["baslik"], d) + "<table class='mt'><tr>" + "".join(f"<th>{e(t(c, d))}</th>" for c in m["cols"]) + "</tr>" + "".join(
                "<tr>" + "".join(f"<td>{e(num(c, d))}</td>" for c in r) + "</tr>" for r in m["satir"]) + f"</table><div class='mt-not'>{e(t(m['not_'], d))}</div>"
        if f.get("olcu_s2"): ust += olc_kart(f, d, True) + "<div style='height:4mm'></div>"
        k = f["kartlar"]
        govde = ust + f"<div class='g2'><div>{''.join(liste(x, d) for x in k[0::2])}</div><div>{''.join(liste(x, d) for x in k[1::2])}</div></div>"
    cert = ""
    if f.get("sertifika"):
        cert = h2(O["sertifika"], d) + f"""<div class="cert">{''.join(f'<figure><img src="file://{KAY}/cert{i}.png"><figcaption>{e(t(O["cert_lbl"][i], d))}</figcaption></figure>' for i in range(3))}
<div><div class="chips"><span>CE</span><span>IEC 62133-1</span><span>IEC 62619:2022</span><span>UN 38.3</span><span>EN 61000-6-1 / -3</span></div><div class="ctxt">{e(t(O['cert_txt'], d))}</div></div></div>"""
    notlar = "" if f.get("uyum") else "".join(f"› {e(t(n, d))}<br>" for n in f.get("notlar", []))
    ad = t(f["kisa"], d)
    return f"""<section class="pg"><div class="bas2"><img src="file://{LOGO2}"{' style="height:14mm;margin:-2mm 0 -1mm"' if MARKA else ''}><div><b>{e(ad)}</b><span>LiFePO4 {e(t(L('Lityum Akü', 'Lithium Battery', 'Batería de litio'), d))}</span></div></div>
<div class="ic">{govde}{cert}<div class="notlar">{notlar}</div></div>
<div class="ayak"><div><h4>{e(t(O['merkez'], d))}</h4><p>{'<br>'.join(ADRES['merkez'])}</p></div><div><h4>{e(t(O['fabrika'], d))}</h4><p>{'<br>'.join(ADRES['fabrika'])}</p></div>
<div><h4>{e(t(O['iletisim'], d))}</h4><p>{e(t(O['tel'], d))}<br>{e(t(O['eposta'], d))} : info@cataless.com<br>cataless.com</p></div>
<div class="sag">CATALESS Batarya Enerji<br>San. Tic. Ltd. Şti.<small>{e(ad)} {e(t(O['brosur'], d))}<br>V1 · 2026</small></div></div></section>"""


def uret(aile, d, tmp):
    f = F[aile]
    doc = f"""<!doctype html><html lang="{d}"><head><meta charset="utf-8"><title>{BASLIK} · {e(t(f['kisa'], d))} · {e(t(O['brosur'], d))}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet"><style>{CSS}</style></head>
<body>{sayfa1(f, d)}{sayfa2(f, d)}</body></html>"""
    hp = os.path.join(tmp, f"{aile}_{d}.html"); open(hp, "w", encoding="utf-8").write(doc)
    out = os.path.join(CIKTI, f"{aile}_{d}.pdf")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=10000", f"--print-to-pdf={out}", "file://" + hp], check=True, capture_output=True)
    return out, hp


if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True)
    tmp = os.environ.get("BROSUR_HTML") or tempfile.mkdtemp()
    for a in (sys.argv[1:] or F.keys()):
        for d in DILLER:
            o, h = uret(a, d, tmp); print(o, os.path.getsize(o))
