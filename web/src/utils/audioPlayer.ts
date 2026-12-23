// Pre-generated Microsoft Neural TTS (en-US-AriaNeural, rate="-8%", 24kHz Mono AAC .m4a)
// Browser SpeechSynthesis fallback is intentionally NOT used.

let currentAudio: HTMLAudioElement | null = null;

export function playAudioFile(relativePath: string): void {
  if (typeof window === 'undefined' || !relativePath) return;
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
  }
  const audio = new Audio(relativePath);
  currentAudio = audio;
  audio.play().catch(() => {
    // Ignore autoplay-policy errors if triggered without gesture
  });
}

export function playWordAudio(audioFile?: string): void {
  if (!audioFile) return;
  playAudioFile(`./audio/voice/${audioFile}`);
}

export function playSentenceAudio(audioFile?: string): void {
  if (!audioFile) return;
  playAudioFile(`./audio/sentences/${audioFile}`);
}

export function playPromptAudio(key: 'correct' | 'try_again' | 'next_card' | 'exam_start' | 'exam_complete'): void {
  playAudioFile(`./audio/prompts/${key}.m4a`);
}
