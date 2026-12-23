import React, { useEffect, useMemo, useState } from 'react';
import {
  ArrowClockwiseIcon,
  CheckmarkCircleIcon,
  FlameIcon,
  SpeakerWaveIcon,
  SparklesIcon,
} from './AppleIcons';
import { playPromptAudio, playWordAudio } from '../utils/audioPlayer';
import type { PosType, WordEntry } from '../types';

interface MemoryGameProps {
  words: WordEntry[];
  posMeta: Record<PosType, { label: string; short: string; badgeClass: string }>;
}

interface CardTile {
  uid: string;
  pairId: string;
  kind: 'en' | 'tr';
  text: string;
  audioFile?: string;
  pos: PosType;
}

function shuffle<T>(arr: T[]): T[] {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export const MemoryGame: React.FC<MemoryGameProps> = ({ words, posMeta }) => {
  const [posFilter, setPosFilter] = useState<'all' | PosType>('all');
  const [pairCount, setPairCount] = useState<6 | 8 | 10>(8);
  const [tiles, setTiles] = useState<CardTile[]>([]);
  const [flippedIds, setFlippedIds] = useState<string[]>([]);
  const [matchedPairs, setMatchedPairs] = useState<Set<string>>(new Set());
  const [moves, setMoves] = useState(0);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [locked, setLocked] = useState(false);

  const pool = useMemo(() => {
    const base = words.filter(
      (w) =>
        w.meaning_tr &&
        w.meaning_tr.trim().length > 1 &&
        (posFilter === 'all' || w.pos === posFilter)
    );
    return base.slice(0, 200);
  }, [words, posFilter]);

  const startNewGame = () => {
    const chosen = shuffle(pool).slice(0, Math.min(pairCount, pool.length));
    const nextTiles: CardTile[] = [];
    for (const w of chosen) {
      const shortTr = w.meaning_tr.split(';')[0].split('/')[0].trim();
      nextTiles.push({
        uid: `${w.word}_en`,
        pairId: w.word,
        kind: 'en',
        text: w.word,
        audioFile: w.audio_file,
        pos: w.pos,
      });
      nextTiles.push({
        uid: `${w.word}_tr`,
        pairId: w.word,
        kind: 'tr',
        text: shortTr || w.meaning_tr,
        pos: w.pos,
      });
    }
    setTiles(shuffle(nextTiles));
    setFlippedIds([]);
    setMatchedPairs(new Set());
    setMoves(0);
    setElapsedSec(0);
    setLocked(false);
  };

  useEffect(() => {
    startNewGame();
  }, [posFilter, pairCount, pool.length]);

  const isGameWon = tiles.length > 0 && matchedPairs.size === tiles.length / 2;

  useEffect(() => {
    if (tiles.length === 0 || isGameWon) return;
    const id = window.setInterval(() => setElapsedSec((s) => s + 1), 1000);
    return () => window.clearInterval(id);
  }, [tiles.length, isGameWon]);

  const handleFlip = (tile: CardTile) => {
    if (locked) return;
    if (matchedPairs.has(tile.pairId)) return;
    if (flippedIds.includes(tile.uid)) return;

    if (tile.kind === 'en' && tile.audioFile) {
      playWordAudio(tile.audioFile);
    }

    const nextFlipped = [...flippedIds, tile.uid];
    setFlippedIds(nextFlipped);

    if (nextFlipped.length === 2) {
      setMoves((m) => m + 1);
      const first = tiles.find((t) => t.uid === nextFlipped[0]);
      const second = tile;
      if (first && first.pairId === second.pairId) {
        const nextMatched = new Set(matchedPairs);
        nextMatched.add(first.pairId);
        setMatchedPairs(nextMatched);
        setFlippedIds([]);
        if (nextMatched.size === tiles.length / 2) {
          playPromptAudio('exam_complete');
        } else {
          playPromptAudio('correct');
        }
      } else {
        setLocked(true);
        window.setTimeout(() => {
          setFlippedIds([]);
          setLocked(false);
        }, 780);
      }
    }
  };

  return (
    <section className="memory-shell">
      <div className="toolbar-card" style={{ marginBottom: 0 }}>
        <div className="toolbar-row">
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
            <select
              className="apple-select"
              value={posFilter}
              onChange={(e) => setPosFilter(e.target.value as 'all' | PosType)}
              aria-label="Hafıza oyunu kategorisi"
            >
              <option value="all">En Çok Çıkan YDS Kelimeleri (Karma)</option>
              {(Object.keys(posMeta) as PosType[]).map((p) => (
                <option key={p} value={p}>
                  {posMeta[p].label}
                </option>
              ))}
            </select>

            <select
              className="apple-select"
              value={pairCount}
              onChange={(e) => setPairCount(Number(e.target.value) as 6 | 8 | 10)}
              aria-label="Kart çifti sayısı"
            >
              <option value={6}>12 Kart (6 Çift)</option>
              <option value={8}>16 Kart (8 Çift)</option>
              <option value={10}>20 Kart (10 Çift)</option>
            </select>
          </div>

          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <span className="badge badge-freq">
              Eşleşme: {matchedPairs.size} / {tiles.length / 2}
            </span>
            <span className="badge badge-exam">
              <FlameIcon size={12} /> {moves} Hamle · {elapsedSec} sn
            </span>
            <button className="pill-btn primary" onClick={startNewGame}>
              <ArrowClockwiseIcon size={15} /> Yeni Oyun
            </button>
          </div>
        </div>
      </div>

      {isGameWon && (
        <div className="info-banner" style={{ marginBottom: 0, display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
            <CheckmarkCircleIcon size={19} filled />
            <span>
              <strong>Tebrikler!</strong> {tiles.length / 2} kelime çiftini <strong>{moves} hamlede</strong> ve{' '}
              <strong>{elapsedSec} saniyede</strong> tamamladın.
            </span>
          </span>
          <button className="pill-btn primary" onClick={startNewGame}>
            Yeni Kelimelerle Oyna
          </button>
        </div>
      )}

      <div className={`memory-grid ${pairCount === 10 ? 'cols-5' : ''}`}>
        {tiles.map((tile) => {
          const isFlipped = flippedIds.includes(tile.uid);
          const isMatched = matchedPairs.has(tile.pairId);
          return (
            <div
              key={tile.uid}
              className={`mem-card ${isFlipped ? 'flipped' : ''} ${isMatched ? 'matched' : ''}`}
              onClick={() => handleFlip(tile)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  handleFlip(tile);
                }
              }}
            >
              <div className="mem-card-inner">
                <div className="mem-face mem-front">
                  <SparklesIcon size={20} />
                  <span style={{ marginTop: 6, fontSize: 11.5, color: 'var(--text-tertiary)' }}>
                    YDS Kartı
                  </span>
                </div>
                <div className={`mem-face mem-back kind-${tile.kind}`}>
                  <div className="mem-label-tag" style={{ color: tile.kind === 'en' ? 'var(--apple-blue)' : 'var(--apple-purple)' }}>
                    {tile.kind === 'en' ? 'English' : 'Türkçe'}
                  </div>
                  <div className="mem-text">{tile.text}</div>
                  {tile.kind === 'en' && tile.audioFile && (
                    <button
                      className="speak-btn"
                      style={{ marginTop: 6, width: 24, height: 24 }}
                      onClick={(e) => {
                        e.stopPropagation();
                        playWordAudio(tile.audioFile);
                      }}
                      title="Telaffuzu dinle"
                      aria-label={`${tile.text} telaffuzu`}
                    >
                      <SpeakerWaveIcon size={12} />
                    </button>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};
