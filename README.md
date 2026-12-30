# CATALESS Bayi

Yayın: https://mserkant.github.io/cataless-bayi/

| Sayfa | Kim için | Ne gösterir |
|---|---|---|
| `anlasma.html?b=<bayi id>` | Cataless + bayi sorumlusu | Cataless maliyeti, sektör oranları, özel fiyatlar, anlaşılan fiyat, satıcıya taban fiyat |
| `satici.html?k=<satıcı kodu>` | Bayinin satış elemanları | Yalnız taban fiyat (alış) + kendi kârı; maliyet ve anlaşılan fiyat yok |
| `satici.html?k=cataless-satis-…` | Cataless satış ekibi | **Şifreli.** Maliyet, toplu fiyatlandırma, teklif metni ve tablosu; `SIFRE=… python3 scripts/satis_uret.py <katalog.json> <kod>` üretir |
| `satici.html?k=<bayi>-…` (şifreli) | Şifreli bayi | Yalnız alış fiyatı; toplu fiyatlandırma, teklif metni ve tablosu. `satis_uret.py <katalog> <kod> <bayi.json>`; oranlar özel depoda |
| (veri) `data/ana.json` | index.html + anlasma.html | **Şifreli.** `SIFRE=… python3 scripts/ana_uret.py` ile özel depodaki bayi-veri'den üretilir |
| `recete.html?k=<müşteri>-…` (şifreli, `mod: dogrudan`) | Doğrudan satış müşterisi | Yalnız alış fiyatı, fiyatsız reçete içeriği, forklift/transpalette özel talep, talep formu ve “Taleplerim” (stok/termin cevabı). `python3 scripts/dogrudan_uret.py <katalog.json> <kod>`; ayar ve veritabanı kurulumu özel depoda (`dogrudan/`) |
| `talepler.html` | Cataless | **Şifreli.** Gelen talepler; ürün başına stok ve termin yazılır, müşteri görür. Bağlantı bilgisi: `scripts/talepler_uret.py` |
| `index.html` | Eski bayi konfigüratörü | Standart ürünler, özel paket |

## Veri
- `cataless-uretim-recete/bayi-veri/standart.json` — `b` = bayinin gördüğü Cataless maliyeti = gerçek maliyet × 1,05
- `hazir: 1` olan ürünler (şarj aletleri, ESS aksesuarları) reçetesizdir; `dahil: 1` olanlara konfigüratörde ayrıca oran eklenmez
- `cataless-uretim-recete/bayi-veri/bayiler.json` — bayi başına `oran` (sektör), `istisna` (ürün id → $), `minKar` (sektör), `kod` (satıcı linki)
- `assets/tds.js` — ürün TDS'si (yazdır / PDF) ve broşür (datasheet) bağlantıları: bayi, satıcı ve anlaşma sayfalarında ortak
- `data/spek.json` — teknik özellikler
- `assets/talep.js` — “Talep oluştur” sekmesi (bütün sayfalar): alış fiyatıyla talep, FormSubmit üzerinden info@cataless.com
- `assets/genel.js` — “Genel Kullanım Bataryası” (eski Manlift / Temizlik) görünen adları ve 24V / 48V uygulama alanları; verideki `MANLIFT / TEMİZLİK` anahtarı aynı kalır
- `data/recete/<kod>.json` → `oran`: sektör başına Cataless kârlılığı (VT). Alış fiyatı = maliyet × (1 + oran); şarj aletinde maliyet = bildirilen alış fiyatı (katalogdaki ekOran uygulanmaz), ESS aksesuarında liste fiyatı alış fiyatıdır
- `data/teklif/<kod>.json` — bayinin teklif formatı (logo, şirket, banka); `marka` varsa TDS ve broşürler bayi logosuyla çıkar. Bayi logolu broşür: `MARKA=vt python3 scripts/brosur_uret.py` → `assets/vt/brosur/`
- `data/satici/<kod>.json` — **üretilir**: `python3 scripts/satici_uret.py`

## Bayi anlaşması güncelleme
1. `cataless-uretim-recete/bayi-veri/bayiler.json` içinde bayiyi düzenle (anlaşma sayfasındaki “Değişiklikleri kopyala” metnindeki veri satırı doğrudan kullanılabilir), `guncelleme` tarihini değiştir.
2. `python3 scripts/satici_uret.py`
3. Commit + push (≈1 dk sonra yayında).

Yeni bayi: `id` (kısa, Türkçe karaktersiz), `kod` (tahmin edilemeyen, ör. `bayiadi-` + 6 rastgele karakter).
