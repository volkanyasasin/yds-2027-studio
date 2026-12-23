# YDS 2027 Studio — Çıkmış Sorular, Denemeler ve En Çok Çıkan Kelime Analizi

Nisan 2027 YDS hazırlığı için açık erişimli ÖSYM YDS kitapçıkları (2020–2026 ve 2013–2019 arşivi), Türkiye Geneli / kurumsal deneme sınavları ve akademik kelime listelerinden derlenen **frekans odaklı** kelime sınıflandırma ve çalışma arayüzü.

## Klasör Yapısı

```text
yds-master/
├── pdfs/
│   ├── osym-yds-2020-2026/            # ÖSYM resmî %10 YDS İngilizce kitapçıkları (2020–2026)
│   ├── osym-yds-arsiv-2013-2019/      # ÖSYM arşiv YDS İngilizce kitapçıkları
│   ├── turkiye-geneli-denemeler/      # Ankara Dil Türkiye Geneli YDS, e-YDS ve YÖKDİL denemeleri
│   ├── kelime-ve-phrasal-verb-listeleri/ # Ankara Dil, Akın Dil, Preprise kelime & phrasal verb PDF'leri
│   ├── kendi-eklediklerim/            # Kendi ÖSYM AİS / Remzi Hoca PDF'lerinizi ekleyebileceğiniz klasör
│   └── manifest.json
├── scripts/
│   ├── download_pdfs.py               # Açık erişimli PDF'leri indirir ve doğrular
│   └── analyze_pdfs.py                # Tüm PDF'leri tarayıp frekans + tasnif JSON'ını üretir
└── web/                               # Apple tasarım diline sahip React + TypeScript + Vite arayüzü
```

## Kendi PDF'lerinizi Ekleyip Analizi Güncelleme

ÖSYM AİS (`ais.osym.gov.tr`) hesabınızdan indirdiğiniz tam kitapçıkları veya Remzi Hoca (`remzihoca.com/ucretsiz-kaynaklar`) ücretsiz üyeliğinizle indirdiğiniz Fiil / Sıfat / Phrasal Verb PDF'lerini `pdfs/kendi-eklediklerim/` klasörüne koyun ve şu komutu çalıştırın:

```bash
.venv/bin/python scripts/analyze_pdfs.py
```

Bu komut `web/src/data/yds_data.json` dosyasını tüm yeni verilerle otomatik olarak günceller.

## Yerel Çalıştırma ve GitHub Pages Yayını

```bash
cd web
npm install
npm run dev
```

GitHub'a push ettiğinizde `.github/workflows/deploy.yml` iş akışı `web/dist` çıktısını otomatik olarak GitHub Pages üzerinden yayınlar (Repo ayarlarından `Settings > Pages > Source: GitHub Actions` seçmeniz yeterlidir).

> **Not:** Telif hakları nedeniyle kendi ÖSYM AİS hesabınızdan indirdiğiniz kişisel tam kitapçıkları herkese açık bir GitHub reposuna yüklememeniz önerilir (`pdfs/kendi-eklediklerim/*.pdf` varsayılan `.gitignore` içinde tutulabilir).
