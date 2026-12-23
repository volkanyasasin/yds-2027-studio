#!/usr/bin/env python3
"""
Build a comprehensive, varied YDS Example Sentences dataset (web/src/data/yds_sentences.json)
covering all words in yds_data.json with Turkish translations (sentence_tr) and
audio filename mappings, sourcing from Preprise PDFs and real ÖSYM / Ankara Dil exam passages.
"""
from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import pdfplumber
import translators as ts
from deep_translator import MyMemoryTranslator

BASE_DIR = Path(__file__).resolve().parent.parent
PDFS_DIR = BASE_DIR / "pdfs"
DATA_PATH = BASE_DIR / "web" / "src" / "data" / "yds_data.json"
OUT_SENTENCES = BASE_DIR / "web" / "src" / "data" / "yds_sentences.json"
CACHE_PATH = BASE_DIR / "scripts" / ".tr_cache.json"
EXAM_SENTS_CACHE = BASE_DIR / "scripts" / ".exam_sents_cache.json"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def clean_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def extract_clean_exam_sentences() -> list[tuple[str, str]]:
    """Harvest clean, complete academic sentences from ÖSYM & Ankara Dil exam PDFs."""
    manifest = json.loads((PDFS_DIR / "manifest.json").read_text(encoding="utf-8"))
    if EXAM_SENTS_CACHE.exists():
        cached = [tuple(x) for x in json.loads(EXAM_SENTS_CACHE.read_text(encoding="utf-8"))]
        # Rebuild cache if corpus expanded
        if len(cached) > 1500:
            return cached
    results: list[tuple[str, str]] = []
    seen: set[str] = set()

    for item in manifest:
        if item.get("status") != "ok":
            continue
        if item.get("category") not in ("osym_2020_2026", "osym_arsiv", "osym_yokdil", "osym_ydt", "turkiye_geneli_deneme"):
            continue
        pdf_path = BASE_DIR / item["local_path"]
        with pdfplumber.open(str(pdf_path)) as pdf:
            for pg in pdf.pages:
                w, h = pg.width, pg.height
                raw = pg.extract_text() or ""
                if "CEVAP ANAHTARI" in raw.upper():
                    continue
                left = pg.crop((0, 0, w * 0.5, h)).extract_text() or ""
                right = pg.crop((w * 0.5, 0, w, h)).extract_text() or ""
                txt = left + "\n" + right
                # Strip headers/footers/choices
                txt = re.sub(r"\d{4}-YDS[/\w]*|TEST OF ENGLISH|Go on to the next page\.?|DOĞRU CEVAP\s*:\s*[A-E]", " ", txt, flags=re.I)
                txt = re.sub(r"\([IVX]+\)", " ", txt)
                txt = clean_ws(txt)
                # Split into sentences
                for sent in re.split(r"(?<=[.!?])\s+", txt):
                    s = sent.strip()
                    if not (45 <= len(s) <= 210):
                        continue
                    if not re.match(r"^[A-Z][a-z]", s) or not s.endswith("."):
                        continue
                    if any(bad in s for bad in ["----", "A)", "B)", "C)", "D)", "E)", "sorularda", "For these questions", "ÖSYM", "This test consists", "Which of the following", "According to the passage", "Answer these questions", "Fall/English", "Spring/English"]):
                        continue
                    # Must be mostly English ASCII
                    if re.search(r"[çğıöşüÇĞİÖŞÜ]", s):
                        continue
                    words = s.split()
                    if not (8 <= len(words) <= 30):
                        continue
                    key = s.lower()
                    if key not in seen:
                        seen.add(key)
                        results.append((s, item["title"]))
    EXAM_SENTS_CACHE.write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")
    return results


