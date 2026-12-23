import React, { useEffect, useMemo, useRef, useState } from 'react';
import { SpeakerWaveIcon, XmarkCircleIcon } from './AppleIcons';
import { playWordAudio } from '../utils/audioPlayer';
import type { SentenceItem, WordEntry } from '../types';

interface SelectionTranslatorProps {
  words: WordEntry[];
  sentences: SentenceItem[];
}

interface PopoverState {
  text: string;
  x: number;
  y: number;
  translation: string;
  subDetail: string;
  audioFile?: string;
  loadingLive: boolean;
}

const liveCache = new Map<string, string>();

function normalizeLookup(raw: string): string {
  return raw.toLowerCase().replace(/^[^a-z]+|[^a-z\s'-]+$/g, '').replace(/\s+/g, ' ').trim();
}

function candidatesForWord(w: string): string[] {
  const list = [w];
  if (w.endsWith('ies') && w.length > 4) list.push(w.slice(0, -3) + 'y');
  if (w.endsWith('ied') && w.length > 4) list.push(w.slice(0, -3) + 'y');
  if (w.endsWith('es') && w.length > 3) list.push(w.slice(0, -2), w.slice(0, -1));
  if (w.endsWith('s') && w.length > 3) list.push(w.slice(0, -1));
  if (w.endsWith('ed') && w.length > 4) list.push(w.slice(0, -2), w.slice(0, -1));
  if (w.endsWith('ing') && w.length > 5) list.push(w.slice(0, -3), w.slice(0, -3) + 'e');
  if (w.endsWith('ly') && w.length > 4) list.push(w.slice(0, -2));
  return list;
}

export const SelectionTranslator: React.FC<SelectionTranslatorProps> = ({ words, sentences }) => {
  const [popover, setPopover] = useState<PopoverState | null>(null);
  const popRef = useRef<HTMLDivElement | null>(null);

  const wordMap = useMemo(() => {
    const map = new Map<string, WordEntry>();
    for (const w of words) {
      map.set(w.word.toLowerCase(), w);
    }
    return map;
  }, [words]);

  const sentenceMap = useMemo(() => {
    const map = new Map<string, SentenceItem>();
    for (const s of sentences) {
      map.set(s.sentence_en.toLowerCase().trim(), s);
    }
    return map;
  }, [sentences]);

  useEffect(() => {
    const handleMouseUp = async (ev: MouseEvent) => {
      if (popRef.current && popRef.current.contains(ev.target as Node)) {
        return;
      }

      const sel = window.getSelection();
      if (!sel || sel.isCollapsed) {
        setPopover(null);
        return;
      }

      const raw = sel.toString().replace(/\s+/g, ' ').trim();
      if (!raw || raw.length < 2 || raw.length > 320 || !/[a-zA-Z]{2,}/.test(raw)) {
        setPopover(null);
        return;
      }

      // Skip selections that are predominantly Turkish characters
      if (/[çğıöşüÇĞİÖŞÜ]{2,}/.test(raw)) {
        setPopover(null);
        return;
      }

      const range = sel.getRangeAt(0);
      const rect = range.getBoundingClientRect();
      if (!rect || (rect.width === 0 && rect.height === 0)) {
        return;
      }

      const x = Math.min(Math.max(12, rect.left + rect.width / 2 - 170), window.innerWidth - 372);
      const y = rect.bottom + 140 < window.innerHeight ? rect.bottom + 10 : Math.max(12, rect.top - 135);

      const norm = normalizeLookup(raw);

      // 1. Exact sentence match in local dataset
      const exactSent = sentenceMap.get(raw.toLowerCase().trim());
      if (exactSent && exactSent.sentence_tr) {
        setPopover({
          text: raw,
          x,
          y,
          translation: exactSent.sentence_tr,
          subDetail: `YDS Cümle Çevirisi · Hedef: ${exactSent.target_word}`,
          loadingLive: false,
        });
        return;
      }

      // 2. Exact word or inflected lemma match in local dictionary
      let matchedWord: WordEntry | undefined;
      if (norm.split(' ').length <= 3) {
        for (const cand of candidatesForWord(norm)) {
          const hit = wordMap.get(cand);
          if (hit && hit.meaning_tr) {
            matchedWord = hit;
            break;
          }
        }
      }

      if (matchedWord) {
        setPopover({
          text: raw,
          x,
          y,
          translation: matchedWord.meaning_tr,
          subDetail: [
            matchedWord.word !== norm ? `Kök: ${matchedWord.word}` : '',
            matchedWord.synonyms.length ? `Eş anlam: ${matchedWord.synonyms.slice(0, 3).join(', ')}` : '',
          ]
            .filter(Boolean)
            .join(' · '),
          audioFile: matchedWord.audio_file,
          loadingLive: false,
        });
        return;
      }

      // 3. Multi-word phrase/sentence: check cached live translation + local YDS keyword hints
      const tokens = norm.split(/\s+/);
      const localHints: string[] = [];
      for (const tok of tokens) {
        for (const cand of candidatesForWord(tok)) {
          const hit = wordMap.get(cand);
          if (hit && hit.meaning_tr) {
            localHints.push(`${hit.word}: ${hit.meaning_tr.split(';')[0]}`);
            break;
          }
        }
      }

      const cached = liveCache.get(raw);
      if (cached) {
        setPopover({
          text: raw,
          x,
          y,
          translation: cached,
          subDetail: localHints.slice(0, 3).join(' · '),
          loadingLive: false,
        });
        return;
      }

      setPopover({
        text: raw,
        x,
        y,
        translation: localHints.length
          ? `YDS Sözlük Eşleşmeleri: ${localHints.slice(0, 3).join(' | ')}`
          : 'Çevriliyor...',
        subDetail: 'Tam ifade çevirisi getiriliyor...',
        loadingLive: true,
      });

      try {
        const resp = await fetch(
          `https://api.mymemory.translated.net/get?q=${encodeURIComponent(raw)}&langpair=en|tr`
        );
        const data = await resp.json();
        const trText = data?.responseData?.translatedText;
        if (trText && typeof trText === 'string') {
          liveCache.set(raw, trText);
          setPopover((prev) =>
            prev && prev.text === raw
              ? {
                  ...prev,
                  translation: trText,
                  subDetail: localHints.length
                    ? `Anahtar kelimeler: ${localHints.slice(0, 3).join(' · ')}`
                    : 'Seçili ifade çevirisi',
                  loadingLive: false,
                }
              : prev
          );
          return;
        }
      } catch {
        // Offline fallback uses localHints
      }

      setPopover((prev) =>
        prev && prev.text === raw
          ? {
              ...prev,
              translation: localHints.length
                ? localHints.slice(0, 4).join(' · ')
                : 'Çevrimdışı sözlükte tam karşılık bulunamadı.',
              subDetail: '',
              loadingLive: false,
            }
          : prev
      );
    };

    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setPopover(null);
    };

    document.addEventListener('mouseup', handleMouseUp);
    document.addEventListener('keydown', handleKey);
    return () => {
      document.removeEventListener('mouseup', handleMouseUp);
      document.removeEventListener('keydown', handleKey);
    };
  }, [wordMap, sentenceMap]);

  if (!popover) return null;

  return (
    <div
      ref={popRef}
      className="sel-popover"
      style={{ left: `${popover.x}px`, top: `${popover.y}px` }}
      role="dialog"
      aria-label="Seçili Metin Çevirisi"
    >
      <div className="sel-header">
        <span className="sel-source-text">“{popover.text}”</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
          {popover.audioFile && (
            <button
              className="speak-btn"
              onClick={() => playWordAudio(popover.audioFile)}
              title="Seslendir (AriaNeural .m4a)"
              aria-label="Seslendir"
            >
              <SpeakerWaveIcon size={13} />
            </button>
          )}
          <button
            className="action-icon-btn"
            onClick={() => setPopover(null)}
            aria-label="Çeviri penceresini kapat"
          >
            <XmarkCircleIcon size={15} />
          </button>
        </div>
      </div>

      <div className="sel-translation">{popover.translation}</div>

      {popover.subDetail && (
        <div className="sel-meta">
          {popover.loadingLive ? 'Yükleniyor...' : popover.subDetail}
        </div>
      )}
    </div>
  );
};
