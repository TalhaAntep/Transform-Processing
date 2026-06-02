# DataPrep Studio — Otomatik Veri Ön İşleme Uygulaması

## Proje Özeti

DataPrep Studio, veri bilimi ve veri ambarı süreçlerinde en zaman alıcı adım olan **veri temizleme** işlemini otomatikleştiren bir web uygulamasıdır. Kullanıcı herhangi bir veri dosyasını yükler; uygulama veriyi analiz eder, eksik değerleri tespit eder, aykırı değerleri (outlier) belirler ve tüm bu sorunları otomatik veya manuel olarak giderir. Temizlenmiş veri tek tıkla CSV olarak indirilebilir.

---

## Projenin Amacı

Gerçek dünya verileri hiçbir zaman temiz gelmez. Bir veri bilimcinin zamanının **%60–80'i** veriyi temizlemeye harcanır. Bu uygulama o süreci hızlandırmak için geliştirilmiştir.

**Data Warehouse dersiyle bağlantısı:**  
Veri ambarı mimarisindeki **ETL (Extract → Transform → Load)** sürecinin **Transform** adımını gerçekleştirir. Ham veri kaynaktan çekilir (Extract), bu uygulama ile temizlenir ve dönüştürülür (Transform), ardından ambar sistemine yüklenmeye hazır hale gelir (Load).

---

## Teknoloji Stack

| Katman | Teknoloji | Açıklama |
|--------|-----------|----------|
| **Arayüz** | Streamlit 1.35 | Python tabanlı web framework |
| **Veri İşleme** | Pandas 2.2, NumPy 1.26 | Tablo okuma, hesaplama |
| **Makine Öğrenmesi** | Scikit-learn 1.5 | Encoding, ölçekleme algoritmaları |
| **Görselleştirme** | Plotly 5.22 | İnteraktif grafikler |
| **Veritabanı** | SQLite (yerel) | Upload geçmişi ve işlem logları |
| **Dosya Desteği** | openpyxl, xlrd | Excel okuma |

---

## Proje Dosya Yapısı

```
Warehouse/
│
├── app.py                  → Ana Streamlit uygulaması (4 sayfa)
├── requirements.txt        → Python bağımlılıkları
├── warehouse.db            → SQLite veritabanı (otomatik oluşur)
│
├── modules/
│   ├── analyzer.py         → Veri analizi ve istatistik modülü
│   ├── preprocessor.py     → Veri temizleme işlemleri modülü
│   └── database.py         → SQLite veritabanı işlemleri
│
├── sample_data/
│   └── titanic.csv         → Demo için hazır veri seti
│
└── exports/                → İndirilen dosyalar için klasör
```

---

## Uygulama Sayfaları

### 📤 Sayfa 1 — Dosya Yükle

Kullanıcının veri dosyasını sisteme tanıttığı sayfadır.

**Desteklenen formatlar:**
- CSV (`.csv`)
- Excel (`.xlsx`, `.xls`)
- JSON (`.json`)

Dosya yüklendikten hemen sonra uygulama şu bilgileri gösterir:

| Metrik | Açıklama |
|--------|----------|
| Satır Sayısı | Veri setindeki toplam kayıt sayısı |
| Sütun Sayısı | Toplam öznitelik (feature) sayısı |
| Eksik Değer | Boş bırakılmış hücre sayısı |
| Duplicate | Birebir aynı olan tekrar eden satır sayısı |
| Sayısal Sütun | Numerik tip taşıyan sütun sayısı |

Sayfada ayrıca verinin ilk 10 satırı önizleme olarak gösterilir.

---

### 🔍 Sayfa 2 — Veri Analizi

Veriyi temizlemeden önce **ne durumda olduğunu anlamak** için kullanılan sayfadır. 4 alt sekme içerir.

#### Sekme 1: Sütun Profili
Her sütun için otomatik üretilen özet tablo:

| Bilgi | Açıklama |
|-------|----------|
| Tip | int, float, object vb. veri tipi |
| Benzersiz | O sütundaki farklı değer sayısı |
| Eksik | Boş hücre sayısı ve yüzdesi |
| Min / Max | Sayısal sütunlar için alt ve üst sınır |
| Ortalama / Std | Merkezi eğilim ve dağılım ölçüsü |

Aynı sekmede **otomatik rol tespiti** de yer alır. Uygulama her sütunun ne işe yaradığını tahmin eder:

- `binary` → Sadece 2 değer alıyor (0/1, Evet/Hayır)
- `continuous` → Sürekli sayısal değer (Yaş, Ücret)
- `categorical` → Sınırlı sayıda kategori (Cinsiyet, Şehir)
- `id_like` → Kimlik sütunu olabilir (çok fazla benzersiz değer)
- `high_cardinality_text` → Metin ama çok fazla farklı değer var

#### Sekme 2: Dağılımlar
Sütunların değer dağılımlarını görsel olarak inceler:

- **Histogram** — Sayısal verinin frekans dağılımı
- **Box Plot** — Medyan, çeyrekler ve aykırı değerleri gösterir
- **Bar Chart** — Kategorik sütunlardaki değer sayıları
- **Korelasyon Matrisi** — Sayısal sütunlar arasındaki ilişkileri ısı haritasıyla gösterir (-1 ile +1 arası)

#### Sekme 3: Eksik Değerler
Hangi sütunlarda, ne kadar boş hücre olduğunu görselleştirir:

- **Bar Chart** — Sütun başına eksik sayısı (renk kodlu: kırmızı = kritik, sarı = orta, mor = düşük)
- **Isı Haritası** — Her satır ve sütun için hangi hücrenin boş olduğunu gösterir (kırmızı = boş)

#### Sekme 4: Outlier'lar
**IQR (Interquartile Range)** yöntemiyle aykırı değerleri tespit eder.

**IQR Yöntemi nasıl çalışır:**
```
Q1 = verinin %25'lik dilimi
Q3 = verinin %75'lik dilimi
IQR = Q3 - Q1

Alt sınır = Q1 - 1.5 × IQR
Üst sınır = Q3 + 1.5 × IQR

Bu sınırların dışındaki değerler → OUTLIER
```

Her outlier sütunu için: kaç tane outlier var, yüzdesi nedir, sınır değerleri nelerdir bilgisi tablo halinde sunulur.

---

### ⚙️ Sayfa 3 — Ön İşleme

Tespit edilen sorunları gidermek için kullanılan sayfadır. İki mod sunar.

#### Otomatik Mod
Tek butona basılarak 5 adım sırayla uygulanır:

| Adım | İşlem | Detay |
|------|-------|-------|
| 1 | Sütun Silme | Eksik oranı %60'ı geçen sütunlar kaldırılır |
| 2 | Duplicate Silme | Birebir aynı satırlardan biri tutulur |
| 3 | Sayısal Eksik Doldurma | Boş hücreler o sütunun **medyanı** ile doldurulur |
| 4 | Kategorik Eksik Doldurma | Boş hücreler o sütunun **en sık değeri** ile doldurulur |
| 5 | Outlier Kırpma | Aykırı değerler silinmez; alt/üst sınır değerine çekilir |

#### Manuel Mod
Her işlem ayrı ayrı kontrol edilebilir:

**Eksik Değer İşlemleri:**
- Belirli eşiğin üzerinde eksik olan sütunları veya satırları sil
- Sayısal eksikleri `mean`, `median` veya `0` ile doldur
- Kategorik eksikleri `mode` (en sık değer) veya `"Unknown"` ile doldur

**Duplicate Silme:**
- Tekrar eden satırları tek tıkla kaldır

**Outlier İşlemleri:**
- **Sil** → Outlier içeren satırı tamamen kaldır
- **Kırp** → Değeri sınır noktasına çek (veri kaybı olmaz)

