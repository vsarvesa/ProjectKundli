import React, { useEffect, useState } from 'react';
import {
  Activity,
  AlertTriangle,
  Briefcase,
  CheckCircle2,
  Coins,
  Gem,
  Heart,
  HeartHandshake,
  History,
  MapPin,
  Search,
  Sparkles,
  Trash2,
  User,
} from 'lucide-react';
import { createProfile, deleteMatch, listMatches, matchKundliRequest, searchCities } from '../api';
import type { BirthPayload } from '../api';
import type { CitySuggestion, MatchHistoryItem, MatchResult, PartnerRemedy, Profile } from '../types';
import { MantraPlayer } from './MantraPlayer';

interface Props {
  profiles: Profile[];
  plainEnglish?: boolean;
  onProfileCreated?: (profile: Profile) => void;
}

interface PartnerDraft {
  mode: 'new' | 'saved';
  savedId: string;
  name: string;
  dob: string;
  tob: string;
  pob: string;
  latitude: number;
  longitude: number;
  timezone: string;
}

const DEFAULT_BOY: PartnerDraft = {
  mode: 'new',
  savedId: '',
  name: '',
  dob: '1995-05-15',
  tob: '08:30',
  pob: 'Delhi, India',
  latitude: 28.6139,
  longitude: 77.209,
  timezone: 'Asia/Kolkata',
};

const DEFAULT_GIRL: PartnerDraft = {
  mode: 'new',
  savedId: '',
  name: '',
  dob: '1997-11-20',
  tob: '14:15',
  pob: 'Mumbai, India',
  latitude: 19.076,
  longitude: 72.8777,
  timezone: 'Asia/Kolkata',
};

