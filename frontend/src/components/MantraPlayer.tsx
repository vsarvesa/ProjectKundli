import React, { useEffect, useRef, useState } from 'react';
import { Music, Square, Volume2 } from 'lucide-react';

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
  const [ambientOn, setAmbientOn] = useState(true);
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [audioNote, setAudioNote] = useState('');
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const timerRef = useRef<number | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const masterGainRef = useRef<GainNode | null>(null);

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
      stopAmbientDrone();
    };
  }, [supported]);

  const startAmbientDrone = () => {
    if (!ambientOn || typeof window === 'undefined') return;
    try {
      const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      audioCtxRef.current = ctx;

      const master = ctx.createGain();
      master.gain.setValueAtTime(0.0001, ctx.currentTime);
      master.gain.exponentialRampToValueAtTime(0.055, ctx.currentTime + 0.8);

      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(420, ctx.currentTime);

      master.connect(filter);
      filter.connect(ctx.destination);
      masterGainRef.current = master;

      // Warm Om / Tanpura harmonic pad (136.1 Hz Sa + 204.15 Hz Pa + 272.2 Hz upper Sa)
      const freqs = [136.1, 204.15, 272.2];
      freqs.forEach((f, i) => {
        const osc = ctx.createOscillator();
        const oscGain = ctx.createGain();
        osc.type = i === 0 ? 'sine' : 'triangle';
        osc.frequency.setValueAtTime(f, ctx.currentTime);
        oscGain.gain.setValueAtTime(i === 0 ? 0.65 : 0.22, ctx.currentTime);
        osc.connect(oscGain);
        oscGain.connect(master);
        osc.start();
      });
    } catch {
      // Ignore Web Audio errors if blocked
    }
  };

  const stopAmbientDrone = () => {
    const ctx = audioCtxRef.current;
    const master = masterGainRef.current;
    if (ctx && master) {
      try {
        master.gain.setValueAtTime(Math.max(master.gain.value, 0.001), ctx.currentTime);
        master.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.35);
        window.setTimeout(() => {
          ctx.close().catch(() => {});
        }, 400);
      } catch {
        ctx.close().catch(() => {});
      }
    }
    audioCtxRef.current = null;
    masterGainRef.current = null;
  };

  const stopSpeech = () => {
    if (timerRef.current) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    if (supported) {
      window.speechSynthesis.cancel();
    }
    stopAmbientDrone();
    utteranceRef.current = null;
    setSpeaking(false);
  };

  const pickBestVoice = (available: SpeechSynthesisVoice[]) => {
    const isNatural = (v: SpeechSynthesisVoice) =>
      /natural|neural|google|swara|madhur|neerja|prabhat/i.test(v.name);

    // 1. Prefer Natural/Neural Hindi voices (best for authentic Sanskrit/Devanagari)
    const naturalHindi = available.find(
      (v) => isNatural(v) && v.lang.toLowerCase().startsWith('hi')
    );
    if (naturalHindi) return { voice: naturalHindi, useDevanagari: true };

    // 2. Prefer Natural/Neural Indian English voices
    const naturalIndianEn = available.find(
      (v) => isNatural(v) && v.lang.toLowerCase() === 'en-in'
    );
    if (naturalIndianEn) return { voice: naturalIndianEn, useDevanagari: false };

    // 3. Any Natural/Neural English voice
    const naturalEn = available.find(
      (v) => isNatural(v) && v.lang.toLowerCase().startsWith('en')
    );
    if (naturalEn) return { voice: naturalEn, useDevanagari: false };

    // 4. Local Hindi or Indian English fallback
    const localHindi = available.find((v) => v.lang.toLowerCase().startsWith('hi'));
    if (localHindi) return { voice: localHindi, useDevanagari: true };

    const localIndianEn = available.find((v) => v.lang.toLowerCase() === 'en-in');
    if (localIndianEn) return { voice: localIndianEn, useDevanagari: false };

    const anyEn = available.find((v) => v.lang.toLowerCase().startsWith('en'));
    return { voice: anyEn || available[0] || null, useDevanagari: false };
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

    window.speechSynthesis.cancel();
    window.speechSynthesis.resume();
    startAmbientDrone();

    timerRef.current = window.setTimeout(() => {
      const availableVoices = voices.length > 0 ? voices : window.speechSynthesis.getVoices();
      const { voice, useDevanagari } = pickBestVoice(availableVoices);

      // Flowing natural phrase (avoiding robotic comma-breaks between every word)
      const smoothPhrase = mantra.replace(/,/g, ' —');
      const textToSpeak = useDevanagari ? devanagari : smoothPhrase;
      const utterance = new SpeechSynthesisUtterance(textToSpeak);

      if (voice) {
        utterance.voice = voice;
        utterance.lang = voice.lang;
      }

      utterance.rate = 0.88;
      utterance.pitch = 1.0;
      utterance.volume = 1.0;

      utterance.onend = () => {
        utteranceRef.current = null;
        stopAmbientDrone();
        setSpeaking(false);
      };
      utterance.onerror = (e) => {
        utteranceRef.current = null;
        stopAmbientDrone();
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
    <div className="border-l-2 border-amber-500/60 pl-4 py-1 space-y-2">
      <div className="flex items-start justify-between gap-3">
        <div>
          {title && (
            <div className="text-xs font-semibold uppercase tracking-wide text-amber-400 mb-0.5">
              {title}
            </div>
          )}
          <div className="text-base font-semibold text-amber-200">{mantra}</div>
          <div className="text-lg text-slate-100 mt-0.5 font-medium">{devanagari}</div>
        </div>

        {supported && (
          <div className="flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={() => setAmbientOn((v) => !v)}
              title={ambientOn ? 'Ambient Om drone: On' : 'Ambient Om drone: Off'}
              className={`px-2.5 py-2 rounded-lg text-xs font-medium flex items-center gap-1 transition cursor-pointer border ${
                ambientOn
                  ? 'bg-indigo-500/20 text-indigo-300 border-indigo-500/35'
                  : 'bg-slate-900/60 text-slate-500 border-slate-800'
              }`}
            >
              <Music className="w-3.5 h-3.5" />
            </button>
            <button
              type="button"
              onClick={handleToggleSpeak}
              className={`px-3.5 py-2 rounded-lg text-sm font-semibold flex items-center gap-1.5 transition cursor-pointer ${
                speaking
                  ? 'bg-rose-500/20 text-rose-300 border border-rose-500/40'
                  : 'bg-amber-500/20 text-amber-300 border border-amber-500/40 hover:bg-amber-500/30'
              }`}
            >
              {speaking ? (
                <>
                  <Square className="w-4 h-4 fill-current" /> Stop
                </>
              ) : (
                <>
                  <Volume2 className="w-4 h-4" /> Listen
                </>
              )}
            </button>
          </div>
        )}
      </div>

      <div className="text-sm text-indigo-300">
        <span className="text-slate-400 mr-1.5">How to pronounce:</span>
        <span className="font-mono">{phonetic}</span>
      </div>

      {audioNote && <p className="text-xs text-amber-400">{audioNote}</p>}
      {meaning && <p className="text-sm text-slate-400 leading-relaxed">{meaning}</p>}
    </div>
  );
};
