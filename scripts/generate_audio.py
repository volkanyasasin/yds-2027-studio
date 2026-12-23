#!/usr/bin/env python3
"""
Pre-generate all English word, example sentence, and study-prompt audio files
as .m4a (24000 Hz, Mono, AAC 32k) using Microsoft Neural TTS (en-US-AriaNeural, rate="-8%")
and ffmpeg leading-silence trimming, reusing any matching .m4a files from
/Users/volkanyasasin/Desktop/Ingilizce_Ogreniyorum_Expo_Data/assets/audio/voice/.
"""
from __future__ import annotations

import asyncio
import json
import re
import shutil
import tempfile
from pathlib import Path

import edge_tts
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "web" / "src" / "data" / "yds_data.json"
SENT_PATH = BASE_DIR / "web" / "src" / "data" / "yds_sentences.json"

EXISTING_VOICE_DIR = Path(
    "/Users/volkanyasasin/Desktop/Ingilizce_Ogreniyorum_Expo_Data/assets/audio/voice"
)
OUT_VOICE_DIR = BASE_DIR / "web" / "public" / "audio" / "voice"
OUT_SENT_DIR = BASE_DIR / "web" / "public" / "audio" / "sentences"
OUT_PROMPT_DIR = BASE_DIR / "web" / "public" / "audio" / "prompts"

VOICE = "en-US-AriaNeural"
RATE = "-8%"
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

PROMPTS = {
    "correct": "Correct! Well done.",
    "try_again": "Not quite. Let's review the correct answer.",
    "next_card": "Next card.",
    "exam_start": "Your YDS practice session is ready. Good luck!",
    "exam_complete": "Practice session complete. Great effort!",
}


def clean_tts_text(text: str) -> str:
    # Remove any IPA or slash artifacts; keep clean speakable English
    t = re.sub(r"\s+", " ", text).strip()
    return t


async def synthesize_one(
    sem: asyncio.Semaphore,
    text: str,
    out_m4a: Path,
    tmp_dir: Path,
    stats: dict[str, int],
) -> None:
    if out_m4a.exists() and out_m4a.stat().st_size > 500:
        stats["skipped"] += 1
        return

    spoken = clean_tts_text(text)
    if not spoken:
        return

    tmp_mp3 = tmp_dir / f"{out_m4a.stem}.mp3"

    async with sem:
        last_err = None
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(spoken, VOICE, rate=RATE)
                await comm.save(str(tmp_mp3))
                proc = await asyncio.create_subprocess_exec(
                    FFMPEG_EXE,
                    "-y",
                    "-i",
                    str(tmp_mp3),
                    "-af",
                    "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-48dB",
                    "-ar",
                    "24000",
                    "-ac",
                    "1",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "32k",
                    str(out_m4a),
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL,
                )
                rc = await proc.wait()
                if rc == 0 and out_m4a.exists() and out_m4a.stat().st_size > 500:
                    stats["generated"] += 1
                    break
                last_err = RuntimeError(f"ffmpeg rc={rc}")
            except Exception as exc:
                last_err = exc
                await asyncio.sleep(0.6 * (attempt + 1))
        else:
            stats["failed"] += 1
            print(f"[ERR] {out_m4a.name} ({spoken[:40]}): {last_err}")
        if tmp_mp3.exists():
            tmp_mp3.unlink()

        done = stats["generated"] + stats["reused"] + stats["skipped"]
        if done % 200 == 0 and done > 0:
            print(f"  Progress: {done}/{stats['total']} (generated={stats['generated']}, reused={stats['reused']}, failed={stats['failed']})")


async def main() -> None:
    OUT_VOICE_DIR.mkdir(parents=True, exist_ok=True)
    OUT_SENT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PROMPT_DIR.mkdir(parents=True, exist_ok=True)

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    sent_data = json.loads(SENT_PATH.read_text(encoding="utf-8"))

    existing_map: dict[str, Path] = {}
    if EXISTING_VOICE_DIR.exists():
        for p in EXISTING_VOICE_DIR.glob("*.m4a"):
            existing_map[p.stem.lower()] = p

    jobs: list[tuple[str, Path]] = []
    seen_out: set[Path] = set()
    reused = 0

    # 1. All vocabulary words
    for w in data["words"]:
        fname = w.get("audio_file")
        if not fname:
            continue
        dest = OUT_VOICE_DIR / fname
        if dest in seen_out:
            continue
        seen_out.add(dest)
        stem = dest.stem.lower()
        if not dest.exists() and stem in existing_map:
            shutil.copy2(existing_map[stem], dest)
            reused += 1
        else:
            jobs.append((w["word"], dest))

    # 2. All example sentences
    for s in sent_data["sentences"]:
        fname = s.get("audio_file")
        if not fname:
            continue
        dest = OUT_SENT_DIR / fname
        if dest in seen_out:
            continue
        seen_out.add(dest)
        jobs.append((s["sentence_en"], dest))

    # 3. In-app English prompts
    for key, text in PROMPTS.items():
        dest = OUT_PROMPT_DIR / f"{key}.m4a"
        if dest not in seen_out:
            seen_out.add(dest)
            jobs.append((text, dest))

    stats = {
        "total": len(jobs) + reused,
        "reused": reused,
        "generated": 0,
        "skipped": 0,
        "failed": 0,
    }
    print(f"Audio targets: {stats['total']} total ({reused} copied from existing voice assets, {len(jobs)} to generate/verify)...")

    sem = asyncio.Semaphore(14)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        tasks = [
            synthesize_one(sem, text, out_path, tmp_dir, stats)
            for text, out_path in jobs
        ]
        await asyncio.gather(*tasks)

    print(
        f"\nAudio generation complete: total={stats['total']}, "
        f"reused={stats['reused']}, generated={stats['generated']}, "
        f"skipped={stats['skipped']}, failed={stats['failed']}"
    )


if __name__ == "__main__":
    asyncio.run(main())
