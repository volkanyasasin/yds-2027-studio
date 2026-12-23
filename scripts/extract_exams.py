#!/usr/bin/env python3
"""
Extract authentic, verified YDS & Deneme exam questions with their A-E options,
section passages (for Cloze & Reading), question categories, and verified answers
from the downloaded ÖSYM (2018-2026) and Ankara Dil PDFs into web/src/data/yds_exams.json.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pdfplumber

BASE_DIR = Path(__file__).resolve().parent.parent
PDFS_DIR = BASE_DIR / "pdfs"
OUT_EXAMS = BASE_DIR / "web" / "src" / "data" / "yds_exams.json"

PARTICLES = {
    "up", "down", "in", "out", "on", "off", "over", "under", "away", "back",
    "into", "onto", "through", "across", "along", "around", "about", "for",
    "from", "to", "with", "of", "at", "by", "after", "against", "upon",
}

CATEGORY_META = {
    "kelime": "Doğru Kelime Bulma",
    "phrasal": "Phrasal Verb Bulma",
    "gramer_baglac": "Boşluk Doldurma (Dilbilgisi, Edat & Bağlaç)",
    "cloze": "Cloze Test (Paragraf Boşluk Doldurma)",
    "cumle_tamamlama": "Cümle Tamamlama",
    "ceviri": "Çeviri (İngilizce ↔ Türkçe)",
    "okuma": "Okuma Parçası (Reading)",
    "diyalog": "Diyalog Tamamlama",
    "yakin_anlam": "Yakın Anlam (Restatement)",
    "paragraf_tamamlama": "Paragraf Tamamlama",
    "anlam_bozan": "Anlam Bozan Cümleyi Bulma",
}


def clean_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def extract_two_col_pages(pdf_path: Path) -> list[str]:
    """Read each page left-column then right-column for clean ÖSYM/Deneme text order."""
    pages_txt: list[str] = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for pg in pdf.pages:
            w, h = pg.width, pg.height
            # Check if answer key page at the end (full width works better for columns of numbers)
            raw_full = pg.extract_text() or ""
            if "CEVAP ANAHTARI" in raw_full.upper() or ("YABANCI DİL TESTİ (YDT)" in raw_full.upper() and "1." in raw_full and "A)" not in raw_full):
                pages_txt.append(raw_full)
                continue
            left = pg.crop((0, 0, w * 0.5, h)).extract_text() or ""
            right = pg.crop((w * 0.5, 0, w, h)).extract_text() or ""
            combined = (left + "\n" + right).strip()
            pages_txt.append(combined)
    return pages_txt


def parse_answer_key(last_pages_text: str) -> dict[int, str]:
    ans: dict[int, str] = {}
    for m in re.finditer(r"\b(\d{1,2})\s*\.\s*([A-E])\b", last_pages_text):
        ans[int(m.group(1))] = m.group(2)
    return ans


NON_VERB_STARTS = {
    "in", "on", "at", "by", "for", "from", "to", "of", "with", "into", "onto",
    "upon", "over", "under", "about", "after", "before", "between", "through",
    "during", "against", "without", "within", "around", "across", "along",
    "as", "than", "that", "which", "who", "whose", "where", "when", "while",
}


def is_phrasal_options(opts: dict[str, str]) -> bool:
    vals = [v.strip().lower() for v in opts.values()]
    hits = 0
    for v in vals:
        if "/" in v:
            return False
        parts = v.split()
        if (
            2 <= len(parts) <= 3
            and parts[0] not in NON_VERB_STARTS
            and all(p.isalpha() for p in parts)
            and any(p in PARTICLES for p in parts[1:])
        ):
            hits += 1
    return hits >= 4


def is_vocab_options(opts: dict[str, str]) -> bool:
    vals = [v.strip() for v in opts.values()]
    return all(len(v.split()) == 1 and v.isalpha() for v in vals)


def detect_section_category(header_text: str, qnum: int, opts: dict[str, str], is_yokdil: bool, is_mini: bool) -> str:
    h = header_text.lower()
    if "anlam bütünlüğünü bozan" in h or "irrelevant" in h:
        return "anlam_bozan"
    if "anlam bütünlüğünü sağlamak" in h or "missing part of the passage" in h:
        return "paragraf_tamamlama"
    if "rephrased" in h or "anlamca en yakın olan cümleyi" in h or "closest in meaning" in h:
        return "yakin_anlam"
    if "dialogue" in h or "karşılıklı konuşmanın" in h:
        return "diyalog"
    if "translation" in h or "türkçe cümleyi" in h or "ingilizce cümleyi" in h:
        return "ceviri"
    if "complete the given sentence" in h or "verilen cümleyi uygun" in h:
        return "cumle_tamamlama"
    if "parçaya göre" in h or "answer these questions according to the passage" in h:
        return "okuma"
    if "fill the spaces in the passage" in h or "numaralanmış yerlere" in h:
        return "cloze"

    # Fallback based on option shape & exam numbering
    if is_phrasal_options(opts):
        return "phrasal"
    if qnum <= 6 and is_vocab_options(opts):
        return "kelime"
    if not is_yokdil and not is_mini:
        if qnum <= 6:
            return "kelime"
        if qnum <= 16:
            return "gramer_baglac"
        if qnum <= 26:
            return "cloze"
        if qnum <= 36:
            return "cumle_tamamlama"
        if qnum <= 42:
            return "ceviri"
        if qnum <= 62:
            return "okuma"
        if qnum <= 67:
            return "diyalog"
        if qnum <= 71:
            return "yakin_anlam"
        if qnum <= 75:
            return "paragraf_tamamlama"
        return "anlam_bozan"
    if is_yokdil:
        if qnum <= 20:
            return "gramer_baglac"
        if qnum <= 30:
            return "cloze"
        if qnum <= 41:
            return "cumle_tamamlama"
        if qnum <= 53:
            return "ceviri"
        if qnum <= 59:
            return "paragraf_tamamlama"
        if qnum <= 65:
            return "anlam_bozan"
        return "okuma"
    return "gramer_baglac"


def parse_options_block(opt_block: str) -> dict[str, str] | None:
    """Parse A) ... B) ... C) ... D) ... E) ... cleanly."""
    # Remove trailing DOĞRU CEVAP or page footer
    cleaned = re.split(r"DOĞRU CEVAP\s*:|Go on to the next page|CEVAP ANAHTARI", opt_block, flags=re.I)[0]
    matches = list(re.finditer(r"(?:^|\s)([A-E])\)\s*", cleaned))
    if len(matches) < 5:
        return None
    # Take the first sequence A, B, C, D, E
    by_letter: dict[str, str] = {}
    for idx, m in enumerate(matches):
        letter = m.group(1)
        if letter in by_letter:
            continue
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
        val = clean_ws(cleaned[start:end])
        # Strip trailing page number, ÖSYM watermark letter, or AnkaraDil footer
        val = re.sub(r"\s*(?:\d+\s*)?(?:ankaradil\.com|ANKARA\s*DİL\s*AKADEMİSİ|Ücretsiz YÖKDİL|Sosyal DENEME|Fen DENEME|Sağlık DENEME).*$", "", val, flags=re.I).strip()
        val = re.sub(r"\s+(?:\d{1,2}|[A-Z])$", "", val).strip()
        if val:
            by_letter[letter] = val
    if set(by_letter.keys()) != {"A", "B", "C", "D", "E"}:
        return None
    return by_letter


def extract_exam_from_pdf(pdf_path: Path, title: str, year: int, provider: str, is_osym: bool) -> list[dict[str, Any]]:
    pages_txt = extract_two_col_pages(pdf_path)
    full_raw = "\n".join(pages_txt)

    # Strip recurring headers/footers like "2026-YDS/2/ENGLISH", "TEST OF ENGLISH", "Go on to the next page.", isolated page numbers
    lines_clean: list[str] = []
    for ln in full_raw.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^\d{4}-(?:YDS|YÖKDİL|YDT)[/\wİ]*$", s, re.I):
            continue
        if re.match(r"^(?:TEST OF ENGLISH|This test consists of \d+ questions\.|Go on to the next page\.?)$", s, re.I):
            continue
        if re.match(r"^\d{1,2}\s+Go on to the next page\.?$", s, re.I):
            continue
        if re.match(r"^Bu testlerin her hakkı saklıdır", s, re.I):
            continue
        if re.search(r"ankaradil\.com|ANKARA\s*DİL\s*AKADEMİSİ|Ücretsiz YÖKDİL|Sosyal DENEME|Fen DENEME|Sağlık DENEME|YDS DENEMESİ", s, re.I):
            continue
        if re.match(r"^\d{1,2}$", s):
            continue
        lines_clean.append(s)

    doc_text = "\n".join(lines_clean)

    # Answer key for non-inline-DOĞRU-CEVAP exams (AnkaraDil)
    answer_key = parse_answer_key("\n".join(pages_txt[-2:])) if not is_osym else {}
    is_yokdil = "yokdil" in pdf_path.name.lower()
    is_mini = "mini" in pdf_path.name.lower()

    # Track section instructions and passages
    sec_re = re.compile(
        r"(\d{1,2}\s*[-–]\s*\d{1,2}\.\s*sorular[^\n]*(?:\n[^\n]{0,90}){0,2}|\d{1,2}\s*-\s*\d{1,2}:\s*For these questions,[^\n]*(?:\n[^\n]{0,90}){0,2})",
        re.I,
    )
    sections = [(m.start(), clean_ws(m.group(1))) for m in sec_re.finditer(doc_text)]

    def section_at(pos: int) -> str:
        cur = ""
        for spos, stxt in sections:
            if spos <= pos:
                cur = stxt
            else:
                break
        return cur

    # Split questions by `^\d{1,2}\.` at line start
    q_starts = list(re.finditer(r"(?m)^(\d{1,2})\.\s*(.*)$", doc_text))
    extracted: list[dict[str, Any]] = []

    # Track current reading/cloze passage if present right after a section header
    for idx, qm in enumerate(q_starts):
        qnum = int(qm.group(1))
        if not (1 <= qnum <= 80):
            continue
        start = qm.start()
        end = q_starts[idx + 1].start() if idx + 1 < len(q_starts) else len(doc_text)
        block = doc_text[start:end].strip()

        # Skip empty placeholder question numbers in ÖSYM 10% booklets (e.g., "1.\n2.\n3.")
        if len(block) < 18 or "A)" not in block or "E)" not in block:
            continue

        # Check inline DOĞRU CEVAP
        inline_ans_m = re.search(r"DOĞRU CEVAP\s*:\s*([A-E])", block, re.I)
        ans = inline_ans_m.group(1).upper() if inline_ans_m else answer_key.get(qnum, "")
        if ans not in {"A", "B", "C", "D", "E"}:
            continue

        # Split stem vs options block at first `A)`
        a_pos = re.search(r"(?:^|\s)A\)\s*", block)
        if not a_pos:
            continue
        stem = clean_ws(re.sub(r"^\d{1,2}\.\s*", "", block[:a_pos.start()]))
        # Remove trailing section headers accidentally absorbed at end of block
        opt_raw = block[a_pos.start():]
        opt_raw = re.split(r"\d{1,2}\s*[-–]\s*\d{1,2}\s*[:.]\s*(?:For these|sorular)", opt_raw, flags=re.I)[0]
        opts = parse_options_block(opt_raw)
        if not opts:
            continue

        sec_hdr = section_at(start)
        cat = detect_section_category(sec_hdr, qnum, opts, is_yokdil, is_mini)
        if cat == "cloze" and not stem:
            stem = f"Parçadaki ({qnum}) numaralı boşluğu en uygun şekilde tamamlayan seçeneği bulunuz."
        if not stem or len(stem) < 12:
            continue

        # For Cloze / Reading, attach passage text from section header up to first question of that passage
        passage = ""
        if cat in ("cloze", "okuma"):
            # Look backwards for section header right before this passage group
            prev_sec_pos = 0
            for spos, stxt in sections:
                if spos <= start and ("parça" in stxt.lower() or "passage" in stxt.lower() or "numaralanmış" in stxt.lower()):
                    prev_sec_pos = spos + len(stxt)
            if prev_sec_pos > 0 and start - prev_sec_pos < 4500:
                raw_p = doc_text[prev_sec_pos:start]
                # Remove any earlier questions in this passage group
                first_q = re.search(r"(?m)^\d{1,2}\.\s+", raw_p)
                if first_q:
                    raw_p = raw_p[:first_q.start()]
                passage = clean_ws(raw_p)
                if len(passage) < 80:
                    passage = ""

        # For ÖSYM 10% booklets, sometimes Reading/Cloze doesn't include full passage if only 1 question wasn't printed; skip passage-dependent Qs without passage
        if cat in ("cloze", "okuma") and not passage:
            continue

        extracted.append({
            "id": f"{pdf_path.stem}_q{qnum}",
            "source": title,
            "provider": provider,
            "year": year,
            "qnum": qnum,
            "category": cat,
            "category_label": CATEGORY_META[cat],
            "passage": passage,
            "stem": stem,
            "options": opts,
            "answer": ans,
        })

    return extracted


def main() -> None:
    manifest_path = PDFS_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    all_questions: list[dict[str, Any]] = []
    for item in manifest:
        if item.get("status") != "ok":
            continue
        cat = item.get("category")
        if cat not in ("osym_2020_2026", "osym_arsiv", "osym_yokdil", "osym_ydt", "turkiye_geneli_deneme"):
            continue
        pdf_path = BASE_DIR / item["local_path"]
        # YDT full booklets have an answer key table on the last page (not inline DOĞRU CEVAP)
        is_osym_inline = cat in ("osym_2020_2026", "osym_arsiv", "osym_yokdil")
        qs = extract_exam_from_pdf(
            pdf_path,
            title=item["title"],
            year=int(item.get("year") or 0),
            provider=item.get("provider", ""),
            is_osym=is_osym_inline,
        )
        print(f"  {pdf_path.name}: {len(qs)} verified questions extracted")
        all_questions.extend(qs)

    by_cat = Counter(q["category"] for q in all_questions)
    payload = {
        "total_questions": len(all_questions),
        "categories": [
            {"id": k, "label": v, "count": by_cat.get(k, 0)}
            for k, v in CATEGORY_META.items()
            if by_cat.get(k, 0) > 0
        ],
        "questions": all_questions,
    }
    OUT_EXAMS.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    print(f"\nTotal verified exam questions saved: {len(all_questions)} -> {OUT_EXAMS}")
    for k, v in by_cat.most_common():
        print(f"  {k} ({CATEGORY_META[k]}): {v}")


if __name__ == "__main__":
    main()
