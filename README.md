# Survey Feedback Dashboard (Python)

## Proje Hakkında

Bu proje, verilen `data.csv` dosyasındaki müşteri geri bildirimlerini incelemek ve yönetici seviyesinde hızlı bir şekilde analiz edebilmek için hazırlanmış bir dashboard uygulamasıdır.

Dashboard **Python ve Streamlit** kullanılarak geliştirilmiştir. Amaç, CSV formatındaki veriyi okuyup kullanıcıya filtrelenebilir ve görselleştirilebilir bir arayüz sunmaktır.

Uygulama sayesinde belirli bir survey veya kategori seçilerek geri bildirimler incelenebilir ve genel durum hakkında hızlı bir fikir edinilebilir.

---

# Kullanılan Teknolojiler

Bu projede aşağıdaki Python kütüphaneleri kullanılmıştır:

### Streamlit

Arayüz oluşturmak için kullanıldı.
Web geliştirme bilgisi gerektirmeden Python ile hızlı bir dashboard oluşturmayı sağlıyor.

### Pandas

CSV dosyasını okumak ve veri üzerinde filtreleme / analiz işlemleri yapmak için kullanıldı.

Örneğin:

* survey bazlı filtreleme
* kategori sayıları
* veri özetleri

### Plotly

Verileri grafik halinde göstermek için kullanıldı.
Dashboard içinde daha okunabilir grafikler oluşturmak için tercih edildi.

---

# Veri Seti

Proje içinde kullanılan veri `data.csv` dosyasında bulunmaktadır.

Bu dosyada her satır bir kullanıcı geri bildirimini temsil eder.

Örnek kolonlar:

* `survey_id` → geri bildirimin ait olduğu anket
* `sentiment` → geri bildirimin duygu analizi sonucu
* `action` → yapılması gereken aksiyon
* `confidence` → modelin güven skoru
* `severity` → problemin önem derecesi

Dashboard bu alanları kullanarak özet analizler üretir.

---

# Dashboard Özellikleri

Uygulamada aşağıdaki özellikler bulunmaktadır:

### Survey Filtreleme

Sol panelden belirli bir `survey_id` seçilerek sadece o ankete ait veriler görüntülenebilir.

### Sentiment Analizi

Verilerin duygu dağılımı grafik halinde gösterilir.

### Severity Analizi

Kullanıcı geri bildirimlerinin önem derecesine göre dağılımı görüntülenebilir.

### Veri Tablosu

Filtrelenmiş veri doğrudan tablo halinde incelenebilir.

### CSV İndirme

Filtrelenmiş veri CSV olarak indirilebilir.

---

# Projeyi Çalıştırma

Öncelikle gerekli kütüphaneler kurulmalıdır.

```bash
pip install -r requirements.txt
```

Daha sonra uygulama aşağıdaki komut ile çalıştırılabilir:

```bash
streamlit run app.py
```

Uygulama çalıştıktan sonra tarayıcıda şu adres açılacaktır:

```
http://localhost:8501
```

---

# Proje Yapısı

```
project_folder
│
├── app.py
├── data.csv
├── requirements.txt
└── README.md
```

### app.py

Dashboard uygulamasının ana dosyasıdır.

### data.csv

Analiz edilen veri seti.

### requirements.txt

Projede kullanılan Python kütüphaneleri.

### README.md

Projenin açıklamasını içerir.

---

# Not

Bu proje verilen case çalışması kapsamında hazırlanmıştır. Amaç CSV verisini analiz edebilecek basit ve anlaşılır bir dashboard geliştirmektir.