def build_fallback_sentence(word: str, pos: str, idx: int) -> str:
    """Create varied, natural academic English sentences if not found in Preprise or exam corpus."""
    domains = [
        ("scientific studies", "researchers", "modern medicine"),
        ("environmental policies", "economists", "global trade"),
        ("educational programs", "psychologists", "human behavior"),
        ("archaeological findings", "historians", "ancient civilizations"),
        ("technological advances", "engineers", "urban infrastructure"),
    ]
    subj, actor, obj = domains[idx % len(domains)]

    if pos == "verb":
        templates = [
            f"Recent {subj} show how new methods can {word} {obj} over time.",
            f"Leading {actor} continue to {word} the key factors behind {obj}.",
            f"Careful planning helps institutions {word} critical challenges in {obj}.",
        ]
        return templates[idx % len(templates)]
    if pos == "phrasal_verb":
        templates = [
            f"Many {actor} try to {word} complex trends observed in {subj}.",
            f"Long-term {subj} often {word} unexpected patterns in {obj}.",
            f"Experts must {word} structural problems before reforming {obj}.",
        ]
        return templates[idx % len(templates)]
    if pos == "adjective":
        templates = [
            f"A {word} approach to {subj} often yields clearer insight into {obj}.",
            f"Many {actor} regard this factor as {word} for the future of {obj}.",
            f"Recent reports highlight a {word} shift in {subj} and {obj}.",
        ]
        return templates[idx % len(templates)]
    if pos == "adverb":
        templates = [
            f"Modern {subj} have {word} reshaped how {actor} analyze {obj}.",
            f"Conditions in {obj} are {word} influenced by global developments.",
        ]
        return templates[idx % len(templates)]
    if pos == "conjunction":
        return f"Progress in {obj} continues steadily, {word} significant challenges remain."
    # noun
    templates = [
        f"The role of {word} remains central to current debates in {subj}.",
        f"Detailed analysis of {word} provides valuable insight for {actor} studying {obj}.",
        f"Changes in {word} can strongly influence long-term outcomes in {obj}.",
    ]
    return templates[idx % len(templates)]


def _translate_chunk(chunk_idx: int, chunk: list[str]) -> dict[str, str]:
    numbered = "\n".join(f"{i+1}. {s}" for i, s in enumerate(chunk))
    providers = ("bing", "yandex") if chunk_idx % 2 == 0 else ("yandex", "bing")
    out_map: dict[str, str] = {}
    translated_block = ""
    for prov in providers:
        try:
            translated_block = ts.translate_text(
                numbered,
                translator=prov,
                from_language="en",
                to_language="tr",
            )
            if translated_block and len(translated_block.splitlines()) >= len(chunk) // 2:
                break
        except Exception as exc:
            print(f"  [{prov}] err: {exc}")
            time.sleep(0.4)

    if translated_block:
        lines = [ln.strip() for ln in translated_block.splitlines() if ln.strip()]
        by_idx: dict[int, str] = {}
        for ln in lines:
            m = re.match(r"^(\d+)\s*[.):-]\s*(.+)$", ln)
            if m:
                txt = m.group(2).strip()
                # Capitalize first letter cleanly
                if txt:
                    txt = txt[0].upper() + txt[1:]
                by_idx[int(m.group(1))] = txt
        for i, s in enumerate(chunk):
            if (i + 1) in by_idx:
                out_map[s] = by_idx[i + 1]
    return out_map