**Encoding (Kategorik → Sayısal dönüşüm):**
- **Label Encoding** → Her kategori bir sayıya dönüşür (A=0, B=1, C=2)
- **One-Hot Encoding** → Her kategori için yeni bir sütun oluşturulur (0 veya 1)

**Ölçekleme:**
- **Min-Max** → Tüm değerleri 0–1 arasına sıkıştırır
- **Standard (Z-Score)** → Ortalamayı 0, standart sapmayı 1 yapar

---

### 📥 Sayfa 4 — İndir & Geçmiş

#### İndir Sekmesi
- Orijinal ve işlenmiş veri karşılaştırması (satır, sütun sayısı)
- İşlenmiş verinin önizlemesi
- **CSV olarak indirme** butonu
- O oturumda uygulanan tüm işlemlerin listesi

#### Geçmiş Sekmesi
SQLite veritabanında tutulan yükleme geçmişi:
- Dosya adı, yükleme zamanı
- Satır / sütun sayısı
- Dosya boyutu
- Eksik değer ve duplicate sayısı

---

## Veri Akış Şeması

```
┌─────────────────┐
│  Kullanıcı      │
│  CSV/Excel/JSON │
│  dosyası yükler │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  YÜKLE          │  ← Dosya okunur, önizleme gösterilir
│  (Extract)      │    Upload geçmişi SQLite'a kaydedilir
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  ANALİZ         │  ← Profil çıkarılır
│  (Inspect)      │    Eksik değerler görselleştirilir
│                 │    Outlier'lar tespit edilir
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  İŞLEME         │  ← Otomatik veya manuel temizleme
│  (Transform)    │    Her işlem loglanır
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  İNDİR          │  ← Temizlenmiş veri CSV olarak indirilir
│  (Load-ready)   │    Veri ambarına yüklenmeye hazır
└─────────────────┘
```

---

## Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10 veya üzeri
- pip

### Adımlar

```bash
# 1. Proje klasörüne git
cd Desktop/Warehouse

# 2. Bağımlılıkları yükle
pip install -r requirements.txt

# 3. Uygulamayı başlat
streamlit run app.py
```

Uygulama tarayıcıda otomatik açılır: `http://localhost:8501`

---

## Demo: Titanic Veri Seti

Uygulama içinde hazır Titanic veri seti ile test yapılabilir. Bu veri seti şu özelliklere sahiptir:

- **891 yolcu** kaydı, **12 sütun**
- `Cabin` sütunu: %77 boş → otomatik işlemede silinir
- `Age` sütunu: %20 boş → medyan (28) ile doldurulur
- `Embarked` sütunu: 2 satır boş → mod (S) ile doldurulur
- `Fare`, `Age`, `SibSp`, `Parch` sütunlarında outlier bulunur

---

## Veritabanı Şeması

```sql
-- Yükleme geçmişi
CREATE TABLE upload_history (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    filename       TEXT,
    upload_time    TEXT,
    rows           INTEGER,
    columns        INTEGER,
    file_size_kb   REAL,
    missing_count  INTEGER,
    duplicate_count INTEGER
);

-- İşlem logları
CREATE TABLE preprocessing_logs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    upload_id  INTEGER,            -- upload_history'ye FK
    operation  TEXT,               -- "Otomatik İşleme", "Label Encoding" vb.
    details    TEXT,               -- JSON formatında detaylar
    applied_at TEXT                -- Tarih/saat
);
```

---

## Geliştirilebilecek Özellikler

- **Veri Ambarına Direkt Bağlantı** — PostgreSQL veya Snowflake'e temizlenmiş veriyi doğrudan yükleme
- **Şema Doğrulama** — Beklenen sütun tiplerini tanımla, veriyi buna göre kontrol et
- **Makine Öğrenmesi Entegrasyonu** — Temizlenen veri üzerinde basit model eğitimi
- **Batch İşleme** — Birden fazla dosyayı sıraya alarak işleme

---

*Proje — Data Warehouse Dersi | 2025–2026*
