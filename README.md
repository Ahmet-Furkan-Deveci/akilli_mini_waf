# Akıllı Mini WAF

HTTP isteklerini analiz eden, eğitim amaçlı ve çevrimdışı çalışan bir Web Application Firewall. İstekleri normalize eder, imza kurallarıyla ve bir makine öğrenmesi modeliyle inceler, sonunda BLOCK, REVIEW veya ALLOW kararı verir.

## Mimari

```
HTTP isteği -> Ayrıştırma -> Normalizasyon -> İmza motoru --+
                    |                                       +--> Karar -> API
                    +-> Feature çıkarma -> ML modeli -------+
```

| Dosya | Görevi |
|---|---|
| `src/parser.py` | CSIC dosyalarını method, path, query ve body alanlarına ayırır |
| `src/dataset.py` | Etiketleme, tekrar temizleme, train/test bölme |
| `src/normalizer.py` | URL decode, küçük harf, boşluk sadeleştirme |
| `src/signatures.py` | 11 saldırı imzası |
| `src/detector.py` | İmza motoru |
| `src/evaluate_signatures.py` | İmzaları test verisinde ölçer |
| `src/fp_analysis.py` | Yanlış alarm örneği |
| `src/analysis.py` | Pandas analizleri ve grafikler |
| `src/features.py` | ML için sayısal özellikler |
| `src/train_model.py` | Random Forest eğitimi ve metrikler |
| `src/compare.py` | İmza motoru ve ML karşılaştırması |
| `src/waf.py` | Karar mekanizması |
| `src/api.py` | Flask REST API |
| `tests/test_waf.py` | pytest testleri |

## Kurulum (Windows PowerShell)

```
git clone https://github.com/Ahmet-Furkan-Deveci/akilli_mini_waf.git
cd akilli_mini_waf
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Veri dosyaları büyük olduğu için repoda yoktur. [Web-Application-Attack-Datasets](https://github.com/msudol/Web-Application-Attack-Datasets) reposundan şu üç CSIC 2010 dosyasını indirip `data/raw/` klasörüne koyun:

- `normalTrafficTraining.txt`
- `normalTrafficTest.txt`
- `anomalousTrafficTest.txt`

## Çalıştırma

Komutlar ana klasörde, bu sırayla çalıştırılır:

```
python -m src.dataset
python -m src.analysis
python -m src.train_model
python -m src.compare
python -m pytest -v
python -m src.api
```

Model dosyası da repoda yoktur, API'den önce `src.train_model` çalıştırılmalıdır.

## Veri seti

CSIC 2010 kullanıldı. ATTACK etiketi veri setindeki anormal istekleri temsil eder, her birinin belirli bir saldırı imzası içerdiği anlamına gelmez.

| | Toplam | NORMAL | ATTACK |
|---|---|---|---|
| Ham istek | 97.065 | 72.000 | 25.065 |
| Tekrarlar silinince | 34.594 | 18.640 | 15.954 |
| Train (%80) | 27.675 | 14.912 | 12.763 |
| Test (%20) | 6.919 | 3.728 | 3.191 |

Aynı isteğin hem train hem test kümesine düşmemesi için method, path, query ve body alanları aynı olan kayıtlar bölmeden önce silindi. Bölme `random_state=42` ve sınıf oranını koruyan `stratify` ile yapıldı.

## Normalizasyon neden gerekli?

Saldırgan aynı saldırıyı farklı biçimlerde yazabilir. Kurallar ham metne bakarsa kodlanmış saldırı kaçar.

| | Metin | Sonuç |
|---|---|---|
| Ham | `id=1%27+OR+1%3D1--` | Hiçbir imza eşleşmez |
| Normalize | `id=1' or 1=1--` | `SQLI-002` eşleşir |

İşlem sırası: tek seferlik URL decode, küçük harfe çevirme, fazla boşlukları azaltma. Kontrolsüz tekrar decode yapılmaz. Orijinal istek korunur, normalize edilmiş hali ayrıca tutulur.

## İmzalar

| Kategori | İmzalar |
|---|---|
| SQL Injection | `SQLI-001` - `SQLI-004` |
| XSS | `XSS-001` - `XSS-004` |
| Path Traversal | `PT-001` - `PT-003` |

Her eşleşmede imza kimliği, saldırı türü, alan, önem derecesi ve açıklama raporlanır. Tek başına `select` gibi kelimeler aranmaz, `union select` gibi anlamlı kalıplar aranır.

## Karar mekanizması

| Karar | Koşul |
|---|---|
| BLOCK | En az bir aktif imza eşleşti |
| REVIEW | İmza yok, ML modeli ATTACK dedi |
| ALLOW | İmza yok, ML modeli NORMAL dedi |

İmzalar test verisinde hiç yanlış alarm vermediği için doğrudan BLOCK üretir. ML yanlış alarm verebildiği için tek başına engellemez, isteği incelemeye gönderir. Ayrı bir sayısal eşik ayarlanmadı, modelin varsayılan sınıf tahmini kullanıldı. Önem derecesi raporlanır ama kararı değiştirmez.

## Sonuçlar

Model: 100 ağaçlı Random Forest. İki yöntem aynı test verisinde ölçüldü.

| Metrik | İmza motoru | ML |
|---|---|---|
| Accuracy | 0.5655 | 0.8232 |
| Precision | 1.0000 | 0.8393 |
| Recall | 0.0580 | 0.7628 |
| F1 | 0.1096 | 0.7992 |