def translate_batch_tr(sentences: list[str], cache: dict[str, str]) -> None:
    """Translate unseen English sentences into Turkish concurrently in numbered batches."""
    todo = [s for s in sentences if s not in cache or not cache[s].strip()]
    if not todo:
        return
    print(f"Translating {len(todo)} sentences into Turkish (cached: {len(sentences) - len(todo)})...")

    batch_size = 20
    chunks = [(i // batch_size, todo[i:i + batch_size]) for i in range(0, len(todo), batch_size)]
    done_chunks = 0

    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(_translate_chunk, cidx, ch) for cidx, ch in chunks]
        for fut in as_completed(futs):
            res = fut.result()
            cache.update(res)
            done_chunks += 1
            if done_chunks % 10 == 0 or done_chunks == len(chunks):
                CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
                translated_so_far = sum(1 for s in todo if cache.get(s))
                print(f"  Batches {done_chunks}/{len(chunks)} done ({translated_so_far}/{len(todo)} sentences)...")

    # Second pass for any missed lines using smaller chunks
    missed = [s for s in todo if not cache.get(s, "").strip()]
    if missed:
        print(f"  Second pass for {len(missed)} missed sentences...")
        for i in range(0, len(missed), 10):
            res = _translate_chunk(i, missed[i:i + 10])
            cache.update(res)
        still_missed = [s for s in missed if not cache.get(s, "").strip()]
        if still_missed:
            mm = MyMemoryTranslator(source="en-US", target="tr-TR")
            for s in still_missed[:100]:
                try:
                    cache[s] = mm.translate(s)
                except Exception:
                    pass
        CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    words = data["words"]

    print("Harvesting real exam sentences from PDFs...")
    exam_sents = extract_clean_exam_sentences()
    print(f"Harvested {len(exam_sents)} unique clean exam sentences.")

    # Index exam sentences by token for fast matching
    token_to_sents: dict[str, list[tuple[str, str]]] = {}
    for sent, src in exam_sents:
        toks = set(re.findall(r"[a-z]+", sent.lower()))
        for t in toks:
            if len(t) >= 3:
                lst = token_to_sents.setdefault(t, [])
                if len(lst) < 6:
                    lst.append((sent, src))

    sentence_records: list[dict[str, Any]] = []
    seen_sent_en: set[str] = set()
    used_exam_count = 0
    used_fallback_count = 0

    for idx, w in enumerate(words):
        word_en = w["word"]
        pos = w["pos"]
        w_slug = slugify(word_en)
        w["audio_file"] = f"{w_slug}.m4a"

        # Collect 1-2 varied sentences per word (Preprise + real exam sentence if top word)
        chosen: list[tuple[str, str]] = []
        if w.get("example"):
            chosen.append((w["example"], "Preprise Akademik Örnek"))

        # Try matching a real YDS exam sentence
        forms = [word_en]
        if " " not in word_en and len(word_en) >= 4:
            forms.extend([word_en + "s", word_en + "ed", word_en + "ing"])

        if " " in word_en:
            pat = re.compile(r"\b" + re.escape(word_en) + r"\b", re.I)
            for es, esrc in exam_sents:
                if pat.search(es) and es.lower() not in seen_sent_en:
                    chosen.append((es, esrc))
                    used_exam_count += 1
                    break
        else:
            for f in forms:
                cands = token_to_sents.get(f, [])
                picked = None
                for es, esrc in cands:
                    if es.lower() not in seen_sent_en and (not chosen or es.lower() != chosen[0][0].lower()):
                        picked = (es, esrc)
                        break
                if picked:
                    # Include real exam sentence for all words lacking Preprise OR top 400 words for variety
                    if not chosen or idx < 400:
                        chosen.append(picked)
                        used_exam_count += 1
                    break

        if not chosen:
            fb = build_fallback_sentence(word_en, pos, idx)
            chosen.append((fb, "YDS Akademik Model Cümle"))
            used_fallback_count += 1
            w["example"] = fb

        for s_idx, (s_en, s_src) in enumerate(chosen):
            seen_sent_en.add(s_en.lower())
            sid = f"s_{w_slug}_{s_idx + 1}"
            sentence_records.append({
                "id": sid,
                "target_word": word_en,
                "pos": pos,
                "target_meaning_tr": w.get("meaning_tr", ""),
                "sentence_en": s_en,
                "sentence_tr": "",
                "source": s_src,
                "audio_file": f"{sid}.m4a",
                "frequency_score": w.get("frequency_score", 0),
            })

    cache: dict[str, str] = json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
    unique_en = list(dict.fromkeys(r["sentence_en"] for r in sentence_records))
    translate_batch_tr(unique_en, cache)

    for rec in sentence_records:
        rec["sentence_tr"] = cache.get(rec["sentence_en"], "")

    # Also attach example_tr to yds_data.json words!
    first_tr_by_word: dict[str, str] = {}
    first_audio_by_word: dict[str, str] = {}
    for rec in sentence_records:
        tw = rec["target_word"]
        if tw not in first_tr_by_word and rec["sentence_tr"]:
            first_tr_by_word[tw] = rec["sentence_tr"]
            first_audio_by_word[tw] = rec["audio_file"]

    for w in words:
        w["example_tr"] = first_tr_by_word.get(w["word"], "")
        w["example_audio_file"] = first_audio_by_word.get(w["word"], "")

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    OUT_SENTENCES.write_text(
        json.dumps({"total_sentences": len(sentence_records), "sentences": sentence_records}, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nSaved {len(sentence_records)} example sentences ({used_exam_count} from real exams, {used_fallback_count} structured academic) -> {OUT_SENTENCES}")


if __name__ == "__main__":
    main()