export const MatchmakingView: React.FC<Props> = ({ profiles, plainEnglish = false, onProfileCreated }) => {
  const [boy, setBoy] = useState<PartnerDraft>(DEFAULT_BOY);
  const [girl, setGirl] = useState<PartnerDraft>(DEFAULT_GIRL);
  const [saveNewProfiles, setSaveNewProfiles] = useState(false);
  const [result, setResult] = useState<MatchResult | null>(null);
  const [history, setHistory] = useState<MatchHistoryItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    listMatches()
      .then(setHistory)
      .catch(() => {});
  }, []);

  const buildPartnerInput = async (
    draft: PartnerDraft,
    gender: 'male' | 'female',
    label: string
  ): Promise<{ id?: number; birth?: BirthPayload }> => {
    if (draft.mode === 'saved') {
      if (!draft.savedId) {
        throw new Error(`Please select a saved profile for ${label}.`);
      }
      return { id: Number(draft.savedId) };
    }
    if (!draft.name.trim()) {
      throw new Error(`Please enter ${label}'s name.`);
    }
    if (!draft.pob.trim()) {
      throw new Error(`Please enter ${label}'s place of birth.`);
    }
    const birth: BirthPayload = {
      name: draft.name.trim(),
      gender,
      dob: draft.dob,
      tob: draft.tob,
      pob: draft.pob.trim(),
      latitude: draft.latitude,
      longitude: draft.longitude,
      timezone: draft.timezone || undefined,
    };
    if (saveNewProfiles) {
      const created = await createProfile(birth);
      onProfileCreated?.(created);
      return { id: created.id };
    }
    return { birth };
  };

  const handleMatch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const p1 = await buildPartnerInput(boy, 'male', 'Boy (Groom)');
      const p2 = await buildPartnerInput(girl, 'female', 'Girl (Bride)');
      const res = await matchKundliRequest({
        person1_id: p1.id,
        person1: p1.birth,
        person2_id: p2.id,
        person2: p2.birth,
      });
      setResult(res);
      listMatches().then(setHistory).catch(() => {});
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to calculate match');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8">
      <form onSubmit={handleMatch} className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-amber-400 flex items-center gap-2">
              <HeartHandshake className="w-5 h-5" /> Kundli Match Pairing
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Enter Boy & Girl birth details directly or pick from saved profiles
            </p>
          </div>

          <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer select-none bg-slate-900 border border-slate-800 px-3 py-2 rounded-xl">
            <input
              type="checkbox"
              checked={saveNewProfiles}
              onChange={(e) => setSaveNewProfiles(e.target.checked)}
              className="accent-amber-500 rounded"
            />
            Save new details to Profiles
          </label>
        </div>

        {error && (
          <div className="bg-red-950/60 border border-red-700/60 text-red-200 text-sm px-4 py-2.5 rounded-xl">
            {error}
          </div>
        )}

        {/* Side-by-side Boy & Girl Input Cards */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <PartnerInputCard
            title="Boy's Details (Groom)"
            accent="indigo"
            draft={boy}
            onChange={setBoy}
            profiles={profiles}
            placeholderName="e.g., Aarav Sharma"
          />
          <PartnerInputCard
            title="Girl's Details (Bride)"
            accent="rose"
            draft={girl}
            onChange={setGirl}
            profiles={profiles}
            placeholderName="e.g., Meera Verma"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-amber-500 via-orange-500 to-rose-500 hover:from-amber-400 hover:to-rose-400 disabled:opacity-50 text-slate-950 font-bold py-3 px-6 rounded-xl flex items-center justify-center gap-2 transition cursor-pointer shadow-lg"
        >
          <HeartHandshake className="w-5 h-5" />
          {loading ? 'Calculating 36-Point Match...' : 'Match Kundlis & Generate Full Report'}
        </button>
      </form>

      {history.length > 0 && (
        <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <History className="w-3.5 h-3.5 text-amber-400" /> Saved Match History ({history.length})
            </h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            {history.map((item) => (
              <div
                key={item.id}
                onClick={() => setResult(item.result)}
                className="group bg-slate-950/70 hover:bg-slate-800/60 border border-slate-800 hover:border-amber-500/40 rounded-xl p-3 cursor-pointer transition flex items-center justify-between gap-2"
              >
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-slate-100 truncate">
                    {item.person1_name} &amp; {item.person2_name}
                  </div>
                  <div className="text-[11px] text-amber-300 mt-0.5">
                    {item.total_points}/36 • {item.rating}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={async (e) => {
                    e.stopPropagation();
                    await deleteMatch(item.id);
                    setHistory((prev) => prev.filter((m) => m.id !== item.id));
                  }}
                  title="Delete match history"
                  className="text-slate-500 hover:text-rose-400 p-1 opacity-70 group-hover:opacity-100 cursor-pointer"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {result && (
        <div className="space-y-6 pt-2">
          {/* Score Summary & Quality Indicator */}
          <div className="bg-gradient-to-br from-rose-950/35 via-slate-900/75 to-slate-900/70 backdrop-blur-md border border-amber-500/30 rounded-3xl p-7 sm:p-8 space-y-6 shadow-2xl shadow-black/30">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
              <div className="text-center md:border-r border-slate-800 pr-4 space-y-2">
                {result.indicator && (
                  <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full text-xs font-bold uppercase tracking-wider border bg-slate-950/80 border-amber-500/40 text-amber-300">
                    <span
                      className={`w-2.5 h-2.5 rounded-full ${
                        result.indicator.rating === 'Excellent'
                          ? 'bg-emerald-400'
                          : result.indicator.rating === 'Good'
                          ? 'bg-sky-400'
                          : result.indicator.rating === 'OK'
                          ? 'bg-amber-400'
                          : 'bg-rose-400'
                      }`}
                    />
                    Match: {result.indicator.rating}
                  </div>
                )}
                <div className="text-4xl font-extrabold text-amber-400">
                  {result.total_points} <span className="text-xl text-slate-400">/ {result.max_points}</span>
                </div>
                <div className="text-sm font-semibold text-emerald-400">
                  {result.verdict} ({result.percentage}%)
                </div>

                {/* 3-Step Visual Indicator (OK • Good • Excellent) */}
                {result.indicator && (
                  <div className="grid grid-cols-3 gap-1 pt-1 max-w-[210px] mx-auto text-[10px] font-semibold">
                    {(['OK', 'Good', 'Excellent'] as const).map((step) => {
                      const active = result.indicator?.rating === step;
                      return (
                        <div
                          key={step}
                          className={`py-1 rounded-md border ${
                            active
                              ? step === 'Excellent'
                                ? 'bg-emerald-500/25 border-emerald-400 text-emerald-200'
                                : step === 'Good'
                                ? 'bg-sky-500/25 border-sky-400 text-sky-200'
                                : 'bg-amber-500/25 border-amber-400 text-amber-200'
                              : 'bg-slate-950/60 border-slate-800 text-slate-500'
                          }`}
                        >
                          {step}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              <div className="md:col-span-2 space-y-3">
                <p className="text-sm text-slate-200">{result.summary}</p>
                <div
                  className={`flex items-center gap-2 text-xs px-3 py-2 rounded-xl border ${
                    result.manglik_compatibility.compatible
                      ? 'bg-emerald-950/40 border-emerald-500/40 text-emerald-200'
                      : 'bg-amber-950/40 border-amber-500/40 text-amber-200'
                  }`}
                >
                  {result.manglik_compatibility.compatible ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                  ) : (
                    <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />
                  )}
                  <span>{result.manglik_compatibility.summary}</span>
                </div>

                {result.indicator && (
                  <>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
                      <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-3 text-xs space-y-1">
                        <div className="font-semibold text-amber-300">
                          {plainEnglish ? 'Emotional & Mental Bond' : 'Graha Maitri Reasoning'}
                        </div>
                        <p className="text-slate-300 leading-relaxed">
                          {plainEnglish
                            ? result.indicator.plain_graha_maitri_reasoning || result.indicator.graha_maitri_reasoning
                            : result.indicator.graha_maitri_reasoning}
                        </p>
                      </div>
                      <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-3 text-xs space-y-1">
                        <div className="font-semibold text-indigo-300">
                          {plainEnglish ? 'Overall Compatibility' : 'Chart & Lagna Reasoning'}
                        </div>
                        <p className="text-slate-300 leading-relaxed">
                          {plainEnglish
                            ? result.indicator.plain_chart_reasoning || result.indicator.chart_reasoning
                            : result.indicator.chart_reasoning}
                        </p>
                      </div>
                    </div>
                    {result.indicator.basis && (
                      <div className="text-[11px] text-slate-400 bg-slate-950/50 border border-slate-800/80 rounded-lg px-3 py-1.5">
                        <span className="font-semibold text-slate-300">Basis: </span>
                        {result.indicator.basis}
                      </div>
                    )}
                  </>
                )}
              </div>
            </div>
          </div>

          {/* Partner Comparison */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              { label: 'Groom (Boy)', data: result.person1 },
              { label: 'Bride (Girl)', data: result.person2 },
            ].map(({ label, data: person }, i) => (
              <div key={i} className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-amber-300 text-base">{person.name}</span>
                  <span className="text-[11px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-300">{label}</span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-xs text-slate-300">
                  <div>Ascendant: <span className="text-slate-100 font-medium">{person.ascendant}</span></div>
                  <div>Moon Sign: <span className="text-slate-100 font-medium">{person.moon_sign}</span></div>
                  <div>Nakshatra: <span className="text-slate-100 font-medium">{person.nakshatra}</span></div>
                  <div>Manglik: <span className="text-slate-100 font-medium">{person.manglik}</span></div>
                  <div className="col-span-2">
                    Active Dasha: <span className="text-amber-300 font-medium">{person.current_dasha}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* 8 Koota Table */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-950 text-slate-400 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3">Koota</th>
                  <th className="px-4 py-3">Life Area</th>
                  <th className="px-4 py-3">Score</th>
                  <th className="px-4 py-3">Analysis</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {result.kootas.map((k) => (
                  <tr key={k.name} className="hover:bg-slate-800/40">
                    <td className="px-4 py-3 font-semibold text-amber-300">{k.name}</td>
                    <td className="px-4 py-3 text-slate-300">{k.area}</td>
                    <td className="px-4 py-3 font-mono font-semibold text-slate-100">
                      {k.obtained} / {k.max}
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-400">{k.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Match Predictions: Personality, Career, Marriage, Health, Finance, Dasha */}
          <div className="space-y-3">
            <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
              <Sparkles className="w-4 h-4" /> Match Predictions & Dasha Future Insights
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <MatchPredictionCard
                icon={<User className="w-4 h-4 text-amber-400" />}
                title="Personality Synergy"
                text={result.predictions.personality}
              />
              <MatchPredictionCard
                icon={<Briefcase className="w-4 h-4 text-indigo-400" />}
                title="Career & Ambition"
                text={result.predictions.career}
              />
              <MatchPredictionCard
                icon={<Heart className="w-4 h-4 text-rose-400" />}
                title="Marriage & Harmony"
                text={result.predictions.marriage}
              />
              <MatchPredictionCard
                icon={<Activity className="w-4 h-4 text-cyan-400" />}
                title="Health & Vitality"
                text={result.predictions.health}
              />
              <MatchPredictionCard
                icon={<Coins className="w-4 h-4 text-emerald-400" />}
                title="Finance & Prosperity"
                text={result.predictions.finance}
              />
              <MatchPredictionCard
                icon={<Sparkles className="w-4 h-4 text-amber-300" />}
                title="Dasha-Based Future Period Insights"
                text={result.predictions.dasha_insights}
              />
            </div>
          </div>

          {/* Remedies */}
          <div className="space-y-4">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
              <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                <Gem className="w-4 h-4" /> Compatibility Remedies
              </h3>
              <ul className="space-y-2">
                {result.remedies.couple_remedies.map((rem, idx) => (
                  <li
                    key={idx}
                    className="text-sm text-slate-300 bg-slate-950/60 border border-slate-800 rounded-xl px-4 py-2.5"
                  >
                    {rem}
                  </li>
                ))}
              </ul>
              <MantraPlayer
                title={result.remedies.couple_mantra.title}
                mantra={result.remedies.couple_mantra.mantra}
                devanagari={result.remedies.couple_mantra.mantra_devanagari}
                phonetic={result.remedies.couple_mantra.mantra_phonetic}
                meaning={result.remedies.couple_mantra.mantra_meaning}
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <PartnerRemedyCard remedy={result.remedies.person1_remedy} />
              <PartnerRemedyCard remedy={result.remedies.person2_remedy} />
            </div>
          </div>

          {/* Married Path Observations */}
          {result.married_path_observations && result.married_path_observations.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                <Heart className="w-4 h-4" /> Married Path Observations (Deep Vivaha Analysis)
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {result.married_path_observations.map((obs, idx) => (
                  <div
                    key={idx}
                    className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-2.5"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <h4 className="text-sm font-semibold text-amber-300">
                        {plainEnglish ? obs.plain_area || obs.area : obs.area}
                      </h4>
                      <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                        {obs.status}
                      </span>
                    </div>
                    <p className="text-sm text-slate-200 leading-relaxed">
                      {plainEnglish ? obs.plain_observation || obs.observation : obs.observation}
                    </p>
                    <div className="text-xs text-emerald-300/90 bg-emerald-950/25 border border-emerald-500/20 rounded-xl px-3 py-2">
                      <span className="font-semibold">Married Path Guidance: </span>
                      {obs.guidance}
                    </div>
                    {obs.basis && (
                      <div className="text-[11px] text-slate-400">
                        <span className="font-semibold text-slate-300">Basis: </span>
                        {obs.basis}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

interface PartnerInputCardProps {
  title: string;
  accent: 'indigo' | 'rose';
  draft: PartnerDraft;
  onChange: React.Dispatch<React.SetStateAction<PartnerDraft>>;
  profiles: Profile[];
  placeholderName: string;
}

const PartnerInputCard: React.FC<PartnerInputCardProps> = ({
  title,
  accent,
  draft,
  onChange,
  profiles,
  placeholderName,
}) => {
  const [suggestions, setSuggestions] = useState<CitySuggestion[]>([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [cityError, setCityError] = useState('');

  useEffect(() => {
    if (draft.mode !== 'new' || draft.pob.trim().length < 2) {
      setSuggestions([]);
      setCityError('');
      return;
    }
    const timer = setTimeout(async () => {
      try {
        setCityError('');
        const res = await searchCities(draft.pob.trim());
        setSuggestions(res);
        if (res.length === 0) {
          setCityError('No matching city found.');
        }
      } catch {
        setSuggestions([]);
        setCityError('Cannot reach backend city lookup (port 8000).');
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [draft.pob, draft.mode]);

  const borderClass = accent === 'indigo' ? 'border-indigo-500/30' : 'border-rose-500/30';
  const titleClass = accent === 'indigo' ? 'text-indigo-300' : 'text-rose-300';

  return (
    <div className={`bg-slate-900/80 border ${borderClass} rounded-2xl p-5 space-y-4`}>
      <div className="flex items-center justify-between gap-2">
        <h3 className={`text-sm font-semibold ${titleClass}`}>{title}</h3>

        {profiles.length > 0 && (
          <div className="flex gap-1 bg-slate-950 p-1 rounded-lg border border-slate-800 text-[11px]">
            <button
              type="button"
              onClick={() => onChange((prev) => ({ ...prev, mode: 'new' }))}
              className={`px-2.5 py-1 rounded-md cursor-pointer ${
                draft.mode === 'new' ? 'bg-amber-500 text-slate-950 font-semibold' : 'text-slate-400'
              }`}
            >
              Enter Details
            </button>
            <button
              type="button"
              onClick={() =>
                onChange((prev) => ({
                  ...prev,
                  mode: 'saved',
                  savedId: prev.savedId || String(profiles[0].id),
                }))
              }
              className={`px-2.5 py-1 rounded-md cursor-pointer ${
                draft.mode === 'saved' ? 'bg-amber-500 text-slate-950 font-semibold' : 'text-slate-400'
              }`}
            >
              Saved Profile
            </button>
          </div>
        )}
      </div>

      {draft.mode === 'saved' ? (
        <div>
          <label className="block text-xs text-slate-400 mb-1.5">Select Saved Profile</label>
          <select
            value={draft.savedId}
            onChange={(e) => onChange((prev) => ({ ...prev, savedId: e.target.value }))}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100"
          >
            <option value="">Choose a profile...</option>
            {profiles.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} — {p.dob} {p.tob} ({p.pob})
              </option>
            ))}
          </select>
        </div>
      ) : (
        <div className="space-y-3">
          <div>
            <label className="block text-xs text-slate-400 mb-1">Full Name</label>
            <input
              type="text"
              value={draft.name}
              onChange={(e) => onChange((prev) => ({ ...prev, name: e.target.value }))}
              placeholder={placeholderName}
              className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Date of Birth</label>
              <input
                type="date"
                value={draft.dob}
                onChange={(e) => onChange((prev) => ({ ...prev, dob: e.target.value }))}
                className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Time of Birth</label>
              <input
                type="time"
                value={draft.tob}
                onChange={(e) => onChange((prev) => ({ ...prev, tob: e.target.value }))}
                className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
              />
            </div>
          </div>

          <div className="relative">
            <label className="block text-xs text-slate-400 mb-1">Place of Birth</label>
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-3" />
              <input
                type="text"
                value={draft.pob}
                onChange={(e) => {
                  setShowDropdown(true);
                  onChange((prev) => ({ ...prev, pob: e.target.value }));
                }}
                onFocus={() => suggestions.length > 0 && setShowDropdown(true)}
                placeholder="Type city name..."
                className="w-full bg-slate-950 border border-slate-700 rounded-xl pl-9 pr-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
              />
            </div>
            <div className="text-[11px] text-slate-500 mt-1">
              {draft.latitude.toFixed(2)}°, {draft.longitude.toFixed(2)}° ({draft.timezone})
            </div>
            {cityError && (
              <div className="text-[11px] text-amber-400 mt-1">{cityError}</div>
            )}

            {showDropdown && suggestions.length > 0 && (
              <div className="absolute z-20 w-full mt-1 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl max-h-48 overflow-y-auto">
                {suggestions.map((c, idx) => (
                  <button
                    key={`${c.display_name}-${idx}`}
                    type="button"
                    onClick={() => {
                      setShowDropdown(false);
                      onChange((prev) => ({
                        ...prev,
                        pob: c.display_name,
                        latitude: c.latitude,
                        longitude: c.longitude,
                        timezone: c.timezone,
                      }));
                    }}
                    className="w-full text-left px-3 py-2 hover:bg-slate-800 flex items-center justify-between text-xs border-b border-slate-800/60 last:border-b-0"
                  >
                    <span className="text-slate-100 flex items-center gap-1.5">
                      <MapPin className="w-3 h-3 text-amber-400 shrink-0" />
                      {c.display_name}
                    </span>
                    <span className="text-slate-400">{c.timezone}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

const MatchPredictionCard: React.FC<{ icon: React.ReactNode; title: string; text: string }> = ({
  icon,
  title,
  text,
}) => (
  <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-2.5">
    <h4 className="text-base font-semibold text-amber-300 flex items-center gap-2">
      {icon} {title}
    </h4>
    <p className="text-base text-slate-200 leading-relaxed">{text}</p>
  </div>
);

const PartnerRemedyCard: React.FC<{ remedy: PartnerRemedy }> = ({ remedy }) => (
  <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-4">
    <h4 className="text-base font-semibold text-amber-300">{remedy.name} — Personal Remedies</h4>
    <div className="space-y-2 text-sm">
      <div className="flex justify-between py-1.5 border-b border-slate-800/60">
        <span className="text-slate-400">Primary Gemstone</span>
        <span className="text-slate-100 font-medium">{remedy.primary_gemstone}</span>
      </div>
      <div className="flex justify-between py-1.5 border-b border-slate-800/60">
        <span className="text-slate-400">Favorable Day</span>
        <span className="text-slate-100 font-medium">{remedy.favorable_day}</span>
      </div>
      <div className="flex justify-between py-1.5 border-b border-slate-800/60">
        <span className="text-slate-400">Lucky Color</span>
        <span className="text-slate-100 font-medium">{remedy.lucky_color}</span>
      </div>
    </div>
    <MantraPlayer
      title="Personal Beej Mantra"
      mantra={remedy.mantra}
      devanagari={remedy.mantra_devanagari}
      phonetic={remedy.mantra_phonetic}
      meaning={remedy.mantra_meaning}
    />
    <p className="text-sm text-slate-300 border-l-2 border-slate-600 pl-3.5 py-0.5">
      {remedy.guidance}
    </p>
  </div>
);