ML modelinin confusion matrix'i:

| Gerçek / Tahmin | NORMAL | ATTACK |
|---|---|---|
| NORMAL | 3.262 | 466 |
| ATTACK | 757 | 2.434 |

Karşılaştırma:

| Durum | Sayı |
|---|---|
| İkisi de saldırı dedi | 185 |
| Sadece imza yakaladı | 0 |
| Sadece ML yakaladı | 2.249 |
| Normal ama saldırı denildi | 466 |

- **İmza motoru:** Kararı kolay açıklanır ve yanlış alarmı yoktur, ama sadece tanımlı kalıpları yakalar.
- **ML:** Çok daha fazla anormal isteği yakalar, ama yanlış alarm verir ve kararını açıklamak daha zordur.

Modelin en çok önem verdiği özellikler: URL uzunluğu (0.205), body uzunluğu (0.194) ve rakam sayısı (0.180).

Grafikler `output/` klasöründedir: method dağılımı, URI uzunluğu, sınıf dağılımı, özel karakter sayısı ve confusion matrix.

## False positive ve false negative

**İmza iyileştirmesi:** `SQLI-003` şu normal yoruma takılıyordu: `great product; update me when it is back in stock`

| | Eski kural | Yeni kural |
|---|---|---|
| Aranan kalıp | `;` sonrası tek komut kelimesi (`update` gibi) | `;` sonrası tam komut yapısı (`update tablo set` gibi) |
| Normal yorum | Yanlış alarm | Temiz |
| `; drop table` saldırısı | Yakalandı | Yakalandı |
| Test verisinde yakalanan saldırı | 185 | 185 |

**False positive etkisi:** ML, masum `/tienda1/index.jsp` isteğine ATTACK dedi. Karar REVIEW olduğu için kullanıcı engellenmedi. Doğrudan BLOCK verilseydi gerçek bir kullanıcı siteye giremezdi.

**False negative etkisi:** Tırnaksız `id=1 or 1=1` saldırısı imzalara takılmaz, çünkü `SQLI-002` tırnak arar. ML de test kümesindeki 757 saldırıyı kaçırdı. Kaçan saldırı uygulamaya ulaşır, bu yüzden WAF tek savunma olmamalıdır.

## API

`POST /api/check` örnek girişi:

```json
{"method": "GET", "uri": "/urun.jsp?id=1%27+OR+1%3D1--", "body": "", "headers": {}}
```

PowerShell ile deneme:

```
Invoke-RestMethod http://127.0.0.1:5000/api/check -Method Post -ContentType "application/json" -Body '{"method":"GET","uri":"/urun.jsp?id=1%27+OR+1%3D1--","body":""}' | ConvertTo-Json -Depth 5
```

- `POST /api/check`: Kararı, eşleşen imzaları, ML tahminini ve gerekçeyi döndürür. Bozuk girişte 400 ve kısa bir hata mesajı verir.
- `GET /api/alerts`: BLOCK ve REVIEW kararlarını listeler.
- `GET /api/stats`: Toplam istek, karar dağılımı ve saldırı türü sayılarını verir.

## Testler

| # | Senaryo | Beklenen | Gerçekleşen |
|---|---|---|---|
| 1 | Normal istek | İmza eşleşmez | Geçti |
| 2 | SQL Injection | `SQLI-001` | Geçti |
| 3 | XSS | `XSS-001` | Geçti |
| 4 | Path Traversal | `PT-001` | Geçti |
| 5 | Kodlanmış saldırı | Normalizasyondan sonra `SQLI-002` | Geçti |
| 6 | Yanlış alarm iyileştirmesi | Normal yorum temiz, saldırı yakalanır | Geçti |
| 7 | Bozuk istek (4 farklı girdi) | 400 döner, uygulama çökmez | Geçti |
| 8 | İmza ve ML farklı sonuç verir | BLOCK / REVIEW | Geçti |
| 9 | API sonucu alerts ve stats'ta görünür | Kayıt görünür | Geçti |

7\. senaryo 4 girdiyle denendiği için pytest toplam 12 test gösterir.

## Bilinen sınırlılıklar

- WAF güvenli kodlamanın yerine geçmez, ek bir savunma katmanıdır. Parametreli sorgu ve çıktı kodlama yine gereklidir.
- Header ve cookie alanları analiz edilmez.
- URL decode bir kez yapılır, çok katmanlı kodlanmış saldırıların çoğu kaçabilir.
- API kayıtları bellektedir, uygulama kapanınca silinir.
- Model dosyası yoksa ML tahmini NORMAL kabul edilir ve sistem sadece imzalarla çalışır.
- CSIC 2010 eski ve tek bir siteye ait bir veri setidir, sonuçlar başka sitelere doğrudan genellenemez.

## Güvenlik

Gerçek sitelere istek gönderilmedi. Testler veri seti ve yerel sentetik isteklerle yapıldı.

## Görev dağılımı

Proje tek kişi tarafından yapıldı: Ahmet Furkan Deveci.

## AI kullanımı

Planlama, kod, testler ve bu README'nin hazırlanmasında Claude (Anthropic) kullanıldı. Kodlar parça parça alındı, her parça yerelde çalıştırılıp çıktısı kontrol edildi. İmzalar CSIC test verisiyle, sistemin tamamı pytest testleriyle doğrulandı.