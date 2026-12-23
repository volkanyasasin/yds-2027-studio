#!/usr/bin/env python3
"""
Analyze all YDS PDFs in pdfs/ (ÖSYM 2020-2026, ÖSYM 2013-2019 archive,
Türkiye Geneli practice exams, institutional word lists, and user drop-in PDFs),
classify vocabulary into Verbs, Adjectives, Nouns, Phrasal Verbs, Adverbs, and
Conjunctions/Prepositions, compute real corpus frequencies, and write
web/src/data/yds_data.json.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pdfplumber
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
PDFS_DIR = BASE_DIR / "pdfs"
OUT_JSON = BASE_DIR / "web" / "src" / "data" / "yds_data.json"

POS_MAP_TR = {
    "fiil": "verb",
    "sıfat": "adjective",
    "isim": "noun",
    "phrasal verb": "phrasal_verb",
    "zarf": "adverb",
    "bağlaç": "conjunction",
    "edat öbeği": "conjunction",
    "edat": "conjunction",
}

PARTICLES = {
    "up", "down", "in", "out", "on", "off", "over", "under", "away", "back",
    "into", "onto", "through", "across", "along", "around", "about", "for",
    "from", "to", "with", "of", "at", "by", "after", "against", "apart",
    "aside", "forth", "forward", "upon", "without", "behind", "beyond",
}

COMMON_IRREGULAR_VERBS = {
    "arise", "bear", "become", "begin", "break", "bring", "build", "burst",
    "buy", "catch", "choose", "come", "cost", "cut", "deal", "do", "draw",
    "drink", "drive", "eat", "fall", "feed", "feel", "fight", "find", "fly",
    "forbid", "forget", "forgive", "freeze", "get", "give", "go", "grow",
    "hang", "have", "hear", "hide", "hit", "hold", "hurt", "keep", "know",
    "lay", "lead", "lean", "learn", "leave", "lend", "let", "lie", "light",
    "lose", "make", "mean", "meet", "overcome", "pay", "prove", "put", "quit",
    "read", "ride", "ring", "rise", "run", "say", "see", "seek", "sell",
    "send", "set", "shake", "shine", "shoot", "show", "shrink", "shut",
    "sing", "sink", "sit", "sleep", "slide", "speak", "spend", "split",
    "spread", "stand", "steal", "stick", "strike", "strive", "swear",
    "sweep", "swim", "take", "teach", "tear", "tell", "think", "throw",
    "understand", "undertake", "wake", "wear", "win", "withdraw", "write",
}

STOPWORDS = {
    "the", "and", "for", "that", "with", "from", "this", "which", "have",
    "has", "had", "are", "was", "were", "been", "being", "their", "they",
    "them", "there", "these", "those", "such", "more", "most", "other",
    "some", "many", "much", "into", "onto", "over", "under", "about",
    "between", "through", "during", "before", "after", "while", "where",
    "when", "what", "who", "whom", "whose", "than", "then", "also", "only",
    "very", "just", "even", "still", "both", "each", "every", "either",
    "neither", "because", "although", "though", "however", "therefore",
    "since", "until", "unless", "whether", "could", "would", "should",
    "might", "must", "shall", "will", "can", "may", "not", "but", "yet",
    "nor", "one", "two", "three", "first", "second", "third", "new", "old",
    "good", "bad", "high", "low", "large", "small", "long", "short",
    "on", "in", "at", "by", "to", "of", "off", "up", "out", "down", "as",
    "so", "no", "yes", "all", "any", "own", "go", "do", "does", "did",
    "make", "made", "get", "got", "take", "took", "give", "gave", "come",
    "came", "see", "saw", "use", "used", "way", "day", "time", "year",
    "years", "people", "person", "thing", "things", "something", "anything",
    "nothing", "everything", "someone", "anyone", "everyone", "without",
    "within", "upon", "per", "etc", "via", "well", "too", "how", "why",
    "questions", "question", "choose", "best", "word", "expression", "fill",
    "space", "following", "passage", "according", "author", "page", "next",
    "test", "english", "correct", "answer", "none", "true", "false",
}


def clean_space(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def infer_pos_en(phrase: str, tr_hint: str = "") -> str:
    p = phrase.lower().strip()
    words = p.split()
    if len(words) >= 2:
        if any(w in PARTICLES for w in words[1:]) and not p.startswith(
            ("in ", "on ", "by ", "at ", "for ", "due ", "owing ", "as ", "even ", "so ", "such ")
        ):
            return "phrasal_verb"
        if p.startswith(("in ", "on ", "by ", "due ", "owing ", "despite", "although", "even ", "as ", "rather ")):
            return "conjunction"

    if p.endswith("ly") and p not in {"apply", "reply", "supply", "rely", "comply", "imply", "multiply", "ally", "family", "only"}:
        return "adverb"
    if p in COMMON_IRREGULAR_VERBS or p.endswith(("ize", "ise", "ate", "ify", "en")) and not p.endswith(("tion", "ment", "ness", "ate_n")):
        # Check -ate carefully: many adjectives/verbs end in -ate; Turkish hint helps!
        pass

    tr = tr_hint.lower()
    if any(m in tr for m in ["mek", "mak"]):
        # e.g., "azaltmak", "etkilemek" -> verb (unless phrasal verb)
        if len(words) >= 2 and any(w in PARTICLES for w in words[1:]):
            return "phrasal_verb"
        return "verb"
    if p.endswith(("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "hood", "logy", "ism", "age", "ure")):
        return "noun"
    if p.endswith(("ous", "ive", "able", "ible", "al", "ic", "ful", "less", "ent", "ant", "ary", "ory", "ish")):
        return "adjective"
    if p.endswith(("ize", "ise", "ify")):
        return "verb"
    if p in COMMON_IRREGULAR_VERBS:
        return "verb"
    return "noun"


def normalize_headword(raw: str) -> str:
    w = raw.strip().lower()
    w = re.sub(r"\([^)]*\)", "", w)
    w = w.split("/")[0].strip()
    w = re.sub(r"[^a-z\s'-]", "", w)
    return clean_space(w)


def parse_preprise_pdf(path: Path) -> list[dict[str, Any]]:
    reader = PdfReader(str(path))
    full_lines: list[str] = []
    for pg in reader.pages[1:]:  # skip cover page
        txt = pg.extract_text() or ""
        for ln in txt.splitlines():
            s = ln.strip()
            if not s or s in {"Preprise", "Ücretsiz Kelime Serisi"}:
                continue
            if re.match(r"^(Preprise|Ücretsiz Kelime|www\.preprise)", s, re.I):
                continue
            if re.match(r"^\d+\s*/\s*\d+$", s):
                continue
            full_lines.append(s)

    # Header regex: "<headword> <pos_tr> <rest>"
    pos_pattern = "|".join(sorted(POS_MAP_TR.keys(), key=len, reverse=True))
    hdr_re = re.compile(
        rf"^([A-Za-z][A-Za-z\s/'()-]{{1,45}}?)\s+({pos_pattern})\s+(.*)$"
    )
    poster_re = re.compile(r"^([A-Za-z][A-Za-z\s/'()-]{1,35}?)\s+(\d+/\d+\s+tam sınav.*)$")

    entries: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    mode: str | None = None

    def flush() -> None:
        nonlocal current
        if current and current.get("word"):
            current["meaning_tr"] = clean_space(" ".join(current.pop("_tr_lines", [])))
            current["example"] = clean_space(" ".join(current.pop("_ex_lines", [])))
            current["tip"] = clean_space(" ".join(current.pop("_tip_lines", [])))
            current["yds_history"] = clean_space(" ".join(current.pop("_yds_lines", [])))
            entries.append(current)
        current = None

    i = 0
    while i < len(full_lines):
        line = full_lines[i]

        # Poster format sometimes puts "environment 17/17 tam sınav" then "isim B2" on next line
        pm = poster_re.match(line)
        if pm and i + 1 < len(full_lines):
            nxt = full_lines[i + 1]
            pos_m = re.match(rf"^({pos_pattern})\s*(.*)$", nxt)
            if pos_m:
                flush()
                head = normalize_headword(pm.group(1))
                pos = POS_MAP_TR[pos_m.group(1)]
                meta = f"{pm.group(2)} {pos_m.group(2)}".strip()
                current = _new_preprise_entry(head, pos, meta, path.name)
                mode = None
                i += 2
                continue

        hm = hdr_re.match(line)
        if hm:
            # Avoid matching English example sentences accidentally containing Turkish pos words (unlikely, but safe)
            candidate_word = hm.group(1).strip()
            if len(candidate_word.split()) <= 4 and not candidate_word.endswith((".", ",", ";")):
                flush()
                head = normalize_headword(candidate_word)
                pos = POS_MAP_TR[hm.group(2)]
                meta = hm.group(3).strip()
                current = _new_preprise_entry(head, pos, meta, path.name)
                mode = None
                i += 1
                continue

        if current is None:
            i += 1
            continue

        if line.startswith("/") and line.endswith("/") and len(line) < 60:
            current["ipa"] = line
        elif line.startswith("Türkçe anlamı:"):
            mode = "tr"
            rest = line.split(":", 1)[1].strip()
            if rest:
                current["_tr_lines"].append(rest)
        elif line.startswith("Örnek cümle:"):
            mode = "ex"
            rest = line.split(":", 1)[1].strip()
            if rest:
                current["_ex_lines"].append(rest)
        elif line.startswith("YDS'de:"):
            mode = "yds"
            rest = line.split(":", 1)[1].strip()
            if rest:
                current["_yds_lines"].append(rest)
        elif line.startswith("İpucu:"):
            mode = "tip"
            rest = line.split(":", 1)[1].strip()
            if rest:
                current["_tip_lines"].append(rest)
        elif line.startswith("İşlev:"):
            mode = None
            current["function_tr"] = line.split(":", 1)[1].strip()
        else:
            if mode == "tr":
                current["_tr_lines"].append(line)
            elif mode == "ex":
                current["_ex_lines"].append(line)
            elif mode == "yds":
                current["_yds_lines"].append(line)
            elif mode == "tip":
                current["_tip_lines"].append(line)

        i += 1

    flush()
    return entries


def _new_preprise_entry(word: str, pos: str, meta: str, source_file: str) -> dict[str, Any]:
    cefr_m = re.search(r"\b(A1|A2|B1|B2|C1|C2)\b", meta)
    sess_m = re.search(r"(\d+)\s*oturum", meta)
    opt_m = re.search(r"şıkta\s*(\d+)", meta)
    tam_m = re.search(r"(\d+)/\d+\s*tam sınav", meta)
    session_count = 0
    if sess_m:
        session_count = int(sess_m.group(1))
    elif opt_m:
        session_count = int(opt_m.group(1))
    elif tam_m:
        session_count = int(tam_m.group(1))

    return {
        "word": word,
        "pos": pos,
        "cefr": cefr_m.group(1) if cefr_m else "",
        "ipa": "",
        "reported_sessions": session_count,
        "source_file": source_file,
        "provider": "Preprise",
        "_tr_lines": [],
        "_ex_lines": [],
        "_tip_lines": [],
        "_yds_lines": [],
    }


def parse_ankaradil_kelime_pdf(path: Path) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    with pdfplumber.open(str(path)) as pdf:
        for pg in pdf.pages:
            tables = pg.extract_tables() or []
            for tbl in tables:
                rows = [clean_space(" ".join(c for c in r if c)) for r in tbl if any(c for c in r)]
                if len(rows) < 2:
                    continue
                # Usually last row has English words separated by newline, earlier rows are Turkish group meaning
                raw_cells = [c for r in tbl for c in r if c and c.strip()]
                if not raw_cells:
                    continue
                # Find the cell containing predominantly ASCII/English lines
                tr_parts = []
                en_lines: list[str] = []
                for cell in raw_cells:
                    lines = [ln.strip() for ln in cell.splitlines() if ln.strip()]
                    if any(re.search(r"[çğıöşüÇĞİÖŞÜ]", ln) for ln in lines):
                        tr_parts.extend(lines)
                    else:
                        en_lines.extend(lines)

                meaning_tr = clean_space(" ".join(tr_parts)).strip("/")
                if not en_lines or not meaning_tr:
                    continue

                cleaned_words: list[tuple[str, str]] = []
                for ln in en_lines:
                    # Skip purely decorative or non-word lines
                    if len(ln) > 45 or ln.startswith(("http", "www")):
                        continue
                    pos_explicit = ""
                    m_pos = re.search(r"\((v|n|adj|adv|prep|conj)\)", ln, re.I)
                    if m_pos:
                        tag = m_pos.group(1).lower()
                        pos_explicit = {
                            "v": "verb",
                            "n": "noun",
                            "adj": "adjective",
                            "adv": "adverb",
                            "prep": "conjunction",
                            "conj": "conjunction",
                        }.get(tag, "")
                    hw = normalize_headword(ln)
                    if not hw or len(hw) < 3 or hw in STOPWORDS or len(hw.split()) > 3:
                        continue
                    if hw.startswith(("something ", "someone ", "to be ", "a lot")):
                        continue
                    if not pos_explicit:
                        pos_explicit = infer_pos_en(hw, meaning_tr)
                    cleaned_words.append((hw, pos_explicit))

                all_syns = [w for w, _ in cleaned_words]
                for hw, pos in cleaned_words:
                    syns = [s for s in all_syns if s != hw][:5]
                    entries.append({
                        "word": hw,
                        "pos": pos,
                        "meaning_tr": meaning_tr,
                        "synonyms": syns,
                        "source_file": path.name,
                        "provider": "Ankara Dil Akademisi",
                    })
    return entries


def safe_extract_pages(path: Path) -> list[str]:
    """Extract per-page text with pypdf, falling back to pdfplumber on stream limit errors."""
    try:
        reader = PdfReader(str(path))
        return [(pg.extract_text() or "") for pg in reader.pages]
    except Exception:
        with pdfplumber.open(str(path)) as pdf:
            return [(pg.extract_text() or "") for pg in pdf.pages]


def strip_exam_boilerplate(text: str) -> str:
    """Remove recurring ÖSYM / mock-exam page headers and footers before frequency counting."""
    patterns = [
        r"Go on to the next page\.?",
        r"DOĞRU CEVAP:\s*[A-E]",
        r"Bu testlerin her hakkı saklıdır.*?kopya[^\n]*",
        r"T\.C\.\s*Ölçme,\s*Seçme ve Yerleştirme Merkezi",
        r"TEST OF ENGLISH",
        r"This test consists of \d+ questions\.?",
        r"\d+\s*-\s*\d+:\s*For these questions,[^\n]*",
        r"According to the passage[^\n,.]*",
        r"Which of the following[^\n?]*",
    ]
    cleaned = text
    for pat in patterns:
        cleaned = re.sub(pat, " ", cleaned, flags=re.IGNORECASE | re.DOTALL)
    return cleaned


def extract_exam_questions(path: Path, pages_text: list[str] | None = None) -> tuple[list[dict[str, Any]], str]:
    """Extract full text and parsed numbered questions + A-E options from an exam PDF."""
    if pages_text is None:
        pages_text = safe_extract_pages(path)
    raw_full = "\n".join(t for t in pages_text if t.strip())
    full_text = strip_exam_boilerplate(raw_full)

    # Extract numbered questions (especially 1-80) with options A) .. E)
    q_pattern = re.compile(
        r"(?:^|\n)\s*(\d{1,2})\.\s+(.*?)(?=(?:\n\s*\d{1,2}\.\s+)|\Z)",
        re.DOTALL,
    )
    questions = []
    for m in q_pattern.finditer(full_text):
        qnum = int(m.group(1))
        if not (1 <= qnum <= 80):
            continue
        body = clean_space(m.group(2))
        if len(body) < 35 or "soru kitapçığındaki" in body.lower():
            continue
        # Extract A) ... E) options
        opt_matches = re.findall(r"\b([A-E])\)\s*([A-Za-z][A-Za-z\s/'-]{1,35}?)(?=\s+[B-E]\)|\s*$|\s+DOĞRU|\s+Go on)", body)
        options = [clean_space(o[1]) for o in opt_matches]
        # Clean question stem
        stem = re.split(r"\bA\)\s*", body)[0].strip()
        if len(stem) > 280:
            stem = stem[:277] + "..."
        questions.append({
            "qnum": qnum,
            "stem": stem,
            "options": options,
            "body": body,
        })
    return questions, full_text


def build_inflections(word: str) -> list[str]:
    forms = [word]
    if " " not in word and len(word) >= 4:
        forms.extend([word + "s", word + "es", word + "ed", word + "d"])
        if word != "accord":
            forms.append(word + "ing")
        if word.endswith("y") and word[-2] not in "aeiou":
            stem = word[:-1]
            forms.extend([stem + "ies", stem + "ied"])
        if word.endswith("e"):
            forms.append(word[:-1] + "ing")
    return list(dict.fromkeys(forms))


def main() -> None:
    manifest_path = PDFS_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    meta_by_rel = {m["local_path"]: m for m in manifest}

    # Include any user-dropped PDFs in pdfs/kendi-eklediklerim/
    all_pdf_paths = sorted(PDFS_DIR.rglob("*.pdf"))
    sources_report: list[dict[str, Any]] = []

    vocab: dict[str, dict[str, Any]] = {}

    def ensure_word(word: str, pos: str) -> dict[str, Any]:
        key = word.lower().strip()
        if key not in vocab:
            vocab[key] = {
                "word": key,
                "pos": pos,
                "meaning_tr": "",
                "synonyms": [],
                "ipa": "",
                "cefr": "",
                "tip": "",
                "function_tr": "",
                "example": "",
                "yds_history": "",
                "reported_sessions": 0,
                "osym_2020_2026_hits": 0,
                "osym_arsiv_hits": 0,
                "deneme_hits": 0,
                "vocab_option_hits": 0,
                "exam_contexts": [],
                "sources": [],
            }
        return vocab[key]

    def merge_entry(entry: dict[str, Any]) -> None:
        w = entry["word"]
        if not w or w in STOPWORDS or len(w) < 2:
            return
        rec = ensure_word(w, entry["pos"])
        # Prefer Preprise explicit POS over inferred POS
        if entry.get("provider") == "Preprise":
            rec["pos"] = entry["pos"]
        if entry.get("meaning_tr") and (not rec["meaning_tr"] or entry.get("provider") == "Preprise"):
            rec["meaning_tr"] = entry["meaning_tr"]
        if entry.get("ipa") and not rec["ipa"]:
            rec["ipa"] = entry["ipa"]
        if entry.get("cefr") and not rec["cefr"]:
            rec["cefr"] = entry["cefr"]
        if entry.get("tip") and not rec["tip"]:
            rec["tip"] = entry["tip"]
        if entry.get("function_tr") and not rec["function_tr"]:
            rec["function_tr"] = entry["function_tr"]
        if entry.get("example") and not rec["example"]:
            rec["example"] = entry["example"]
        if entry.get("yds_history"):
            if entry["yds_history"] not in rec["yds_history"]:
                rec["yds_history"] = (rec["yds_history"] + " · " + entry["yds_history"]).strip(" ·")
        if entry.get("reported_sessions", 0) > rec["reported_sessions"]:
            rec["reported_sessions"] = entry["reported_sessions"]
        for syn in entry.get("synonyms", []):
            if syn not in rec["synonyms"] and syn != w:
                rec["synonyms"].append(syn)
        src = entry.get("source_file", "")
        if src and src not in rec["sources"]:
            rec["sources"].append(src)

    exam_docs: list[dict[str, Any]] = []
    total_questions_parsed = 0

    for pdf_path in all_pdf_paths:
        rel = str(pdf_path.relative_to(BASE_DIR))
        meta = meta_by_rel.get(rel, {})
        folder = pdf_path.parent.name
        category = meta.get("category") or (
            "user_added" if folder == "kendi-eklediklerim" else
            "osym_2020_2026" if "2020" in folder else
            "osym_yokdil" if "yokdil" in folder else
            "osym_ydt" if "ydt" in folder else
            "osym_arsiv" if "arsiv" in folder or "eyds" in folder else
            "turkiye_geneli_deneme" if "deneme" in folder else
            "kelime_listeleri"
        )
        title = meta.get("title") or pdf_path.stem.replace("_", " ")
        provider = meta.get("provider") or ("Kullanıcı" if category == "user_added" else "Diğer")

        pages_text = safe_extract_pages(pdf_path)
        total_chars = sum(len(t.strip()) for t in pages_text)
        page_count = len(pages_text)

        if total_chars < 600:
            sources_report.append({
                "filename": pdf_path.name,
                "title": title,
                "category": category,
                "provider": provider,
                "year": meta.get("year"),
                "pages": page_count,
                "chars": total_chars,
                "questions_parsed": 0,
                "words_extracted": 0,
                "status": "image_only",
            })
            continue

        if pdf_path.name.startswith("Preprise_"):
            parsed = parse_preprise_pdf(pdf_path)
            for e in parsed:
                merge_entry(e)
            sources_report.append({
                "filename": pdf_path.name,
                "title": title,
                "category": category,
                "provider": provider,
                "year": meta.get("year"),
                "pages": page_count,
                "chars": total_chars,
                "questions_parsed": 0,
                "words_extracted": len(parsed),
                "status": "parsed",
            })
        elif pdf_path.name in {
            "AnkaraDil_YDS_Kelime_Listesi.pdf",
            "AnkaraDil_YOKDIL_Sosyal_Kelime_Listesi.pdf",
            "AnkaraDil_YOKDIL_Fen_Kelime_Listesi.pdf",
            "AnkaraDil_YOKDIL_Saglik_Kelime_Listesi.pdf",
        }:
            parsed = parse_ankaradil_kelime_pdf(pdf_path)
            for e in parsed:
                merge_entry(e)
            sources_report.append({
                "filename": pdf_path.name,
                "title": title,
                "category": category,
                "provider": provider,
                "year": meta.get("year"),
                "pages": page_count,
                "chars": total_chars,
                "questions_parsed": 0,
                "words_extracted": len(parsed),
                "status": "parsed",
            })
        else:
            questions, full_text = extract_exam_questions(pdf_path, pages_text=pages_text)
            total_questions_parsed += len(questions)
            exam_docs.append({
                "filename": pdf_path.name,
                "title": title,
                "category": category,
                "provider": provider,
                "questions": questions,
                "full_text_lower": full_text.lower(),
            })
            sources_report.append({
                "filename": pdf_path.name,
                "title": title,
                "category": category,
                "provider": provider,
                "year": meta.get("year"),
                "pages": page_count,
                "chars": total_chars,
                "questions_parsed": len(questions),
                "words_extracted": 0,
                "status": "parsed",
            })

    # Harvest vocabulary option words from Q1-6 in all exams
    for doc in exam_docs:
        for q in doc["questions"]:
            if q["qnum"] <= 6 and len(q["options"]) >= 4:
                for opt in q["options"]:
                    w = normalize_headword(opt)
                    if not w or w in STOPWORDS or len(w) < 3 or len(w.split()) > 3:
                        continue
                    pos = infer_pos_en(w)
                    rec = ensure_word(w, pos)
                    rec["vocab_option_hits"] += 1
                    if doc["filename"] not in rec["sources"]:
                        rec["sources"].append(doc["filename"])
                    if len(rec["exam_contexts"]) < 3:
                        rec["exam_contexts"].append({
                            "source": doc["title"],
                            "qnum": q["qnum"],
                            "snippet": q["stem"],
                        })

    # Scan corpus frequency across all exam PDFs for every word in vocab
    # Build fast token counter per doc for single words, and regex for multi-word phrases
    doc_token_counts: list[tuple[dict[str, Any], Counter[str]]] = []
    for doc in exam_docs:
        tokens = re.findall(r"[a-z]+", doc["full_text_lower"])
        doc_token_counts.append((doc, Counter(tokens)))

    for w, rec in vocab.items():
        if " " in w:
            pat = re.compile(r"\b" + re.escape(w) + r"\b")
            for doc in exam_docs:
                hits = len(pat.findall(doc["full_text_lower"]))
                if hits > 0:
                    if doc["category"] == "osym_2020_2026":
                        rec["osym_2020_2026_hits"] += hits
                    elif doc["category"] in ("osym_arsiv", "osym_yokdil", "osym_ydt"):
                        rec["osym_arsiv_hits"] += hits
                    elif doc["category"] in ("turkiye_geneli_deneme", "user_added"):
                        rec["deneme_hits"] += hits
                    if len(rec["exam_contexts"]) < 2:
                        for q in doc["questions"]:
                            if pat.search(q["body"].lower()):
                                rec["exam_contexts"].append({
                                    "source": doc["title"],
                                    "qnum": q["qnum"],
                                    "snippet": q["stem"],
                                })
                                break
        else:
            forms = build_inflections(w)
            for doc, cnt in doc_token_counts:
                hits = sum(cnt[f] for f in forms)
                if hits > 0:
                    if doc["category"] == "osym_2020_2026":
                        rec["osym_2020_2026_hits"] += hits
                    elif doc["category"] in ("osym_arsiv", "osym_yokdil", "osym_ydt"):
                        rec["osym_arsiv_hits"] += hits
                    elif doc["category"] in ("turkiye_geneli_deneme", "user_added"):
                        rec["deneme_hits"] += hits
                    if len(rec["exam_contexts"]) < 2:
                        for q in doc["questions"]:
                            q_low = q["body"].lower()
                            if any(re.search(r"\b" + re.escape(f) + r"\b", q_low) for f in forms):
                                rec["exam_contexts"].append({
                                    "source": doc["title"],
                                    "qnum": q["qnum"],
                                    "snippet": q["stem"],
                                })
                                break

    # Compute transparent composite frequency score
    words_list = []
    for w, rec in vocab.items():
        # Filter out rare unannotated noise with no Turkish meaning and only 1 option hit
        total_exam_hits = rec["osym_2020_2026_hits"] + rec["osym_arsiv_hits"] + rec["deneme_hits"]
        if not rec["meaning_tr"] and total_exam_hits <= 1 and rec["reported_sessions"] == 0:
            continue
        score = (
            rec["osym_2020_2026_hits"] * 4
            + rec["osym_arsiv_hits"] * 2
            + rec["deneme_hits"] * 2
            + rec["reported_sessions"] * 3
            + rec["vocab_option_hits"] * 3
            + len(rec["sources"]) * 2
        )
        rec["frequency_score"] = score
        rec["total_exam_hits"] = total_exam_hits
        rec["synonyms"] = rec["synonyms"][:6]
        words_list.append(rec)

    words_list.sort(key=lambda x: (-x["frequency_score"], -x["total_exam_hits"], x["word"]))

    pos_counts = Counter(w["pos"] for w in words_list)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "stats": {
            "total_pdfs": len(sources_report),
            "parsed_pdfs": sum(1 for s in sources_report if s["status"] == "parsed"),
            "image_only_pdfs": sum(1 for s in sources_report if s["status"] == "image_only"),
            "total_questions_parsed": total_questions_parsed,
            "total_words": len(words_list),
            "pos_counts": dict(pos_counts),
        },
        "sources": sources_report,
        "words": words_list,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    print(f"Analyzed {len(sources_report)} PDFs ({payload['stats']['parsed_pdfs']} text-parsed, {payload['stats']['image_only_pdfs']} image-only).")
    print(f"Parsed {total_questions_parsed} exam questions.")
    print(f"Classified {len(words_list)} unique vocabulary entries:")
    for pos, cnt in pos_counts.most_common():
        print(f"  - {pos}: {cnt}")
    print("Top 15 highest-frequency items:")
    for item in words_list[:15]:
        print(
            f"  {item['word']} [{item['pos']}] score={item['frequency_score']} "
            f"(2020-26={item['osym_2020_2026_hits']}, arsiv={item['osym_arsiv_hits']}, "
            f"deneme={item['deneme_hits']}, preprise_oturum={item['reported_sessions']}) -> {item['meaning_tr'][:45]}"
        )


if __name__ == "__main__":
    main()
