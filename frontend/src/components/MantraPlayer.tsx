import React, { useEffect, useRef, useState } from 'react';
import { Square, Volume2 } from 'lucide-react';

interface Props {
  title?: string;
  mantra: string;
  devanagari: string;
  phonetic: string;
  meaning?: string;
}

export const MantraPlayer: React.FC<Props> = ({
  title,
  mantra,
  devanagari,
  phonetic,
  meaning,
}) => {
  const [speaking, setSpeaking] = useState(false);
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [audioNote, setAudioNote] = useState('');
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const timerRef = useRef<number | null>(null);

  const supported = typeof window !== 'undefined' && 'speechSynthesis' in window;

  useEffect(() => {
    if (!supported) return;

    const loadVoices = () => {
      const list = window.speechSynthesis.getVoices();
      if (list.length > 0) {
        setVoices(list);
      }
    };

    loadVoices();
    window.speechSynthesis.addEventListener('voiceschanged', loadVoices);

    return () => {
      window.speechSynthesis.removeEventListener('voiceschanged', loadVoices);
      if (timerRef.current) window.clearTimeout(timerRef.current);
      window.speechSynthesis.cancel();
    };
  }, [supported]);

  const stopSpeech = () => {
    if (timerRef.current) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    if (supported) {
      window.speechSynthesis.cancel();
    }
    utteranceRef.current = null;
    setSpeaking(false);
  };

  const handleToggleSpeak = () => {
    if (!supported) {
      setAudioNote('Speech synthesis is not supported in this browser.');
      return;
    }
    setAudioNote('');

    if (speaking) {
      stopSpeech();
      return;
    }

    // Cancel any stuck/previous speech, then speak after a short tick (fixes Chrome cancel+speak bug)
    window.speechSynthesis.cancel();
    window.speechSynthesis.resume();

    timerRef.current = window.setTimeout(() => {
      const availableVoices = voices.length > 0 ? voices : window.speechSynthesis.getVoices();
      const localHindi = availableVoices.find(
        (v) => v.localService && v.lang.toLowerCase().startsWith('hi')
      );
      const localIndianEn = availableVoices.find(
        (v) => v.localService && v.lang.toLowerCase() === 'en-in'
      );
      const anyLocalEn = availableVoices.find(
        (v) => v.localService && v.lang.toLowerCase().startsWith('en')
      );

      // Only use Devanagari when a local Hindi voice is actually available;
      // otherwise convert the phonetic guide into smooth, unbroken words for English TTS.
      const smoothPhonetic = phonetic
        .replace(/-/g, '')
        .replace(/\s*•\s*/g, ', ')
        .replace(/\bOhm\b/gi, 'Om');
      const textToSpeak = localHindi ? devanagari : smoothPhonetic;
      const utterance = new SpeechSynthesisUtterance(textToSpeak);

      if (localHindi) {
        utterance.voice = localHindi;
        utterance.lang = localHindi.lang;
      } else if (localIndianEn) {
        utterance.voice = localIndianEn;
        utterance.lang = localIndianEn.lang;
      } else if (anyLocalEn) {
        utterance.voice = anyLocalEn;
        utterance.lang = anyLocalEn.lang;
      }

      utterance.rate = 0.8;
      utterance.pitch = 0.95;
      utterance.volume = 1.0;

      utterance.onend = () => {
        utteranceRef.current = null;
        setSpeaking(false);
      };
      utterance.onerror = (e) => {
        utteranceRef.current = null;
        setSpeaking(false);
        if (e.error !== 'canceled' && e.error !== 'interrupted') {
          setAudioNote(`Browser voice unavailable (${e.error}). Check system audio/TTS voices.`);
        }
      };

      utteranceRef.current = utterance;
      setSpeaking(true);
      window.speechSynthesis.speak(utterance);
    }, 60);
  };

  return (
    <div className="bg-slate-950/80 border border-amber-500/25 rounded-xl p-3.5 space-y-2">
      <div className="flex items-start justify-between gap-3">
        <div>
          {title && (
            <div className="text-[11px] font-semibold uppercase tracking-wide text-amber-400 mb-0.5">
              {title}
            </div>
          )}
          <div className="text-sm font-semibold text-amber-200">{mantra}</div>
          <div className="text-base text-slate-100 mt-0.5 font-medium">{devanagari}</div>
        </div>

        {supported && (
          <button
            type="button"
            onClick={handleToggleSpeak}
            className={`shrink-0 px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer ${
              speaking
                ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40'
                : 'bg-amber-500/20 text-amber-300 border border-amber-500/40 hover:bg-amber-500/30'
            }`}
          >
            {speaking ? (
              <>
                <Square className="w-3.5 h-3.5 fill-current" /> Stop
              </>
            ) : (
              <>
                <Volume2 className="w-3.5 h-3.5" /> Listen
              </>
            )}
          </button>
        )}
      </div>

      <div className="text-xs text-indigo-300 bg-indigo-950/40 border border-indigo-500/20 rounded-lg px-2.5 py-1.5">
        <span className="text-slate-400 mr-1.5">How to pronounce:</span>
        <span className="font-mono">{phonetic}</span>
      </div>

      {audioNote && <p className="text-[11px] text-amber-400">{audioNote}</p>}
      {meaning && <p className="text-[11px] text-slate-400 leading-relaxed">{meaning}</p>}
    </div>
  );
};
