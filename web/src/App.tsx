import React, { useEffect, useMemo, useState } from 'react';
import rawData from './data/yds_data.json';
import rawSentences from './data/yds_sentences.json';
import rawExams from './data/yds_exams.json';
import {
  ArrowClockwiseIcon,
  BookClosedIcon,
  ChartBarIcon,
  ChecklistIcon,
  CheckmarkCircleIcon,
  ClockIcon,
  DocTextIcon,
  FlameIcon,
  GraduationCapIcon,
  MagnifyingGlassIcon,
  QuoteBubbleIcon,
  RectangleStackIcon,
  SpeakerWaveIcon,
  SparklesIcon,
  SquareAndArrowUpIcon,
  StarIcon,
  XmarkCircleIcon,
} from './components/AppleIcons';
import { MemoryGame } from './components/MemoryGame';
import { SelectionTranslator } from './components/SelectionTranslator';
import {
  playPromptAudio,
  playSentenceAudio,
  playWordAudio,
} from './utils/audioPlayer';
import type {
  ExamCategoryId,
  ExamQuestion,
  ExamsDataset,
  PosType,
  SentencesDataset,
  StudyStatus,
  UserProgress,
  WordEntry,
  YdsDataset,
} from './types';

const dataset = rawData as YdsDataset;
const sentencesDataset = rawSentences as SentencesDataset;
const examsDataset = rawExams as ExamsDataset;

type TabView = 'catalog' | 'sentences' | 'exam' | 'memory' | 'top' | 'flashcards' | 'sources';
type ThemeMode = 'light' | 'navy' | 'dark';
type PosFilter = 'all' | PosType;
type SortMode = 'frequency' | 'osym2020' | 'deneme' | 'alpha';
type ProgressFilter = 'all' | 'osym2020_only' | 'favorites' | 'unlearned' | 'learned';

const POS_META: Record<PosType, { label: string; short: string; badgeClass: string }> = {
  verb: { label: 'Fiiller (Verbs)', short: 'Fiil', badgeClass: 'badge-verb' },
  adjective: { label: 'Sıfatlar (Adjectives)', short: 'Sıfat', badgeClass: 'badge-adj' },
  noun: { label: 'İsimler (Nouns)', short: 'İsim', badgeClass: 'badge-noun' },
  phrasal_verb: { label: 'Phrasal Verbs', short: 'Phrasal Verb', badgeClass: 'badge-phrasal' },
  adverb: { label: 'Zarflar (Adverbs)', short: 'Zarf', badgeClass: 'badge-adv' },
  conjunction: { label: 'Bağlaç & Edatlar', short: 'Bağlaç / Edat', badgeClass: 'badge-conj' },
};

const SOURCE_CAT_LABELS: Record<string, string> = {
  osym_2020_2026: 'ÖSYM YDS (2020–2026 Açık %10 Kitapçıklar)',
  osym_arsiv: 'ÖSYM YDS & e-YDS Arşiv (2013–2019)',
  osym_yokdil: 'ÖSYM YÖKDİL Fen, Sağlık & Sosyal (2019–2026)',
  osym_ydt: 'ÖSYM YDT Yabancı Dil Testi (2018–2026 Tam Kitapçıklar)',
  turkiye_geneli_deneme: 'Türkiye Geneli & Kurumsal Deneme Sınavları',
  kelime_listeleri: 'Kurumsal Kelime, Fiil & Phrasal Verb Listeleri',
  user_added: 'Kullanıcı Tarafından Eklenen PDF’ler',
};

const STORAGE_PROGRESS_KEY = 'yds_2027_progress_v1';
const STORAGE_THEME_KEY = 'yds_2027_theme_v1';
const PAGE_SIZE = 36;
const SENT_PAGE_SIZE = 30;

function getDaysUntilApril2027(): number {
  const target = new Date('2027-04-04T09:00:00+03:00').getTime();
  const now = Date.now();
  return Math.max(0, Math.ceil((target - now) / (1000 * 60 * 60 * 24)));
}

function renderHighlightedSentence(sentence: string, target: string): React.ReactNode {
  if (!target) return sentence;
  const escaped = target.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const re = new RegExp(`(\\b${escaped}[a-z]*\\b)`, 'gi');
  const parts = sentence.split(re);
  return parts.map((part, i) =>
    re.test(part) ? (
      <span key={i} className="sentence-highlight">
        {part}
      </span>
    ) : (
      <React.Fragment key={i}>{part}</React.Fragment>
    )
  );
}

