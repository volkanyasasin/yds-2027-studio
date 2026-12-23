#!/usr/bin/env python3
"""
Download verified, publicly accessible ÖSYM YDS exams, Türkiye Geneli practice tests,
and institutional vocabulary/phrasal verb PDFs into categorized folders under pdfs/.
"""
from __future__ import annotations

import json
import ssl
import urllib.request
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
PDFS_DIR = BASE_DIR / "pdfs"

SOURCES = [
    # --- 1. ÖSYM YDS 2020-2026 (%10 Official Open Booklets) ---
    {
        "id": "osym-2026-yds2",
        "title": "ÖSYM 2026 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2026_YDS_2_Ingilizce_10pct.pdf",
        "year": 2026,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/web/2026/11/ngilizce-testi-ve-cevap-anahtari-10-o0p9zw-22132045.pdf",
    },
    {
        "id": "osym-2026-yds1",
        "title": "ÖSYM 2026 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2026_YDS_1_Ingilizce_10pct.pdf",
        "year": 2026,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2026/YDS-1/TSK/ing_yd1d05042026.pdf",
    },
    {
        "id": "osym-2025-yds2",
        "title": "ÖSYM 2025 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2025_YDS_2_Ingilizce_10pct.pdf",
        "year": 2025,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YDS-2/TSK/ingilizce_yd2d16112025.pdf",
    },
    {
        "id": "osym-2025-yds-ing",
        "title": "ÖSYM 2025 YDS-İngilizce Temmuz (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2025_YDS_Temmuz_Ingilizce_10pct.pdf",
        "year": 2025,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YDS-INGILIZCE/yds_ing_kitapcik05072025.pdf",
    },
    {
        "id": "osym-2025-yds1",
        "title": "ÖSYM 2025 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2025_YDS_1_Ingilizce_10pct.pdf",
        "year": 2025,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YDS-1/TSK/ing_yd1d09032025.pdf",
    },
    {
        "id": "osym-2024-yds2",
        "title": "ÖSYM 2024 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2024_YDS_2_Ingilizce_10pct.pdf",
        "year": 2024,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YDS-2/ingilizce_tskpd03112024.pdf",
    },
    {
        "id": "osym-2024-yds1",
        "title": "ÖSYM 2024 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2024_YDS_1_Ingilizce_10pct.pdf",
        "year": 2024,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YDS-1/ing_ydd24032024.pdf",
    },
    {
        "id": "osym-2023-yds2",
        "title": "ÖSYM 2023 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2023_YDS_2_Ingilizce_10pct.pdf",
        "year": 2023,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YDS-2/ingilizce_tsk_22102023.pdf",
    },
    {
        "id": "osym-2023-yds1",
        "title": "ÖSYM 2023 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2023_YDS_1_Ingilizce_10pct.pdf",
        "year": 2023,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YDS-1/ingilizce09042023.pdf",
    },
    {
        "id": "osym-2022-yds2",
        "title": "ÖSYM 2022 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2022_YDS_2_Ingilizce_10pct.pdf",
        "year": 2022,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YDS-2/ingilizce_tsk_23102022.pdf",
    },
    {
        "id": "osym-2022-yds1",
        "title": "ÖSYM 2022 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2022_YDS_1_Ingilizce_10pct.pdf",
        "year": 2022,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YDS-1/yds1_ingilizce_tsk_10042022.pdf",
    },
    {
        "id": "osym-2021-yds2",
        "title": "ÖSYM 2021 YDS/2 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2021_YDS_2_Ingilizce_10pct.pdf",
        "year": 2021,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YDS-2/ingilizce101012021.pdf",
    },
    {
        "id": "osym-2021-yds1",
        "title": "ÖSYM 2021 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2021_YDS_1_Ingilizce_10pct.pdf",
        "year": 2021,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YDS-1/ingilizce19042021.pdf",
    },
    {
        "id": "osym-2020-yds1",
        "title": "ÖSYM 2020 YDS/1 İngilizce (%10)",
        "category": "osym_2020_2026",
        "folder": "osym-yds-2020-2026",
        "filename": "2020_YDS_1_Ingilizce_10pct.pdf",
        "year": 2020,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YDS-1/ingilizce28092020.pdf",
    },

    # --- 2. ÖSYM YDS Arşiv 2013-2019 (Official Booklets on dokuman.osym.gov.tr) ---
    {
        "id": "osym-2019-yds3",
        "title": "ÖSYM 2019 YDS/3 İngilizce (%10)",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2019_YDS_3_Ingilizce.pdf",
        "year": 2019,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YDS-3/internetkitapcik02122019.pdf",
    },
    {
        "id": "osym-2019-yds2",
        "title": "ÖSYM 2019 YDS/2 İngilizce (%10)",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2019_YDS_2_Ingilizce.pdf",
        "year": 2019,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YDS-2/ingilizce10092019.pdf",
    },
    {
        "id": "osym-2019-yds1",
        "title": "ÖSYM 2019 YDS/1 İngilizce (%10)",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2019_YDS_1_Ingilizce.pdf",
        "year": 2019,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YDS-1/ingilizce26032019.pdf",
    },
    {
        "id": "osym-2018-yds3",
        "title": "ÖSYM 2018 YDS/3 İngilizce (%10)",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2018_YDS_3_Ingilizce.pdf",
        "year": 2018,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2018/YDS-3/internetkitapcigi04122018.pdf",
    },
    {
        "id": "osym-2018-sonbahar",
        "title": "ÖSYM 2018 Sonbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2018_YDS_Sonbahar_Ingilizce.pdf",
        "year": 2018,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2018/YDSSONBAHAR/Ingilizce11092018.pdf",
    },
    {
        "id": "osym-2018-ilkbahar",
        "title": "ÖSYM 2018 İlkbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2018_YDS_Ilkbahar_Ingilizce.pdf",
        "year": 2018,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2018/YDSILKBAHAR/INGILIZCE03042018.pdf",
    },
    {
        "id": "osym-2017-sonbahar",
        "title": "ÖSYM 2017 Sonbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2017_YDS_Sonbahar_Ingilizce.pdf",
        "year": 2017,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2017/YDSSONBAHAR/INGILIZCE19092017.pdf",
    },
    {
        "id": "osym-2017-ilkbahar",
        "title": "ÖSYM 2017 İlkbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2017_YDS_Ilkbahar_Ingilizce.pdf",
        "year": 2017,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2017/YDSILKBAHAR/INGILIZCE04042017.pdf",
    },
    {
        "id": "osym-2016-ilkbahar",
        "title": "ÖSYM 2016 İlkbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2016_YDS_Ilkbahar_Ingilizce.pdf",
        "year": 2016,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/YDSILKBAHAR/Ingilizce28032016.pdf",
    },
    {
        "id": "osym-2015-sonbahar",
        "title": "ÖSYM 2015 Sonbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2015_YDS_Sonbahar_Ingilizce.pdf",
        "year": 2015,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/YDSSONBAHAR/IngilizceYDSSONBAHAR14092015.pdf",
    },
    {
        "id": "osym-2015-ilkbahar",
        "title": "ÖSYM 2015 İlkbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2015_YDS_Ilkbahar_Ingilizce.pdf",
        "year": 2015,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/YDS/ILKBAHAR/KITAP/2015_1_INGILIZCE.pdf",
    },
    {
        "id": "osym-2014-sonbahar",
        "title": "ÖSYM 2014 Sonbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2014_YDS_Sonbahar_Ingilizce.pdf",
        "year": 2014,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2014/YDS/sonbahar/iNGiLiZCE17092014.pdf",
    },
    {
        "id": "osym-2014-ilkbahar",
        "title": "ÖSYM 2014 İlkbahar YDS İngilizce",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2014_YDS_Ilkbahar_Ingilizce.pdf",
        "year": 2014,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/pdfdokuman/2014/YDS/YDS_2014_NISAN_INGILIZCE.pdf",
    },
    {
        "id": "osym-2013-sonbahar",
        "title": "ÖSYM 2013 Sonbahar YDS İngilizce (Tam Kitapçık)",
        "category": "osym_arsiv",
        "folder": "osym-yds-arsiv-2013-2019",
        "filename": "2013_YDS_Sonbahar_Ingilizce_Tam.pdf",
        "year": 2013,
        "provider": "ÖSYM",
        "url": "https://dokuman.osym.gov.tr/web/eskidosyalar/2450.pdf",
    },

    # --- 3. Türkiye Geneli & Kurumsal Deneme Sınavları ---
    {
        "id": "ankaradil-tg-2021",
        "title": "Ankara Dil Türkiye Geneli YDS Denemesi (80 Soru)",
        "category": "turkiye_geneli_deneme",
        "folder": "turkiye-geneli-denemeler",
        "filename": "AnkaraDil_Turkiye_Geneli_YDS_Denemesi.pdf",
        "year": 2021,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/blog/content/files/2025/02/18-N-SAN-2021-DENEME.pdf",
    },
    {
        "id": "ankaradil-eyds-mini-2025",
        "title": "Ankara Dil e-YDS Mini Deneme (40 Soru)",
        "category": "turkiye_geneli_deneme",
        "folder": "turkiye-geneli-denemeler",
        "filename": "AnkaraDil_eYDS_40_Soruluk_Mini_Deneme.pdf",
        "year": 2025,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/blog/content/files/2025/12/eyds-mini-deneme.pdf",
    },
    {
        "id": "ankaradil-yokdil-sosyal",
        "title": "Ankara Dil YÖKDİL Sosyal Deneme Sınavı",
        "category": "turkiye_geneli_deneme",
        "folder": "turkiye-geneli-denemeler",
        "filename": "AnkaraDil_YOKDIL_Sosyal_Deneme.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://storage.googleapis.com/ankaradil/U%CC%88cretsiz%20YO%CC%88KDI%CC%87L%20Sosyal%20DENEME.pdf",
    },
    {
        "id": "ankaradil-yokdil-fen",
        "title": "Ankara Dil YÖKDİL Fen Deneme Sınavı",
        "category": "turkiye_geneli_deneme",
        "folder": "turkiye-geneli-denemeler",
        "filename": "AnkaraDil_YOKDIL_Fen_Deneme.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://storage.googleapis.com/ankaradil/U%CC%88cretsiz%20YO%CC%88KDI%CC%87L%20Fen%20DENEME.pdf",
    },
    {
        "id": "ankaradil-yokdil-saglik",
        "title": "Ankara Dil YÖKDİL Sağlık Deneme Sınavı",
        "category": "turkiye_geneli_deneme",
        "folder": "turkiye-geneli-denemeler",
        "filename": "AnkaraDil_YOKDIL_Saglik_Deneme.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://storage.googleapis.com/ankaradil/U%CC%88cretsiz%20YO%CC%88KDI%CC%87L%20Sag%CC%86l%C4%B1k%20DENEME.pdf",
    },

    # --- 4. Kurumsal Kelime, Fiil, Sıfat, İsim & Phrasal Verb Listeleri ---
    {
        "id": "ankaradil-yds-kelime-listesi",
        "title": "Ankara Dil YDS Kelime Listesi (35 Sayfa)",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AnkaraDil_YDS_Kelime_Listesi.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/yds_kelime.pdf",
    },
    {
        "id": "akindil-essential-vocab-01",
        "title": "Akın Dil Essential Vocabulary Set-01 (Örnek)",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AkinDil_Essential_Vocabulary_Set01.pdf",
        "year": 2024,
        "provider": "Akın Dil (yds.net)",
        "url": "https://yds.net/storage/2024/09/24/essential-vocabulary-set-01-ornek-sayfalar.pdf",
    },
    {
        "id": "akindil-essential-vocab-02",
        "title": "Akın Dil Essential Vocabulary Set-02 (Örnek)",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AkinDil_Essential_Vocabulary_Set02.pdf",
        "year": 2024,
        "provider": "Akın Dil (yds.net)",
        "url": "https://yds.net/storage/2024/09/24/essential-vocabulary-set-02-ornek-sayfalar-1727170559-10.pdf",
    },
    {
        "id": "preprise-en-sik-150",
        "title": "Preprise YDS En Sık Çıkan 150 Kelime",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_01_En_Sik_150_Kelime.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_01_En_Sik_150_Kelime.pdf",
    },
    {
        "id": "preprise-kelime-sorulari",
        "title": "Preprise YDS Kelime Soruları Analizi",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_02_Kelime_Sorulari.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_02_Kelime_Sorulari.pdf",
    },
    {
        "id": "preprise-akademik-fiiller",
        "title": "Preprise YDS Akademik Fiiller",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_03_Akademik_Fiiller.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_03_Akademik_Fiiller.pdf",
    },
    {
        "id": "preprise-b2-kelimeler",
        "title": "Preprise YDS B2 Akademik Kelimeler",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_04_B2_Kelimeler.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_04_B2_Kelimeler.pdf",
    },
    {
        "id": "preprise-phrasal-verbs",
        "title": "Preprise YDS Phrasal Verbs",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_05_Phrasal_Verbs.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_05_Phrasal_Verbs.pdf",
    },
    {
        "id": "preprise-baglaclar",
        "title": "Preprise YDS Bağlaçlar",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_06_Baglaclar.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_06_Baglaclar.pdf",
    },
    {
        "id": "preprise-poster",
        "title": "Preprise YDS Poster (17 Sınavda En Sık Kelimeler)",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "Preprise_YDS_Poster_17_Sinavda_16_Kelime.pdf",
        "year": 2025,
        "provider": "Preprise",
        "url": "https://www.preprise.com.tr/pdf/Preprise_YDS_Poster_17_Sinavda_16_Kelime.pdf",
    },
    {
        "id": "ankaradil-yokdil-sosyal-kelime",
        "title": "Ankara Dil YÖKDİL Sosyal Kelime Listesi",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AnkaraDil_YOKDIL_Sosyal_Kelime_Listesi.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/yokdil_sosyal.pdf",
    },
    {
        "id": "ankaradil-yokdil-fen-kelime",
        "title": "Ankara Dil YÖKDİL Fen Kelime Listesi",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AnkaraDil_YOKDIL_Fen_Kelime_Listesi.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/yokdil_fen.pdf",
    },
    {
        "id": "ankaradil-yokdil-saglik-kelime",
        "title": "Ankara Dil YÖKDİL Sağlık Kelime Listesi",
        "category": "kelime_listeleri",
        "folder": "kelime-ve-phrasal-verb-listeleri",
        "filename": "AnkaraDil_YOKDIL_Saglik_Kelime_Listesi.pdf",
        "year": 2024,
        "provider": "Ankara Dil Akademisi",
        "url": "https://www.ankaradil.com/yokdil_saglik.pdf",
    },

    # --- 5. ÖSYM YÖKDİL 2019-2026 (%10 Official Booklets: Fen, Sağlık, Sosyal) ---
    {"id": "yokdil-2026-2-fen", "title": "ÖSYM 2026 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_2_Fen.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/web/2026/8/ngilizce-fen-bilimleri-testi-ve-cevap-anahtari-10-4ehn8t-09134606.pdf"},
    {"id": "yokdil-2026-2-sag", "title": "ÖSYM 2026 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_2_Saglik.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/web/2026/8/ngilizce-saglik-bilimleri-testi-ve-cevap-anahtari-10-66hydo-09134606.pdf"},
    {"id": "yokdil-2026-2-sos", "title": "ÖSYM 2026 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_2_Sosyal.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/web/2026/8/ngilizce-sosyal-bilimler-testi-ve-cevap-anahtari-10-8eh7a1-09134606.pdf"},
    {"id": "yokdil-2026-1-fen", "title": "ÖSYM 2026 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_1_Fen.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2026/YOKDIL-1/ing_fenbil08032026.pdf"},
    {"id": "yokdil-2026-1-sag", "title": "ÖSYM 2026 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_1_Saglik.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2026/YOKDIL-1/ingsaglik08032026.pdf"},
    {"id": "yokdil-2026-1-sos", "title": "ÖSYM 2026 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2026_YOKDIL_1_Sosyal.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2026/YOKDIL-1/ingsosbil08032026.pdf"},
    {"id": "yokdil-2025-2-fen", "title": "ÖSYM 2025 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2025_YOKDIL_2_Fen.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YOKDIL-2/TSK/ingilizce-fen_ykdl2d27072025.pdf"},
    {"id": "yokdil-2025-2-sos", "title": "ÖSYM 2025 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2025_YOKDIL_2_Sosyal.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YOKDIL-2/TSK/ingilizce-sosyal_ykdl2d27072025.pdf"},
    {"id": "yokdil-2025-1-fen", "title": "ÖSYM 2025 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2025_YOKDIL_1_Fen.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YOKDIL-1/ing_fen_bil16022025.pdf"},
    {"id": "yokdil-2025-1-sag", "title": "ÖSYM 2025 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2025_YOKDIL_1_Saglik.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YOKDIL-1/ing_saglik16022025.pdf"},
    {"id": "yokdil-2025-1-sos", "title": "ÖSYM 2025 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2025_YOKDIL_1_Sosyal.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YOKDIL-1/ing_sos_bil16022025.pdf"},
    {"id": "yokdil-2024-2-fen", "title": "ÖSYM 2024 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_2_Fen.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-2/ing-fen11082024.pdf"},
    {"id": "yokdil-2024-2-sag", "title": "ÖSYM 2024 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_2_Saglik.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-2/ing-saglik11082024.pdf"},
    {"id": "yokdil-2024-2-sos", "title": "ÖSYM 2024 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_2_Sosyal.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-2/ing-sosyal11082024.pdf"},
    {"id": "yokdil-2024-1-fen", "title": "ÖSYM 2024 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_1_Fen.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-1/ing_fen_bil25022024.pdf"},
    {"id": "yokdil-2024-1-sag", "title": "ÖSYM 2024 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_1_Saglik.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-1/ing_saglik25022024.pdf"},
    {"id": "yokdil-2024-1-sos", "title": "ÖSYM 2024 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2024_YOKDIL_1_Sosyal.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YOKDIL-1/ing_sos_bil25022024.pdf"},
    {"id": "yokdil-2023-2-fen", "title": "ÖSYM 2023 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_2_Fen.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-2/ingfb-df_27082023.pdf"},
    {"id": "yokdil-2023-2-sag", "title": "ÖSYM 2023 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_2_Saglik.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-2/ingsagb-dsag_27082023.pdf"},
    {"id": "yokdil-2023-2-sos", "title": "ÖSYM 2023 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_2_Sosyal.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-2/ingsb-ds_27082023.pdf"},
    {"id": "yokdil-2023-1-fen", "title": "ÖSYM 2023 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_1_Fen.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-1/ingilizce_fen_bilimleri26032023.pdf"},
    {"id": "yokdil-2023-1-sag", "title": "ÖSYM 2023 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_1_Saglik.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-1/ingilizce_saglik26032023.pdf"},
    {"id": "yokdil-2023-1-sos", "title": "ÖSYM 2023 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2023_YOKDIL_1_Sosyal.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YOKDIL-1/ingilizce_sosyal_bilimler26032023.pdf"},
    {"id": "yokdil-2022-2-fen", "title": "ÖSYM 2022 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_2_Fen.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-2/yokdil_ingilizce_fenbilimleri_28082022.pdf"},
    {"id": "yokdil-2022-2-sag", "title": "ÖSYM 2022 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_2_Saglik.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-2/yokdil_ingilizce_saglikbilimleri_28082022.pdf"},
    {"id": "yokdil-2022-2-sos", "title": "ÖSYM 2022 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_2_Sosyal.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-2/yokdil_ingilizce_sosyalbilimler_28082022.pdf"},
    {"id": "yokdil-2022-1-fen", "title": "ÖSYM 2022 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_1_Fen.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-1/yokdil1_ingilizce_fen_bilimleri.pdf"},
    {"id": "yokdil-2022-1-sag", "title": "ÖSYM 2022 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_1_Saglik.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-1/yokdil1_ingilizce_saglik.pdf"},
    {"id": "yokdil-2022-1-sos", "title": "ÖSYM 2022 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2022_YOKDIL_1_Sosyal.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YOKDIL-1/yokdil1_ingilizce_sosyal_bilimler.pdf"},
    {"id": "yokdil-2021-2-fen", "title": "ÖSYM 2021 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_2_Fen.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDIL-2/ingilizcefen29082021.pdf"},
    {"id": "yokdil-2021-2-sag", "title": "ÖSYM 2021 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_2_Saglik.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDIL-2/ingilizcesaglik29082021.pdf"},
    {"id": "yokdil-2021-2-sos", "title": "ÖSYM 2021 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_2_Sosyal.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDIL-2/ingilizcesosyal29082021.pdf"},
    {"id": "yokdil-2021-1-fen", "title": "ÖSYM 2021 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_1_Fen.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDILDONEM1/feningilizce29032021.pdf"},
    {"id": "yokdil-2021-1-sag", "title": "ÖSYM 2021 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_1_Saglik.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDILDONEM1/saglikingilizce29032021.pdf"},
    {"id": "yokdil-2021-1-sos", "title": "ÖSYM 2021 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2021_YOKDIL_1_Sosyal.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YOKDILDONEM1/sosyalingilizce29032021.pdf"},
    {"id": "yokdil-2020-2-fen", "title": "ÖSYM 2020 YÖKDİL/2 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_2_Fen.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-2/ingilizcefen01032021.pdf"},
    {"id": "yokdil-2020-2-sag", "title": "ÖSYM 2020 YÖKDİL/2 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_2_Saglik.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-2/ingilizcesaglik01032021.pdf"},
    {"id": "yokdil-2020-2-sos", "title": "ÖSYM 2020 YÖKDİL/2 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_2_Sosyal.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-2/ingilizcesosyal01032021.pdf"},
    {"id": "yokdil-2020-1-fen", "title": "ÖSYM 2020 YÖKDİL/1 Fen Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_1_Fen.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-1/feningilizce02032020.pdf"},
    {"id": "yokdil-2020-1-sag", "title": "ÖSYM 2020 YÖKDİL/1 Sağlık Bilimleri (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_1_Saglik.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-1/saglikingilizce02032020.pdf"},
    {"id": "yokdil-2020-1-sos", "title": "ÖSYM 2020 YÖKDİL/1 Sosyal Bilimler (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2020_YOKDIL_1_Sosyal.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YOKDIL-1/sosyalingilizce02032020.pdf"},
    {"id": "yokdil-2019-2-fen", "title": "ÖSYM 2019 Sonbahar YÖKDİL Fen (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2019_YOKDIL_Sonbahar_Fen.pdf", "year": 2019, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YOKDIL/Sonbahar/ingilizcefen04112019.pdf"},
    {"id": "yokdil-2019-2-sag", "title": "ÖSYM 2019 Sonbahar YÖKDİL Sağlık (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2019_YOKDIL_Sonbahar_Saglik.pdf", "year": 2019, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YOKDIL/Sonbahar/ingilizcesaglik04112019.pdf"},
    {"id": "yokdil-2019-2-sos", "title": "ÖSYM 2019 Sonbahar YÖKDİL Sosyal (%10)", "category": "osym_yokdil", "folder": "osym-yokdil-2019-2026", "filename": "2019_YOKDIL_Sonbahar_Sosyal.pdf", "year": 2019, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YOKDIL/Sonbahar/ingilizcesosyal04112019.pdf"},

    # --- 6. ÖSYM e-YDS 2015-2016 (%10 Official Booklets) ---
    {"id": "eyds-2016-8", "title": "ÖSYM e-YDS 2016/8 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_8.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/e-YDS_2016InternetKitapcigi20082016.pdf"},
    {"id": "eyds-2016-6", "title": "ÖSYM e-YDS 2016/6 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_6.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/e-YDS_2016InternetKitapcigi11062016.pdf"},
    {"id": "eyds-2016-5", "title": "ÖSYM e-YDS 2016/5 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_5.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/e-YDS_2016InternetKitapcigi14052016.pdf"},
    {"id": "eyds-2016-4", "title": "ÖSYM e-YDS 2016/4 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_4.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/2016_4InternetKitapcigi20160416.pdf"},
    {"id": "eyds-2016-3", "title": "ÖSYM e-YDS 2016/3 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_3.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/2016_3InternetKitapcigi12032016.pdf"},
    {"id": "eyds-2016-1", "title": "ÖSYM e-YDS 2016/1 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2016_1.pdf", "year": 2016, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2016/e-YDS/e-YDS_2016InternetKitapcigi23012016.pdf"},
    {"id": "eyds-2015-10", "title": "ÖSYM e-YDS 2015/10 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_10.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS2015_10INTERNETKITAPCIGI17102015.pdf"},
    {"id": "eyds-2015-9", "title": "ÖSYM e-YDS 2015/9 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_9.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS_09INTERNETKITAPCIGI19092015.pdf"},
    {"id": "eyds-2015-8", "title": "ÖSYM e-YDS 2015/8 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_8.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS_INTERNETKITAPCIGI22082015.pdf"},
    {"id": "eyds-2015-7", "title": "ÖSYM e-YDS 2015/7 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_7.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS_2015_07_INTERNETKITAPCIGI25072015.pdf"},
    {"id": "eyds-2015-6", "title": "ÖSYM e-YDS 2015/6 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_6.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS_2015_06_INTERNETKITAPCIGI27062015.pdf"},
    {"id": "eyds-2015-5", "title": "ÖSYM e-YDS 2015/5 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_5.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/EYDS_INTERNETKITAPCIGI16052015.pdf"},
    {"id": "eyds-2015-2", "title": "ÖSYM e-YDS 2015/2 İngilizce (%10)", "category": "osym_arsiv", "folder": "osym-eyds-2015-2016", "filename": "eYDS_2015_2.pdf", "year": 2015, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2015/e-YDS/InternetKitapcigi21022015.pdf"},

    # --- 7. ÖSYM YDT (YKS Yabancı Dil Testi 2018-2026 — %100 Tam Kitapçıklar) ---
    {"id": "ydt-2026", "title": "ÖSYM 2026 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2026_YDT_Ingilizce_Tam.pdf", "year": 2026, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2026/YKS/TSK/ydt_ing_2026_kitapcik_Di55.pdf"},
    {"id": "ydt-2025", "title": "ÖSYM 2025 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2025_YDT_Ingilizce_Tam.pdf", "year": 2025, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2025/YKS/TSK/yks_ydt_ing_2025_kitapcik_Si42.pdf"},
    {"id": "ydt-2024", "title": "ÖSYM 2024 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2024_YDT_Ingilizce_Tam.pdf", "year": 2024, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2024/YKS/TSK/yks_ydt_ing_2024_kitapcik_Sp865a.pdf"},
    {"id": "ydt-2023", "title": "ÖSYM 2023 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2023_YDT_Ingilizce_Tam.pdf", "year": 2023, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2023/YKS/TSK/yks_ydt_ing_2023_kitapcik_Sp72a.pdf"},
    {"id": "ydt-2022", "title": "ÖSYM 2022 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2022_YDT_Ingilizce_Tam.pdf", "year": 2022, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2022/YKS/TSK/yks_2022_ydt_ingilizce.pdf"},
    {"id": "ydt-2021", "title": "ÖSYM 2021 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2021_YDT_Ingilizce_Tam.pdf", "year": 2021, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2021/YKS/TSK/ydt_ingilizce_yks_2021.pdf"},
    {"id": "ydt-2020", "title": "ÖSYM 2020 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2020_YDT_Ingilizce_Tam.pdf", "year": 2020, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2020/YKS/TSK/ydt_ingilizce_yks_2020.pdf"},
    {"id": "ydt-2019", "title": "ÖSYM 2019 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2019_YDT_Ingilizce_Tam.pdf", "year": 2019, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2019/YKS/TSK/ydt_ingilizce_yks_2019_web.pdf"},
    {"id": "ydt-2018", "title": "ÖSYM 2018 YDT İngilizce (Tam Kitapçık)", "category": "osym_ydt", "folder": "osym-ydt-2018-2026", "filename": "2018_YDT_Ingilizce_Tam.pdf", "year": 2018, "provider": "ÖSYM", "url": "https://dokuman.osym.gov.tr/pdfdokuman/2018/YKS/YDTING01072018.pdf"},
]


def main() -> None:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
    }

    manifest = []
    ok_count = 0
    fail_count = 0

    for item in SOURCES:
        out_dir = PDFS_DIR / item["folder"]
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / item["filename"]

        entry = dict(item)
        entry["local_path"] = str(dest.relative_to(BASE_DIR))

        try:
            if not dest.exists() or dest.stat().st_size < 1024:
                req = urllib.request.Request(item["url"], headers=headers)
                with urllib.request.urlopen(req, timeout=25, context=ctx) as resp:
                    data = resp.read()
                if not data.startswith(b"%PDF"):
                    raise ValueError(f"Not a PDF response (starts with {data[:20]!r})")
                dest.write_bytes(data)

            reader = PdfReader(str(dest))
            entry["status"] = "ok"
            entry["pages"] = len(reader.pages)
            entry["size_bytes"] = dest.stat().st_size
            ok_count += 1
            print(f"[OK] {item['filename']} ({entry['pages']} pages, {entry['size_bytes']//1024} KB)")
        except Exception as exc:
            if dest.exists() and not dest.read_bytes().startswith(b"%PDF"):
                dest.unlink()
            entry["status"] = "error"
            entry["error"] = str(exc)
            fail_count += 1
            print(f"[ERR] {item['filename']}: {exc}")

        manifest.append(entry)

    readme_drop = PDFS_DIR / "kendi-eklediklerim" / "README.txt"
    readme_drop.parent.mkdir(parents=True, exist_ok=True)
    readme_drop.write_text(
        "KENDİ EKLEDİKLERİM KLASÖRÜ\n"
        "==========================\n\n"
        "1) ÖSYM AİS (ais.osym.gov.tr) hesabınızla giriş yapıp indirdiğiniz %100 tam YDS PDF'lerini,\n"
        "2) Remzi Hoca (remzihoca.com/ucretsiz-kaynaklar) ücretsiz üyeliğinizle indirdiğiniz\n"
        "   Fiil, Sıfat, İsim, Zarf ve Phrasal Verb PDF'lerini,\n"
        "3) Modadil / Akın Dil / İrem vb. Türkiye Geneli Deneme PDF'lerini\n\n"
        "bu klasöre kopyalayın ve proje kök dizininde şu komutu çalıştırın:\n"
        "  .venv/bin/python scripts/analyze_pdfs.py\n\n"
        "Tüm yeni PDF'ler otomatik olarak taranır, frekanslar ve web arayüzü güncellenir!\n",
        encoding="utf-8",
    )

    manifest_path = PDFS_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSummary: {ok_count} downloaded/verified, {fail_count} failed. Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
