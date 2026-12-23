export type PosType =
  | 'verb'
  | 'adjective'
  | 'noun'
  | 'phrasal_verb'
  | 'adverb'
  | 'conjunction';

export interface ExamContext {
  source: string;
  qnum: number;
  snippet: string;
}

export interface WordEntry {
  word: string;
  pos: PosType;
  meaning_tr: string;
  synonyms: string[];
  ipa: string;
  cefr: string;
  tip: string;
  function_tr: string;
  example: string;
  example_tr?: string;
  audio_file?: string;
  example_audio_file?: string;
  yds_history: string;
  reported_sessions: number;
  osym_2020_2026_hits: number;
  osym_arsiv_hits: number;
  deneme_hits: number;
  vocab_option_hits: number;
  exam_contexts: ExamContext[];
  sources: string[];
  frequency_score: number;
  total_exam_hits: number;
}

export interface PdfSource {
  filename: string;
  title: string;
  category:
    | 'osym_2020_2026'
    | 'osym_arsiv'
    | 'osym_yokdil'
    | 'osym_ydt'
    | 'turkiye_geneli_deneme'
    | 'kelime_listeleri'
    | 'user_added';
  provider: string;
  year?: number | null;
  pages: number;
  chars: number;
  questions_parsed: number;
  words_extracted: number;
  status: 'parsed' | 'image_only' | 'error';
}

export interface YdsDataset {
  generated_at: string;
  stats: {
    total_pdfs: number;
    parsed_pdfs: number;
    image_only_pdfs: number;
    total_questions_parsed: number;
    total_words: number;
    pos_counts: Record<PosType, number>;
  };
  sources: PdfSource[];
  words: WordEntry[];
}

export interface SentenceItem {
  id: string;
  target_word: string;
  pos: PosType;
  target_meaning_tr: string;
  sentence_en: string;
  sentence_tr: string;
  source: string;
  audio_file: string;
  frequency_score: number;
}

export interface SentencesDataset {
  total_sentences: number;
  sentences: SentenceItem[];
}

export type ExamCategoryId =
  | 'kelime'
  | 'phrasal'
  | 'gramer_baglac'
  | 'cloze'
  | 'cumle_tamamlama'
  | 'ceviri'
  | 'okuma'
  | 'diyalog'
  | 'yakin_anlam'
  | 'paragraf_tamamlama'
  | 'anlam_bozan';

export interface ExamQuestion {
  id: string;
  source: string;
  provider: string;
  year: number;
  qnum: number;
  category: ExamCategoryId;
  category_label: string;
  passage: string;
  stem: string;
  options: Record<'A' | 'B' | 'C' | 'D' | 'E', string>;
  answer: 'A' | 'B' | 'C' | 'D' | 'E';
}

export interface ExamsDataset {
  total_questions: number;
  categories: { id: ExamCategoryId; label: string; count: number }[];
  questions: ExamQuestion[];
}

export type StudyStatus = 'new' | 'learned' | 'review';

export interface UserProgress {
  favorites: string[];
  statusMap: Record<string, StudyStatus>;
}