function shuffleArray<T>(arr: T[]): T[] {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export default function App() {
  const [activeTab, setActiveTab] = useState<TabView>('catalog');
  const [theme, setTheme] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem(STORAGE_THEME_KEY);
    if (saved === 'dark' || saved === 'navy' || saved === 'light') return saved;
    return 'light';
  });

  const [progress, setProgress] = useState<UserProgress>(() => {
    try {
      const raw = localStorage.getItem(STORAGE_PROGRESS_KEY);
      if (raw) return JSON.parse(raw) as UserProgress;
    } catch {
      // ignore invalid storage
    }
    return { favorites: [], statusMap: {} };
  });

  // Catalog state
  const [search, setSearch] = useState('');
  const [posFilter, setPosFilter] = useState<PosFilter>('all');
  const [sortMode, setSortMode] = useState<SortMode>('frequency');
  const [progressFilter, setProgressFilter] = useState<ProgressFilter>('all');
  const [page, setPage] = useState(1);

  // Sentences state
  const [sentSearch, setSentSearch] = useState('');
  const [sentPos, setSentPos] = useState<PosFilter>('all');
  const [sentSourceFilter, setSentSourceFilter] = useState<'all' | 'exam' | 'preprise'>('all');
  const [sentPage, setSentPage] = useState(1);

  // Exam practice state
  const [examCat, setExamCat] = useState<'all' | ExamCategoryId>('kelime');
  const [examSourceScope, setExamSourceScope] = useState<'all' | 'osym' | 'deneme'>('all');
  const [examCount, setExamCount] = useState<number>(10);
  const [examQueue, setExamQueue] = useState<ExamQuestion[]>([]);
  const [examIdx, setExamIdx] = useState(0);
  const [examAnswers, setExamAnswers] = useState<Record<string, 'A' | 'B' | 'C' | 'D' | 'E'>>({});
  const [examFinished, setExamFinished] = useState(false);
  const [examSoundOn, setExamSoundOn] = useState(true);

  // Flashcard state
  const [fcPos, setFcPos] = useState<PosFilter>('verb');
  const [fcIndex, setFcIndex] = useState(0);
  const [fcFlipped, setFcFlipped] = useState(false);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem(STORAGE_THEME_KEY, theme);
  }, [theme]);

  useEffect(() => {
    localStorage.setItem(STORAGE_PROGRESS_KEY, JSON.stringify(progress));
  }, [progress]);

  useEffect(() => {
    setPage(1);
  }, [search, posFilter, sortMode, progressFilter]);

  useEffect(() => {
    setSentPage(1);
  }, [sentSearch, sentPos, sentSourceFilter]);

  const favSet = useMemo(() => new Set(progress.favorites), [progress.favorites]);

  const wordAudioMap = useMemo(() => {
    const map: Record<string, string> = {};
    for (const w of dataset.words) {
      if (w.audio_file) map[w.word] = w.audio_file;
    }
    return map;
  }, []);

  const toggleFavorite = (word: string) => {
    setProgress((prev) => {
      const exists = prev.favorites.includes(word);
      return {
        ...prev,
        favorites: exists
          ? prev.favorites.filter((w) => w !== word)
          : [...prev.favorites, word],
      };
    });
  };

  const toggleLearned = (word: string) => {
    setProgress((prev) => {
      const cur: StudyStatus = prev.statusMap[word] || 'new';
      const next: StudyStatus = cur === 'learned' ? 'new' : 'learned';
      return {
        ...prev,
        statusMap: { ...prev.statusMap, [word]: next },
      };
    });
  };

  const learnedCount = useMemo(
    () => Object.values(progress.statusMap).filter((s) => s === 'learned').length,
    [progress.statusMap]
  );

  // Filtered Catalog
  const filteredWords = useMemo(() => {
    const q = search.trim().toLowerCase();
    let list = dataset.words.filter((w) => {
      if (posFilter !== 'all' && w.pos !== posFilter) return false;
      if (progressFilter === 'osym2020_only' && w.osym_2020_2026_hits === 0) return false;
      if (progressFilter === 'favorites' && !favSet.has(w.word)) return false;
      if (progressFilter === 'learned' && progress.statusMap[w.word] !== 'learned') return false;
      if (progressFilter === 'unlearned' && progress.statusMap[w.word] === 'learned') return false;
      if (!q) return true;
      return (
        w.word.toLowerCase().includes(q) ||
        w.meaning_tr.toLowerCase().includes(q) ||
        w.synonyms.some((s) => s.toLowerCase().includes(q))
      );
    });

    list = [...list];
    if (sortMode === 'frequency') {
      list.sort((a, b) => b.frequency_score - a.frequency_score || a.word.localeCompare(b.word));
    } else if (sortMode === 'osym2020') {
      list.sort(
        (a, b) =>
          b.osym_2020_2026_hits - a.osym_2020_2026_hits ||
          b.frequency_score - a.frequency_score
      );
    } else if (sortMode === 'deneme') {
      list.sort(
        (a, b) => b.deneme_hits - a.deneme_hits || b.frequency_score - a.frequency_score
      );
    } else {
      list.sort((a, b) => a.word.localeCompare(b.word));
    }
    return list;
  }, [search, posFilter, sortMode, progressFilter, favSet, progress.statusMap]);

  const totalPages = Math.max(1, Math.ceil(filteredWords.length / PAGE_SIZE));
  const pagedWords = useMemo(
    () => filteredWords.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE),
    [filteredWords, page]
  );

  // Filtered Sentences
  const filteredSentences = useMemo(() => {
    const q = sentSearch.trim().toLowerCase();
    return sentencesDataset.sentences.filter((s) => {
      if (sentPos !== 'all' && s.pos !== sentPos) return false;
      if (sentSourceFilter === 'preprise' && !s.source.includes('Preprise')) return false;
      if (sentSourceFilter === 'exam' && (s.source.includes('Preprise') || s.source.includes('Model'))) {
        return false;
      }
      if (!q) return true;
      return (
        s.target_word.toLowerCase().includes(q) ||
        s.sentence_en.toLowerCase().includes(q) ||
        s.sentence_tr.toLowerCase().includes(q) ||
        s.target_meaning_tr.toLowerCase().includes(q)
      );
    });
  }, [sentSearch, sentPos, sentSourceFilter]);

  const totalSentPages = Math.max(1, Math.ceil(filteredSentences.length / SENT_PAGE_SIZE));
  const pagedSentences = useMemo(
    () => filteredSentences.slice((sentPage - 1) * SENT_PAGE_SIZE, sentPage * SENT_PAGE_SIZE),
    [filteredSentences, sentPage]
  );

  // Exam Practice Engine
  const availableExamPool = useMemo(() => {
    return examsDataset.questions.filter((q) => {
      if (examCat !== 'all' && q.category !== examCat) return false;
      if (examSourceScope === 'osym' && q.provider !== 'ÖSYM') return false;
      if (examSourceScope === 'deneme' && q.provider === 'ÖSYM') return false;
      return true;
    });
  }, [examCat, examSourceScope]);

  const startExamSession = () => {
    const picked = shuffleArray(availableExamPool).slice(0, Math.min(examCount, availableExamPool.length));
    setExamQueue(picked);
    setExamIdx(0);
    setExamAnswers({});
    setExamFinished(false);
    if (examSoundOn && picked.length > 0) {
      playPromptAudio('exam_start');
    }
  };

  useEffect(() => {
    if (activeTab === 'exam' && examQueue.length === 0 && availableExamPool.length > 0) {
      const picked = shuffleArray(availableExamPool).slice(0, Math.min(examCount, availableExamPool.length));
      setExamQueue(picked);
      setExamIdx(0);
      setExamAnswers({});
      setExamFinished(false);
    }
  }, [activeTab, availableExamPool, examCount, examQueue.length]);

  const examScore = useMemo(() => {
    let correct = 0;
    let answered = 0;
    for (const q of examQueue) {
      const chosen = examAnswers[q.id];
      if (chosen) {
        answered += 1;
        if (chosen === q.answer) correct += 1;
      }
    }
    return { correct, answered, wrong: answered - correct };
  }, [examQueue, examAnswers]);

  // Flashcard deck
  const flashcardDeck = useMemo(() => {
    const base =
      fcPos === 'all'
        ? dataset.words
        : dataset.words.filter((w) => w.pos === fcPos);
    return base.filter((w) => w.meaning_tr).slice(0, 120);
  }, [fcPos]);

  useEffect(() => {
    setFcIndex(0);
    setFcFlipped(false);
  }, [fcPos]);

  useEffect(() => {
    if (activeTab !== 'flashcards') return;
    const onKey = (e: KeyboardEvent) => {
      if (e.code === 'Space') {
        e.preventDefault();
        setFcFlipped((f) => !f);
      } else if (e.code === 'ArrowRight') {
        setFcFlipped(false);
        setFcIndex((i) => (flashcardDeck.length ? (i + 1) % flashcardDeck.length : 0));
      } else if (e.code === 'ArrowLeft') {
        setFcFlipped(false);
        setFcIndex((i) =>
          flashcardDeck.length ? (i - 1 + flashcardDeck.length) % flashcardDeck.length : 0
        );
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [activeTab, flashcardDeck.length]);

  const topByPos = useMemo(() => {
    const groups: Record<PosType, WordEntry[]> = {
      verb: [],
      adjective: [],
      noun: [],
      phrasal_verb: [],
      adverb: [],
      conjunction: [],
    };
    for (const w of dataset.words) {
      if (groups[w.pos] && groups[w.pos].length < 10 && w.meaning_tr) {
        groups[w.pos].push(w);
      }
    }
    return groups;
  }, []);

  const exportProgress = () => {
    const blob = new Blob([JSON.stringify(progress, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'yds-2027-calisma-ilerlemem.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const daysLeft = getDaysUntilApril2027();

  return (
    <div>
      {/* Apple Frosted Top Navigation */}
      <header className="apple-navbar">
        <div className="navbar-inner">
          <div className="brand">
            <div className="brand-icon">
              <GraduationCapIcon size={21} />
            </div>
            <div>
              <div className="brand-title">YDS 2027 Studio</div>
              <div className="brand-subtitle">
                Aria Neural Ses · Kelime, Cümle & Gerçek Sınav Pratiği
              </div>
            </div>
          </div>

          <nav className="segmented-control" aria-label="Görünümler">
            <button
              className={`segment-btn ${activeTab === 'catalog' ? 'active' : ''}`}
              onClick={() => setActiveTab('catalog')}
            >
              <BookClosedIcon size={16} />
              <span>Kelimeler</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'sentences' ? 'active' : ''}`}
              onClick={() => setActiveTab('sentences')}
            >
              <QuoteBubbleIcon size={16} />
              <span>Örnek Cümleler</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'exam' ? 'active' : ''}`}
              onClick={() => setActiveTab('exam')}
            >
              <ChecklistIcon size={16} />
              <span>Örnek YDS Sınavı</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'memory' ? 'active' : ''}`}
              onClick={() => setActiveTab('memory')}
            >
              <SparklesIcon size={16} />
              <span>Hafıza Oyunu</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'top' ? 'active' : ''}`}
              onClick={() => setActiveTab('top')}
            >
              <ChartBarIcon size={16} />
              <span>En Çok Çıkanlar</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'flashcards' ? 'active' : ''}`}
              onClick={() => setActiveTab('flashcards')}
            >
              <RectangleStackIcon size={16} />
              <span>Kartlar</span>
            </button>
            <button
              className={`segment-btn ${activeTab === 'sources' ? 'active' : ''}`}
              onClick={() => setActiveTab('sources')}
            >
              <DocTextIcon size={16} />
              <span>PDF Kaynakları</span>
            </button>
          </nav>

          <div className="nav-actions">
            <div className="date-pill-group">
              <div className="appdate-pill" title="2027-YDS/1 Başvuru Tarihleri: 3 Şubat 2027 – 11 Şubat 2027">
                <span>Başvuru: 3–11 Şub 2027</span>
              </div>
              <div className="countdown-pill" title="Hedef Sınav: Nisan 2027 YDS">
                <ClockIcon size={14} />
                <span>Nisan 2027 · {daysLeft} gün</span>
              </div>
            </div>
            <button
              className="icon-btn"
              onClick={exportProgress}
              title="Çalışma İlerlemeni Dışa Aktar (JSON)"
              aria-label="İlerlemeyi dışa aktar"
            >
              <SquareAndArrowUpIcon size={17} />
            </button>
            <div className="theme-pill" role="group" aria-label="Tema seçimi">
              <button
                className={`theme-opt ${theme === 'light' ? 'active' : ''}`}
                onClick={() => setTheme('light')}
                title="Açık Tema"
              >
                Açık
              </button>
              <button
                className={`theme-opt ${theme === 'navy' ? 'active' : ''}`}
                onClick={() => setTheme('navy')}
                title="Hafif Koyu Lacivert Tema"
              >
                Lacivert
              </button>
              <button
                className={`theme-opt ${theme === 'dark' ? 'active' : ''}`}
                onClick={() => setTheme('dark')}
                title="Koyu Tema"
              >
                Koyu
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="main-container">
        {/* Hero & Summary Cards */}
        <section className="hero-card">
          <div>
            <div className="hero-eyebrow">
              <FlameIcon size={14} />
              <span>2020–2026 ÖSYM YDS + Türkiye Geneli Denemeler + Aria Neural Ses (.m4a)</span>
            </div>
            <h1 className="hero-title">YDS 2027 Akıllı Kelime, Cümle & Sınav Stüdyosu</h1>
            <p className="hero-desc">
              Toplanan <strong>{dataset.stats.total_pdfs} adet PDF</strong> üzerinden çıkarılan{' '}
              <strong>{dataset.stats.total_words.toLocaleString('tr-TR')} sınıflandırılmış kelime</strong>,{' '}
              <strong>{sentencesDataset.total_sentences.toLocaleString('tr-TR')} Türkçe çevirili örnek cümle</strong> ve{' '}
              <strong>{examsDataset.total_questions} cevap anahtarlı gerçek YDS/Deneme sorusu</strong> tek arayüzde.
            </p>
          </div>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-header">
              <span>İncelenen PDF</span>
              <DocTextIcon size={16} />
            </div>
            <div className="stat-value">{dataset.stats.parsed_pdfs}</div>
            <div className="stat-meta">
              Toplam {dataset.stats.total_pdfs} PDF ({dataset.stats.image_only_pdfs} görsel örnek)
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-header">
              <span>Sınıflandırılan Kelime</span>
              <BookClosedIcon size={16} />
            </div>
            <div className="stat-value">{dataset.stats.total_words.toLocaleString('tr-TR')}</div>
            <div className="stat-meta">
              {dataset.stats.pos_counts.verb || 0} fiil · {dataset.stats.pos_counts.adjective || 0} sıfat ·{' '}
              {dataset.stats.pos_counts.phrasal_verb || 0} phrasal
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-header">
              <span>Örnek Cümle & Sınav</span>
              <ChecklistIcon size={16} />
            </div>
            <div className="stat-value">{examsDataset.total_questions}</div>
            <div className="stat-meta">
              Sınav sorusu · {sentencesDataset.total_sentences.toLocaleString('tr-TR')} cümle
            </div>
          </div>
          <div className="stat-card">
            <div className="stat-header">
              <span>Senin İlerlemen</span>
              <CheckmarkCircleIcon size={16} />
            </div>
            <div className="stat-value">{learnedCount}</div>
            <div className="stat-meta">
              Öğrenildi · {favSet.size} favori (tarayıcıda saklanır)
            </div>
          </div>
        </section>

        {/* VIEW 1: CATALOG */}
        {activeTab === 'catalog' && (
          <>
            <section className="toolbar-card">
              <div className="toolbar-row">
                <div className="search-box">
                  <MagnifyingGlassIcon size={16} />
                  <input
                    type="text"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder="İngilizce kelime, Türkçe anlam veya eş anlamlı ara..."
                  />
                  {search && (
                    <button onClick={() => setSearch('')} aria-label="Aramayı temizle">
                      <XmarkCircleIcon size={16} />
                    </button>
                  )}
                </div>

                <select
                  className="apple-select"
                  value={progressFilter}
                  onChange={(e) => setProgressFilter(e.target.value as ProgressFilter)}
                  aria-label="Kapsam filtresi"
                >
                  <option value="all">Tüm Kayıtlar</option>
                  <option value="osym2020_only">ÖSYM 2020–2026’da Geçenler</option>
                  <option value="favorites">Favorilerim ({favSet.size})</option>
                  <option value="unlearned">Henüz Öğrenmediklerim</option>
                  <option value="learned">Öğrendiklerim ({learnedCount})</option>
                </select>

                <select
                  className="apple-select"
                  value={sortMode}
                  onChange={(e) => setSortMode(e.target.value as SortMode)}
                  aria-label="Sıralama"
                >
                  <option value="frequency">En Çok Çıkan (Genel Frekans)</option>
                  <option value="osym2020">2020–2026 ÖSYM Sıklığı</option>
                  <option value="deneme">Deneme Sınavı Sıklığı</option>
                  <option value="alpha">Alfabetik (A–Z)</option>
                </select>
              </div>

              <div className="chip-row">
                <button
                  className={`pos-chip ${posFilter === 'all' ? 'active' : ''}`}
                  onClick={() => setPosFilter('all')}
                >
                  <span>Tümü</span>
                  <span className="pos-count">{dataset.stats.total_words}</span>
                </button>
                {(Object.keys(POS_META) as PosType[]).map((pos) => (
                  <button
                    key={pos}
                    className={`pos-chip ${posFilter === pos ? 'active' : ''}`}
                    onClick={() => setPosFilter(pos)}
                  >
                    <span>{POS_META[pos].label}</span>
                    <span className="pos-count">{dataset.stats.pos_counts[pos] || 0}</span>
                  </button>
                ))}
              </div>
            </section>

            <div style={{ marginBottom: 12, fontSize: 13, color: 'var(--text-secondary)' }}>
              <strong>{filteredWords.length.toLocaleString('tr-TR')}</strong> sonuç listeleniyor
              {totalPages > 1 ? ` · Sayfa ${page} / ${totalPages}` : ''}
            </div>

            <section className="word-grid">
              {pagedWords.map((item) => {
                const isFav = favSet.has(item.word);
                const isLearned = progress.statusMap[item.word] === 'learned';
                const posInfo = POS_META[item.pos] || POS_META.noun;

                return (
                  <article
                    key={item.word}
                    className={`word-card ${isLearned ? 'learned' : ''}`}
                  >
                    <div className="word-top">
                      <div className="word-title-group">
                        <div className="word-en">
                          <span>{item.word}</span>
                          <button
                            className="speak-btn"
                            onClick={() => playWordAudio(item.audio_file)}
                            title="İngilizce Telaffuzu Dinle (AriaNeural .m4a)"
                            aria-label={`${item.word} telaffuzu`}
                          >
                            <SpeakerWaveIcon size={14} />
                          </button>
                        </div>
                        {item.ipa && (
                          <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>
                            {item.ipa}
                          </span>
                        )}
                      </div>

                      <div className="word-actions">
                        <button
                          className={`action-icon-btn ${isFav ? 'fav' : ''}`}
                          onClick={() => toggleFavorite(item.word)}
                          title={isFav ? 'Favorilerden çıkar' : 'Favoriye ekle'}
                          aria-label="Favori"
                        >
                          <StarIcon size={17} filled={isFav} />
                        </button>
                        <button
                          className={`action-icon-btn ${isLearned ? 'done' : ''}`}
                          onClick={() => toggleLearned(item.word)}
                          title={isLearned ? 'Öğrenildi işaretini kaldır' : 'Öğrendim olarak işaretle'}
                          aria-label="Öğrendim"
                        >
                          <CheckmarkCircleIcon size={18} filled={isLearned} />
                        </button>
                      </div>
                    </div>

                    <div className="badge-row">
                      <span className={`badge ${posInfo.badgeClass}`}>{posInfo.short}</span>
                      {item.cefr && <span className="badge badge-freq">{item.cefr}</span>}
                      <span className="badge badge-exam" title="Bileşik YDS Frekans Puanı">
                        <FlameIcon size={12} /> {item.frequency_score} puan
                      </span>
                      {item.osym_2020_2026_hits > 0 && (
                        <span className="badge badge-freq">
                          2020–26 ÖSYM: {item.osym_2020_2026_hits}x
                        </span>
                      )}
                      {item.deneme_hits > 0 && (
                        <span className="badge badge-freq">Deneme: {item.deneme_hits}x</span>
                      )}
                    </div>

                    <div className="word-tr">
                      {item.meaning_tr || (
                        <span style={{ color: 'var(--text-tertiary)', fontStyle: 'italic' }}>
                          Sınav seçeneklerinden derlendi
                        </span>
                      )}
                    </div>

                    {item.synonyms.length > 0 && (
                      <div className="synonyms-line">
                        <strong>Eş / Yakın Anlam:</strong> {item.synonyms.join(', ')}
                      </div>
                    )}

                    {item.tip && (
                      <div className="synonyms-line">
                        <strong>İpucu:</strong> {item.tip}
                      </div>
                    )}

                    {item.example && (
                      <div className="context-box">
                        <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8, alignItems: 'flex-start' }}>
                          <span>“{item.example}”</span>
                          {item.example_audio_file && (
                            <button
                              className="speak-btn"
                              style={{ flexShrink: 0 }}
                              onClick={() => playSentenceAudio(item.example_audio_file)}
                              title="Örnek Cümleyi Dinle (AriaNeural .m4a)"
                              aria-label="Cümleyi dinle"
                            >
                              <SpeakerWaveIcon size={13} />
                            </button>
                          )}
                        </div>
                        {item.example_tr && (
                          <div className="context-source" style={{ color: 'var(--text-secondary)', marginTop: 6 }}>
                            {item.example_tr}
                          </div>
                        )}
                      </div>
                    )}
                  </article>
                );
              })}
            </section>

            {totalPages > 1 && (
              <div className="pagination-bar">
                <button
                  className="pill-btn"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  Önceki
                </button>
                <span style={{ fontSize: 13.5, color: 'var(--text-secondary)' }}>
                  Sayfa {page} / {totalPages}
                </span>
                <button
                  className="pill-btn"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                >
                  Sonraki
                </button>
              </div>
            )}
          </>
        )}

        {/* VIEW 2: EXAMPLE SENTENCES */}
        {activeTab === 'sentences' && (
          <>
            <section className="toolbar-card">
              <div className="toolbar-row">
                <div className="search-box">
                  <MagnifyingGlassIcon size={16} />
                  <input
                    type="text"
                    value={sentSearch}
                    onChange={(e) => setSentSearch(e.target.value)}
                    placeholder="Hedef kelime, İngilizce cümle veya Türkçe çeviri ara..."
                  />
                  {sentSearch && (
                    <button onClick={() => setSentSearch('')} aria-label="Aramayı temizle">
                      <XmarkCircleIcon size={16} />
                    </button>
                  )}
                </div>

                <select
                  className="apple-select"
                  value={sentSourceFilter}
                  onChange={(e) => setSentSourceFilter(e.target.value as 'all' | 'exam' | 'preprise')}
                  aria-label="Cümle kaynağı"
                >
                  <option value="all">Tüm Cümle Kaynakları ({sentencesDataset.total_sentences})</option>
                  <option value="exam">Gerçek ÖSYM & Deneme Cümleleri</option>
                  <option value="preprise">Preprise Akademik Örnekler</option>
                </select>
              </div>

              <div className="chip-row">
                <button
                  className={`pos-chip ${sentPos === 'all' ? 'active' : ''}`}
                  onClick={() => setSentPos('all')}
                >
                  Tümü
                </button>
                {(Object.keys(POS_META) as PosType[]).map((pos) => (
                  <button
                    key={pos}
                    className={`pos-chip ${sentPos === pos ? 'active' : ''}`}
                    onClick={() => setSentPos(pos)}
                  >
                    {POS_META[pos].label}
                  </button>
                ))}
              </div>
            </section>

            <div style={{ marginBottom: 12, fontSize: 13, color: 'var(--text-secondary)' }}>
              <strong>{filteredSentences.length.toLocaleString('tr-TR')}</strong> örnek cümle
              {totalSentPages > 1 ? ` · Sayfa ${sentPage} / ${totalSentPages}` : ''}
            </div>

            <section className="sentence-list">
              {pagedSentences.map((item) => {
                const posInfo = POS_META[item.pos] || POS_META.noun;
                return (
                  <article key={item.id} className="sentence-card">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                      <div className="badge-row">
                        <span className={`badge ${posInfo.badgeClass}`}>{posInfo.short}</span>
                        <button
                          className="badge badge-freq"
                          onClick={() => playWordAudio(wordAudioMap[item.target_word])}
                          title="Hedef kelimeyi dinle"
                          style={{ cursor: 'pointer' }}
                        >
                          <SpeakerWaveIcon size={12} /> {item.target_word}
                        </button>
                        {item.target_meaning_tr && (
                          <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>
                            ({item.target_meaning_tr.split(';')[0]})
                          </span>
                        )}
                      </div>

                      <button
                        className="speak-btn"
                        onClick={() => playSentenceAudio(item.audio_file)}
                        title="Cümleyi AriaNeural (.m4a) ile dinle"
                        aria-label="Cümleyi seslendir"
                      >
                        <SpeakerWaveIcon size={14} />
                      </button>
                    </div>

                    <div className="sentence-en">
                      {renderHighlightedSentence(item.sentence_en, item.target_word)}
                    </div>

                    <div className="sentence-tr">
                      {item.sentence_tr || 'Türkçe çeviri yüklenmedi.'}
                    </div>

                    <div style={{ fontSize: 11.5, color: 'var(--text-tertiary)' }}>
                      Kaynak: {item.source}
                    </div>
                  </article>
                );
              })}
            </section>

            {totalSentPages > 1 && (
              <div className="pagination-bar">
                <button
                  className="pill-btn"
                  disabled={sentPage <= 1}
                  onClick={() => setSentPage((p) => Math.max(1, p - 1))}
                >
                  Önceki
                </button>
                <span style={{ fontSize: 13.5, color: 'var(--text-secondary)' }}>
                  Sayfa {sentPage} / {totalSentPages}
                </span>
                <button
                  className="pill-btn"
                  disabled={sentPage >= totalSentPages}
                  onClick={() => setSentPage((p) => Math.min(totalSentPages, p + 1))}
                >
                  Sonraki
                </button>
              </div>
            )}
          </>
        )}

        {/* VIEW 3: YDS PRACTICE EXAM BY CATEGORY */}
        {activeTab === 'exam' && (
          <section className="exam-shell">
            <div className="toolbar-card">
              <div className="toolbar-row">
                <select
                  className="apple-select"
                  value={examCat}
                  onChange={(e) => {
                    setExamCat(e.target.value as 'all' | ExamCategoryId);
                    setExamQueue([]);
                  }}
                  aria-label="YDS Soru Kategorisi"
                >
                  <option value="all">Karma YDS Denemesi (Tüm Kategoriler · {examsDataset.total_questions})</option>
                  {examsDataset.categories.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.label} ({c.count} soru)
                    </option>
                  ))}
                </select>

                <select
                  className="apple-select"
                  value={examSourceScope}
                  onChange={(e) => {
                    setExamSourceScope(e.target.value as 'all' | 'osym' | 'deneme');
                    setExamQueue([]);
                  }}
                  aria-label="Sınav kaynağı"
                >
                  <option value="all">ÖSYM + Türkiye Geneli Denemeler</option>
                  <option value="osym">Sadece ÖSYM YDS Çıkmış Sorular</option>
                  <option value="deneme">Sadece Türkiye Geneli & Deneme Soruları</option>
                </select>

                <select
                  className="apple-select"
                  value={examCount}
                  onChange={(e) => {
                    setExamCount(Number(e.target.value));
                    setExamQueue([]);
                  }}
                  aria-label="Soru sayısı"
                >
                  <option value={10}>10 Soru</option>
                  <option value={20}>20 Soru</option>
                  <option value={40}>40 Soru (Mini YDS)</option>
                  <option value={80}>80 Soru (Tam YDS)</option>
                </select>

                <button
                  className="pill-btn primary"
                  onClick={startExamSession}
                  disabled={availableExamPool.length === 0}
                >
                  <ArrowClockwiseIcon size={15} /> Yeni Test Başlat
                </button>
              </div>

              <div className="chip-row" style={{ justifyContent: 'space-between' }}>
                <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                  Seçili havuzda <strong>{availableExamPool.length}</strong> gerçek sınav sorusu bulunuyor.
                </span>
                <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, fontSize: 13, cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={examSoundOn}
                    onChange={(e) => setExamSoundOn(e.target.checked)}
                  />
                  Sesli geri bildirim (AriaNeural)
                </label>
              </div>
            </div>

            {examQueue.length > 0 && !examFinished && (() => {
              const q = examQueue[examIdx];
              const chosen = examAnswers[q.id];
              const isAnswered = Boolean(chosen);

              return (
                <article className="exam-question-card">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                    <div className="badge-row">
                      <span className="badge badge-verb">{q.category_label}</span>
                      <span className="badge badge-freq">
                        Soru {examIdx + 1} / {examQueue.length}
                      </span>
                      <span className="badge badge-exam">
                        Doğru: {examScore.correct} · Yanlış: {examScore.wrong}
                      </span>
                    </div>
                    <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>
                      {q.source} · Orijinal Soru #{q.qnum}
                    </span>
                  </div>

                  {q.passage && (
                    <div className="exam-passage">
                      <div style={{ fontSize: 11.5, fontWeight: 700, color: 'var(--apple-blue)', marginBottom: 6 }}>
                        OKUMA PARÇASI / CLOZE METNİ
                      </div>
                      {q.passage}
                    </div>
                  )}

                  <div className="exam-stem">{q.stem}</div>

                  <div className="exam-options">
                    {(['A', 'B', 'C', 'D', 'E'] as const).map((letter) => {
                      const val = q.options[letter];
                      let cls = 'exam-option-btn';
                      if (isAnswered) {
                        if (letter === q.answer) cls += ' correct';
                        else if (letter === chosen) cls += ' wrong';
                      } else if (chosen === letter) {
                        cls += ' selected';
                      }

                      return (
                        <button
                          key={letter}
                          className={cls}
                          disabled={isAnswered}
                          onClick={() => {
                            setExamAnswers((prev) => ({ ...prev, [q.id]: letter }));
                            if (examSoundOn) {
                              playPromptAudio(letter === q.answer ? 'correct' : 'try_again');
                            }
                          }}
                        >
                          <span className="option-letter">{letter}</span>
                          <span>{val}</span>
                        </button>
                      );
                    })}
                  </div>

                  {isAnswered && (
                    <div
                      className="info-banner"
                      style={{
                        marginBottom: 0,
                        background: chosen === q.answer ? 'var(--apple-green-soft)' : 'var(--apple-pink-soft)',
                        borderColor: chosen === q.answer ? 'var(--apple-green)' : 'var(--apple-pink)',
                      }}
                    >
                      {chosen === q.answer ? (
                        <strong>Doğru cevap ({q.answer})!</strong>
                      ) : (
                        <>
                          <strong>Yanlış ({chosen}).</strong> Doğru cevap: <strong>{q.answer} — {q.options[q.answer]}</strong>
                        </>
                      )}
                    </div>
                  )}

                  <div className="flashcard-controls">
                    <button
                      className="pill-btn"
                      disabled={examIdx === 0}
                      onClick={() => setExamIdx((i) => Math.max(0, i - 1))}
                    >
                      Önceki Soru
                    </button>

                    {examIdx < examQueue.length - 1 ? (
                      <button
                        className="pill-btn primary"
                        onClick={() => setExamIdx((i) => i + 1)}
                      >
                        Sonraki Soru →
                      </button>
                    ) : (
                      <button
                        className="pill-btn primary"
                        onClick={() => {
                          setExamFinished(true);
                          if (examSoundOn) playPromptAudio('exam_complete');
                        }}
                      >
                        Sınavı Bitir & Sonucu Gör
                      </button>
                    )}
                  </div>
                </article>
              );
            })()}

            {examFinished && (
              <div className="exam-question-card" style={{ textAlign: 'center', alignItems: 'center' }}>
                <div className="badge badge-conj" style={{ fontSize: 13 }}>Deneme Tamamlandı</div>
                <h2 style={{ fontSize: 28, fontWeight: 700 }}>
                  {examScore.correct} / {examQueue.length} Doğru
                </h2>
                <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>
                  Başarı Oranı: <strong>%{Math.round((examScore.correct / Math.max(1, examQueue.length)) * 100)}</strong> ·
                  Tahmini 100 üzerinden YDS puanı: <strong>{Math.round((examScore.correct / Math.max(1, examQueue.length)) * 100)}</strong>
                </p>
                <div style={{ display: 'flex', gap: 10, marginTop: 8 }}>
                  <button className="pill-btn" onClick={() => setExamFinished(false)}>
                    Sorulara Dön
                  </button>
                  <button className="pill-btn primary" onClick={startExamSession}>
                    <ArrowClockwiseIcon size={15} /> Yeni Deneme Başlat
                  </button>
                </div>
              </div>
            )}
          </section>
        )}

        {/* VIEW 4: MEMORY GAME */}
        {activeTab === 'memory' && (
          <MemoryGame words={dataset.words} posMeta={POS_META} />
        )}

        {/* VIEW 5: TOP RANKINGS BY POS */}
        {activeTab === 'top' && (
          <section className="sources-grid">
            {(Object.keys(POS_META) as PosType[]).map((pos) => {
              const items = topByPos[pos] || [];
              const maxScore = items[0]?.frequency_score || 1;
              return (
                <div key={pos} className="source-card" style={{ padding: 20, gap: 12 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span className={`badge ${POS_META[pos].badgeClass}`}>
                      {POS_META[pos].label}
                    </span>
                    <button
                      style={{ fontSize: 12.5, color: 'var(--apple-blue)', fontWeight: 600 }}
                      onClick={() => {
                        setPosFilter(pos);
                        setActiveTab('catalog');
                      }}
                    >
                      Tümünü Gör →
                    </button>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
                    {items.map((w, idx) => (
                      <div key={w.word} style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13.5 }}>
                          <span>
                            <strong>{idx + 1}. {w.word}</strong>{' '}
                            <span style={{ color: 'var(--text-secondary)', fontSize: 12.5 }}>
                              — {w.meaning_tr.split(';')[0]}
                            </span>
                          </span>
                          <span style={{ fontWeight: 600, fontSize: 12, color: 'var(--apple-orange)' }}>
                            {w.frequency_score}p
                          </span>
                        </div>
                        <div
                          style={{
                            height: 5,
                            borderRadius: 99,
                            background: 'var(--bg-pill)',
                            overflow: 'hidden',
                          }}
                        >
                          <div
                            style={{
                              width: `${Math.max(12, Math.round((w.frequency_score / maxScore) * 100))}%`,
                              height: '100%',
                              background: 'var(--apple-blue)',
                              borderRadius: 99,
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </section>
        )}

        {/* VIEW 5: FLASHCARDS */}
        {activeTab === 'flashcards' && (
          <section className="flashcard-shell">
            <div className="toolbar-card" style={{ marginBottom: 0 }}>
              <div className="chip-row" style={{ justifyContent: 'center' }}>
                {(Object.keys(POS_META) as PosType[]).map((pos) => (
                  <button
                    key={pos}
                    className={`pos-chip ${fcPos === pos ? 'active' : ''}`}
                    onClick={() => setFcPos(pos)}
                  >
                    {POS_META[pos].label}
                  </button>
                ))}
              </div>
            </div>

            {flashcardDeck.length > 0 ? (
              <>
                {(() => {
                  const card = flashcardDeck[fcIndex];
                  const isLearned = progress.statusMap[card.word] === 'learned';
                  return (
                    <>
                      <div
                        className="flashcard"
                        onClick={() => setFcFlipped((f) => !f)}
                        role="button"
                        tabIndex={0}
                      >
                        <div className="badge-row">
                          <span className={`badge ${POS_META[card.pos].badgeClass}`}>
                            {POS_META[card.pos].short}
                          </span>
                          <span className="badge badge-exam">
                            {fcIndex + 1} / {flashcardDeck.length}
                          </span>
                          <span className="badge badge-freq">
                            {card.frequency_score} puan
                          </span>
                        </div>

                        <div className="flashcard-word">{card.word}</div>

                        {card.ipa && (
                          <div style={{ color: 'var(--text-tertiary)', fontSize: 14 }}>{card.ipa}</div>
                        )}

                        {!fcFlipped ? (
                          <div style={{ color: 'var(--text-secondary)', fontSize: 14, marginTop: 8 }}>
                            Anlam ve örnek cümle için karta tıkla (veya Boşluk tuşuna bas)
                          </div>
                        ) : (
                          <div style={{ display: 'flex', flexDirection: 'column', gap: 10, maxWidth: 520 }}>
                            <div style={{ fontSize: 19, fontWeight: 600, color: 'var(--apple-blue)' }}>
                              {card.meaning_tr}
                            </div>
                            {card.synonyms.length > 0 && (
                              <div style={{ fontSize: 13.5, color: 'var(--text-secondary)' }}>
                                <strong>Eş anlam:</strong> {card.synonyms.join(', ')}
                              </div>
                            )}
                            {card.example && (
                              <div className="context-box">
                                <div>“{card.example}”</div>
                                {card.example_tr && (
                                  <div className="context-source" style={{ color: 'var(--text-secondary)', marginTop: 6 }}>
                                    {card.example_tr}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        )}
                      </div>

                      <div className="flashcard-controls">
                        <button
                          className="pill-btn"
                          onClick={() => {
                            setFcFlipped(false);
                            setFcIndex((i) => (i - 1 + flashcardDeck.length) % flashcardDeck.length);
                          }}
                        >
                          Önceki
                        </button>

                        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', justifyContent: 'center' }}>
                          <button
                            className="pill-btn"
                            onClick={() => playWordAudio(card.audio_file)}
                          >
                            <SpeakerWaveIcon size={16} /> Kelime
                          </button>
                          {card.example_audio_file && (
                            <button
                              className="pill-btn"
                              onClick={() => playSentenceAudio(card.example_audio_file)}
                            >
                              <SpeakerWaveIcon size={16} /> Cümle
                            </button>
                          )}
                          <button
                            className={`pill-btn ${isLearned ? 'green' : 'primary'}`}
                            onClick={() => toggleLearned(card.word)}
                          >
                            <CheckmarkCircleIcon size={16} filled={isLearned} />
                            {isLearned ? 'Öğrenildi' : 'Öğrendim'}
                          </button>
                          <button
                            className="pill-btn"
                            onClick={() => setFcFlipped((f) => !f)}
                          >
                            <ArrowClockwiseIcon size={16} /> Çevir
                          </button>
                        </div>

                        <button
                          className="pill-btn"
                          onClick={() => {
                            setFcFlipped(false);
                            setFcIndex((i) => (i + 1) % flashcardDeck.length);
                          }}
                        >
                          Sonraki
                        </button>
                      </div>
                    </>
                  );
                })()}
              </>
            ) : (
              <div className="source-card">Bu kategoride kart bulunamadı.</div>
            )}
          </section>
        )}

        {/* VIEW 6: PDF SOURCES */}
        {activeTab === 'sources' && (
          <>
            <div className="info-banner">
              <strong>Şeffaf Veri & Ses Standardı:</strong> Tüm İngilizce seslendirmeler tarayıcı TTS
              yerine önceden üretilmiş <strong>en-US-AriaNeural</strong> (<code>rate="-8%"</code>,{' '}
              <code>24000 Hz Mono AAC 32k .m4a</code>) dosyalarından çalınır. Kendi ÖSYM AİS veya
              Remzi Hoca PDF’lerinizi <code>pdfs/kendi-eklediklerim/</code> klasörüne atıp{' '}
              <code>.venv/bin/python scripts/analyze_pdfs.py</code> komutunu çalıştırarak arayüzü
              güncelleyebilirsiniz.
            </div>

            {Object.entries(SOURCE_CAT_LABELS).map(([catKey, catTitle]) => {
              const items = dataset.sources.filter((s) => s.category === catKey);
              if (items.length === 0) return null;
              return (
                <div key={catKey} style={{ marginBottom: 24 }}>
                  <h2 style={{ fontSize: 17, fontWeight: 700, marginBottom: 10 }}>
                    {catTitle} ({items.length})
                  </h2>
                  <div className="sources-grid">
                    {items.map((src) => (
                      <div key={src.filename} className="source-card">
                        <div className="source-title">{src.title}</div>
                        <div className="source-meta">
                          <span>{src.provider}</span>
                          <span>· {src.pages} sayfa</span>
                          {src.questions_parsed > 0 && (
                            <span>· {src.questions_parsed} soru tarandı</span>
                          )}
                          {src.words_extracted > 0 && (
                            <span>· {src.words_extracted} kelime çıkarıldı</span>
                          )}
                          <span
                            className={`badge ${
                              src.status === 'parsed' ? 'badge-conj' : 'badge-phrasal'
                            }`}
                          >
                            {src.status === 'parsed'
                              ? 'Metin Analiz Edildi'
                              : 'Görsel Tabanlı Örnek PDF'}
                          </span>
                        </div>
                        <div style={{ fontSize: 11.5, color: 'var(--text-tertiary)' }}>
                          {src.filename}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </>
        )}
      </main>

      <SelectionTranslator
        words={dataset.words}
        sentences={sentencesDataset.sentences}
      />
    </div>
  );
}
