import React, { useState } from 'react';
import {
  Activity,
  Briefcase,
  CalendarDays,
  Clock,
  Coins,
  Gem,
  Hash,
  Heart,
  Layers,
  Printer,
  ShieldAlert,
  Sparkles,
  Sun,
  User,
} from 'lucide-react';
import type { KundliData, PredictionSection } from '../types';
import { KundliChartSVG } from './KundliChartSVG';
import { MantraPlayer } from './MantraPlayer';

interface Props {
  data: KundliData;
  plainEnglish?: boolean;
}

type TabKey =
  | 'overview'
  | 'planets'
  | 'dasha'
  | 'pratyantardasha'
  | 'dasha_predictions'
  | 'predictions'
  | 'transits'
  | 'numerology'
  | 'daily_routine';

export const KundliDashboard: React.FC<Props> = ({ data, plainEnglish = false }) => {
  const [tab, setTab] = useState<TabKey>('overview');
  const [chartStyle, setChartStyle] = useState<'north' | 'south'>('north');
  const [selectedChart, setSelectedChart] = useState<'d1' | 'moon' | 'd9' | 'd10'>('d1');
  const [expandedMd, setExpandedMd] = useState<string | null>(data.dasha.current_mahadasha);
  const [pdMdLord, setPdMdLord] = useState<string>(data.dasha.current_mahadasha);
  const [pdAdLord, setPdAdLord] = useState<string>(data.dasha.current_antardasha);

  const tabs: { key: TabKey; label: string }[] = [
    { key: 'overview', label: 'Charts & Panchang' },
    { key: 'planets', label: 'Planetary Positions' },
    { key: 'dasha', label: 'Vimshottari Dasha' },
    { key: 'pratyantardasha', label: 'Pratyantardasha' },
    { key: 'dasha_predictions', label: 'Dasha Predictions' },
    { key: 'predictions', label: 'Predictions & Yogas' },
    { key: 'transits', label: 'Transits & Muhurat' },
    { key: 'numerology', label: 'Numerology' },
    { key: 'daily_routine', label: 'Daily Routine' },
  ];

  const selectedPdMd =
    data.dasha.mahadashas.find((m) => m.lord === pdMdLord) || data.dasha.mahadashas[0];
  const selectedPdAd =
    selectedPdMd.antardashas.find((a) => a.lord === pdAdLord) || selectedPdMd.antardashas[0];

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="bg-gradient-to-br from-indigo-950/60 via-slate-900/80 to-slate-900/70 backdrop-blur-md border border-indigo-500/25 rounded-3xl p-7 sm:p-8 flex flex-col md:flex-row md:items-center md:justify-between gap-6 shadow-2xl shadow-black/30">
        <div>
          <div className="flex items-center gap-3">
            <h2 className="text-2xl font-bold text-amber-400">{data.meta.name}</h2>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 capitalize">
              {data.meta.gender}
            </span>
          </div>
          <p className="text-sm text-slate-300 mt-1">
            {data.meta.dob} at {data.meta.tob} • {data.meta.pob}
          </p>
          <p className="text-xs text-slate-400 mt-0.5">
            {data.meta.latitude.toFixed(4)}°N, {data.meta.longitude.toFixed(4)}°E • {data.meta.timezone} • {data.meta.ayanamsa}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 no-print">
          <div className="bg-slate-950/70 border border-slate-800 rounded-xl px-3.5 py-2 text-right">
            <div className="text-[11px] text-slate-400">Active Dasha</div>
            <div className="text-sm font-semibold text-amber-300">
              {data.dasha.current_mahadasha} / {data.dasha.current_antardasha}
            </div>
          </div>
          <button
            onClick={() => window.print()}
            className="bg-slate-800 hover:bg-slate-700 text-slate-200 px-3.5 py-2.5 rounded-xl text-xs font-medium flex items-center gap-1.5 transition cursor-pointer"
          >
            <Printer className="w-4 h-4" /> Print / PDF
          </button>
        </div>
      </div>

      {/* Sub-navigation Tabs */}
      <div className="flex flex-wrap gap-2.5 border-b border-white/10 pb-4 no-print">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 cursor-pointer ${
              tab === t.key
                ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 font-semibold shadow-lg shadow-amber-500/20'
                : 'bg-slate-900/60 text-slate-300 border border-white/5 hover:bg-slate-800/80 hover:text-white'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* TAB 1: Charts & Panchang */}
      {tab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Left: Chart Viewer */}
          <div className="lg:col-span-6 bg-slate-900/60 backdrop-blur-md border border-white/8 rounded-3xl p-6 sm:p-7 space-y-5 shadow-xl shadow-black/20">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex gap-1.5 bg-slate-950 p-1 rounded-xl border border-slate-800">
                {(['d1', 'moon', 'd9', 'd10'] as const).map((ck) => (
                  <button
                    key={ck}
                    onClick={() => setSelectedChart(ck)}
                    className={`px-2.5 py-1 rounded-lg text-xs font-medium transition cursor-pointer ${
                      selectedChart === ck ? 'bg-amber-500 text-slate-950' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {ck.toUpperCase()}
                  </button>
                ))}
              </div>

              <div className="flex gap-1.5 bg-slate-950 p-1 rounded-xl border border-slate-800">
                <button
                  onClick={() => setChartStyle('north')}
                  className={`px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer ${
                    chartStyle === 'north' ? 'bg-indigo-500 text-white' : 'text-slate-400'
                  }`}
                >
                  North
                </button>
                <button
                  onClick={() => setChartStyle('south')}
                  className={`px-2.5 py-1 rounded-lg text-xs font-medium cursor-pointer ${
                    chartStyle === 'south' ? 'bg-indigo-500 text-white' : 'text-slate-400'
                  }`}
                >
                  South
                </button>
              </div>
            </div>

            <div className="text-center text-sm font-medium text-amber-300">
              {data.charts[selectedChart].name}
            </div>
            <KundliChartSVG chart={data.charts[selectedChart]} styleType={chartStyle} />
          </div>

          {/* Right: Basic Details, Panchang & Avakahada */}
          <div className="lg:col-span-6 space-y-5">
            <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6">
              <h3 className="text-base font-semibold text-amber-400 mb-4 flex items-center gap-2">
                <Sun className="w-5 h-5" /> Core Horoscope Details
              </h3>
              <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-base">
                <InfoItem label="Ascendant (Lagna)" value={`${data.basic_details.ascendant} (${data.basic_details.ascendant_sanskrit})`} />
                <InfoItem label="Lagna Lord" value={data.basic_details.ascendant_lord} />
                <InfoItem label="Moon Sign (Rashi)" value={`${data.basic_details.moon_sign} (${data.basic_details.moon_sign_sanskrit})`} />
                <InfoItem label="Sun Sign (Sidereal)" value={data.basic_details.sun_sign} />
                <InfoItem label="Nakshatra & Pada" value={`${data.basic_details.nakshatra} (Pada ${data.basic_details.nakshatra_pada})`} />
                <InfoItem label="Nakshatra Lord" value={data.basic_details.nakshatra_lord} />
                <InfoItem label="Name Syllable" value={data.basic_details.name_syllable} />
                <InfoItem label="Lagna Degree" value={data.basic_details.ascendant_degree} />
              </div>
            </div>

            {data.character_profile && (
              <div className="bg-slate-900/70 border border-indigo-500/30 rounded-2xl p-6 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                    <User className="w-5 h-5" /> Character &amp; Nature
                  </h3>
                  <span className="text-xs px-3 py-1 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                    {data.character_profile.headline}
                  </span>
                </div>
                <p className="text-base text-slate-200 leading-relaxed">
                  {plainEnglish
                    ? data.character_profile.plain_description
                    : data.character_profile.astro_description}
                </p>
                <div className="flex flex-wrap gap-2">
                  {data.character_profile.traits.map((t, idx) => (
                    <span
                      key={idx}
                      className="text-xs px-3 py-1 rounded-full bg-slate-800 text-slate-200"
                    >
                      {t}
                    </span>
                  ))}
                </div>
                <div className="text-sm text-slate-400">
                  <span className="font-semibold text-slate-300">Basis: </span>
                  {data.character_profile.basis}
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6">
                <h3 className="text-base font-semibold text-amber-400 mb-3">Birth Panchang</h3>
                <div className="space-y-2 text-sm">
                  <Row label="Vara (Day)" value={data.panchang.vara} />
                  <Row label="Tithi" value={data.panchang.tithi} />
                  <Row label="Nakshatra" value={data.panchang.nakshatra} />
                  <Row label="Yoga" value={data.panchang.yoga} />
                  <Row label="Karana" value={data.panchang.karana} />
                </div>
              </div>

              <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6">
                <h3 className="text-base font-semibold text-amber-400 mb-3">Avakahada Chakra</h3>
                <div className="space-y-2 text-sm">
                  <Row label="Varna" value={data.avakahada.varna} />
                  <Row label="Vashya" value={data.avakahada.vashya} />
                  <Row label="Yoni" value={data.avakahada.yoni} />
                  <Row label="Gan" value={data.avakahada.gan} />
                  <Row label="Nadi" value={data.avakahada.nadi} />
                  <Row label="Tatva (Element)" value={data.avakahada.tatva} />
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: Planetary Positions */}
      {tab === 'planets' && (
        <div className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-950 text-slate-400 text-xs uppercase">
                <tr>
                  <th className="px-5 py-4">Planet</th>
                  <th className="px-5 py-4">Sign (Rashi)</th>
                  <th className="px-5 py-4">Degree</th>
                  <th className="px-5 py-4">Nakshatra (Pada)</th>
                  <th className="px-5 py-4">House</th>
                  <th className="px-5 py-4">Dignity</th>
                  <th className="px-5 py-4">Navamsa (D9)</th>
                  <th className="px-5 py-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {data.planets.map((p) => (
                  <tr key={p.name} className="hover:bg-slate-800/40">
                    <td className="px-5 py-4 font-semibold text-amber-300">
                      {p.name} <span className="text-xs text-slate-500">({p.abbr})</span>
                    </td>
                    <td className="px-5 py-4 text-slate-200">{p.sign_name}</td>
                    <td className="px-5 py-4 font-mono text-sm text-slate-300">{p.dms}</td>
                    <td className="px-5 py-4 text-slate-300">
                      {p.nakshatra} <span className="text-xs text-slate-500">(P{p.pada})</span>
                    </td>
                    <td className="px-5 py-4 text-slate-200">House {p.house}</td>
                    <td className="px-5 py-4">
                      <span
                        className={`text-xs px-2 py-0.5 rounded-full ${
                          p.dignity === 'Exalted' || p.dignity === 'Own Sign'
                            ? 'bg-emerald-500/20 text-emerald-300'
                            : p.dignity === 'Debilitated' || p.dignity === 'Enemy'
                            ? 'bg-rose-500/20 text-rose-300'
                            : 'bg-slate-800 text-slate-300'
                        }`}
                      >
                        {p.dignity}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-300">{p.navamsa_sign_name}</td>
                    <td className="px-4 py-3 text-xs space-x-1">
                      {p.retrograde && (
                        <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300">Retro</span>
                      )}
                      {p.combust && (
                        <span className="px-2 py-0.5 rounded bg-orange-500/20 text-orange-300">Combust</span>
                      )}
                      {!p.retrograde && !p.combust && <span className="text-slate-500">Direct</span>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 3: Vimshottari Dasha (Mahadasha & Antardasha only) */}
      {tab === 'dasha' && (
        <div className="space-y-5">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="text-xs text-slate-400">Balance of Dasha at Birth</div>
                <div className="text-base font-semibold text-amber-300">{data.dasha.balance_at_birth}</div>
              </div>
              <div>
                <div className="text-xs text-slate-400">Current Mahadasha → Antardasha</div>
                <div className="text-base font-semibold text-emerald-400">
                  {data.dasha.current_mahadasha} → {data.dasha.current_antardasha}
                </div>
              </div>
            </div>

            {/* Visual 120-Year Timeline Bar */}
            <div>
              <div className="text-[11px] text-slate-400 mb-1.5 flex justify-between">
                <span>120-Year Mahadasha Life Progression</span>
                <span>Click any segment to inspect</span>
              </div>
              <div className="flex w-full h-8 rounded-xl overflow-hidden border border-slate-800 bg-slate-950">
                {data.dasha.mahadashas.map((md) => {
                  const widthPct = (md.years / 120) * 100;
                  const isSelected = expandedMd === md.lord;
                  return (
                    <button
                      key={md.lord}
                      type="button"
                      onClick={() => setExpandedMd(md.lord)}
                      style={{ width: `${widthPct}%` }}
                      title={`${md.lord} (${md.years} yrs): ${md.start} to ${md.end}`}
                      className={`h-full text-[10px] font-semibold flex items-center justify-center border-r border-slate-900/80 last:border-r-0 transition cursor-pointer truncate px-1 ${
                        md.is_current
                          ? 'bg-emerald-500 text-slate-950'
                          : isSelected
                          ? 'bg-amber-500 text-slate-950'
                          : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
                      }`}
                    >
                      {md.lord.slice(0, 2)} {md.years}y
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="space-y-2.5">
            {data.dasha.mahadashas.map((md) => {
              const isOpen = expandedMd === md.lord;
              return (
                <div
                  key={md.lord}
                  className={`border rounded-2xl overflow-hidden ${
                    md.is_current ? 'border-amber-500/60 bg-amber-950/10' : 'border-slate-800 bg-slate-900/70'
                  }`}
                >
                  <button
                    onClick={() => setExpandedMd(isOpen ? null : md.lord)}
                    className="w-full px-5 py-3.5 flex items-center justify-between text-left hover:bg-slate-800/40 cursor-pointer"
                  >
                    <div className="flex items-center gap-3">
                      <Clock className="w-4 h-4 text-amber-400" />
                      <span className="font-semibold text-slate-100">{md.lord} Mahadasha</span>
                      <span className="text-xs text-slate-400">({md.years} yrs)</span>
                      {md.is_current && (
                        <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-500 text-slate-950 font-semibold">
                          Current
                        </span>
                      )}
                    </div>
                    <span className="text-xs font-mono text-slate-300">
                      {md.start} → {md.end}
                    </span>
                  </button>

                  {isOpen && (
                    <div className="px-5 pb-4 pt-3 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2 border-t border-slate-800/70">
                      {md.antardashas.map((ad) => (
                        <div
                          key={`${md.lord}-${ad.lord}`}
                          className={`px-3 py-2 rounded-xl text-xs border ${
                            ad.is_current
                              ? 'bg-emerald-950/50 border-emerald-500/50 text-emerald-200'
                              : 'bg-slate-950/60 border-slate-800 text-slate-300'
                          }`}
                        >
                          <div className="font-semibold flex items-center justify-between">
                            <span>{md.lord} - {ad.lord}</span>
                            {ad.is_current && <span className="text-[10px] text-emerald-400">ACTIVE</span>}
                          </div>
                          <div className="text-[11px] text-slate-400 mt-0.5 font-mono">
                            {ad.start} to {ad.end}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* TAB 4: Separate Pratyantardasha Page */}
      {tab === 'pratyantardasha' && (
        <div className="space-y-5">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                  <Layers className="w-4 h-4" /> Pratyantardasha (3rd-Level Sub-Periods)
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">
                  Select a Mahadasha and Antardasha to inspect fine-grained timing
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <div className="text-xs bg-emerald-950/50 border border-emerald-500/30 text-emerald-300 px-3 py-1.5 rounded-xl">
                  Active Now: {data.dasha.current_mahadasha} → {data.dasha.current_antardasha} → {data.dasha.current_pratyantardasha}
                </div>
                {(pdMdLord !== data.dasha.current_mahadasha || pdAdLord !== data.dasha.current_antardasha) && (
                  <button
                    type="button"
                    onClick={() => {
                      setPdMdLord(data.dasha.current_mahadasha);
                      setPdAdLord(data.dasha.current_antardasha);
                    }}
                    className="text-xs px-3 py-1.5 rounded-xl bg-amber-500/20 text-amber-300 border border-amber-500/40 hover:bg-amber-500/30 font-medium cursor-pointer"
                  >
                    Jump to Active
                  </button>
                )}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-slate-400 mb-1.5">Mahadasha</label>
                <select
                  value={selectedPdMd.lord}
                  onChange={(e) => {
                    const nextMd = data.dasha.mahadashas.find((m) => m.lord === e.target.value);
                    setPdMdLord(e.target.value);
                    if (nextMd && nextMd.antardashas.length > 0) {
                      setPdAdLord(nextMd.antardashas[0].lord);
                    }
                  }}
                  className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100"
                >
                  {data.dasha.mahadashas.map((m) => (
                    <option key={m.lord} value={m.lord}>
                      {m.lord} Mahadasha ({m.start} to {m.end}) {m.is_current ? '• Current' : ''}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs text-slate-400 mb-1.5">Antardasha</label>
                <select
                  value={selectedPdAd.lord}
                  onChange={(e) => setPdAdLord(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100"
                >
                  {selectedPdMd.antardashas.map((a) => (
                    <option key={a.lord} value={a.lord}>
                      {selectedPdMd.lord} - {a.lord} ({a.start} to {a.end}) {a.is_current ? '• Active' : ''}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            {[...selectedPdAd.pratyantardashas]
              .sort((a, b) => (a.is_current === b.is_current ? 0 : a.is_current ? -1 : 1))
              .map((pd) => (
              <div
                key={pd.lord}
                className={`rounded-2xl p-5 border space-y-3 ${
                  pd.is_current
                    ? 'bg-emerald-950/20 border-emerald-500/50'
                    : 'bg-slate-900/80 border-slate-800'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <span className="text-base font-bold text-amber-300">
                      {selectedPdMd.lord} → {selectedPdAd.lord} → {pd.lord}
                    </span>
                    {pd.is_current && (
                      <span className="text-[10px] px-2.5 py-0.5 rounded-full bg-emerald-500 text-slate-950 font-bold">
                        ACTIVE NOW
                      </span>
                    )}
                  </div>
                  <span className="text-xs font-mono text-slate-300">
                    {pd.start} → {pd.end}
                  </span>
                </div>

                {!plainEnglish && (
                  <div className="flex flex-wrap gap-1.5 text-[11px]">
                    {pd.house && (
                      <span className="px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                        House {pd.house}
                      </span>
                    )}
                    {pd.sign_name && (
                      <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-200">
                        {pd.sign_name}
                      </span>
                    )}
                    {pd.dignity && (
                      <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-200">
                        {pd.dignity}
                      </span>
                    )}
                    {pd.synergy && (
                      <span className="px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-300 border border-amber-500/30">
                        {pd.synergy}
                      </span>
                    )}
                  </div>
                )}

                {pd.prediction && (
                  <p className="text-base text-slate-200 leading-relaxed">
                    {plainEnglish ? pd.plain_prediction || pd.prediction : pd.prediction}
                  </p>
                )}

                {pd.what_to_do && (
                  <div className="text-sm text-emerald-200/95 border-l-2 border-emerald-500/60 pl-3.5 py-0.5 leading-relaxed">
                    <span className="font-semibold text-emerald-300">What You Should Do: </span>
                    {pd.what_to_do}
                  </div>
                )}

                {pd.mantra && pd.mantra_devanagari && pd.mantra_phonetic && (
                  <MantraPlayer
                    title={`Mantra to Chant (${pd.lord})`}
                    mantra={pd.mantra}
                    devanagari={pd.mantra_devanagari}
                    phonetic={pd.mantra_phonetic}
                    meaning={pd.mantra_meaning}
                  />
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 5: Dedicated Personalized Mahadasha Period Predictions Page */}
      {tab === 'dasha_predictions' && (
        <div className="space-y-4">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5">
            <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
              <Sparkles className="w-4 h-4" /> Personalized Mahadasha Period Predictions
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Each 9-planet Mahadasha period interpreted from that planet&apos;s exact House, Sign, and Dignity in your birth chart.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.dasha.mahadashas.map((md) => (
              <div
                key={md.lord}
                className={`rounded-2xl p-5 border space-y-3 ${
                  md.is_current
                    ? 'bg-emerald-950/20 border-emerald-500/50'
                    : 'bg-slate-900/80 border-slate-800'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <h4 className="text-base font-bold text-amber-300">{md.lord} Mahadasha</h4>
                      {md.is_current && (
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500 text-slate-950 font-bold">
                          ACTIVE NOW
                        </span>
                      )}
                    </div>
                    <div className="text-xs font-mono text-slate-400 mt-0.5">
                      {md.start} → {md.end} ({md.years} yrs)
                    </div>
                  </div>
                </div>

                {!plainEnglish && (md.house || md.sign_name || md.dignity) && (
                  <div className="flex flex-wrap gap-1.5 text-[11px]">
                    {md.house && (
                      <span className="px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                        House {md.house}
                      </span>
                    )}
                    {md.sign_name && (
                      <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-200">
                        {md.sign_name}
                      </span>
                    )}
                    {md.dignity && (
                      <span
                        className={`px-2.5 py-0.5 rounded-full ${
                          md.dignity === 'Exalted' || md.dignity === 'Own Sign'
                            ? 'bg-emerald-500/20 text-emerald-300'
                            : md.dignity === 'Debilitated' || md.dignity === 'Enemy'
                            ? 'bg-rose-500/20 text-rose-300'
                            : 'bg-slate-800 text-slate-300'
                        }`}
                      >
                        {md.dignity}
                      </span>
                    )}
                  </div>
                )}

                <p className="text-base text-slate-200 leading-relaxed">
                  {plainEnglish ? md.plain_prediction || md.prediction : md.prediction}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 4: Predictions, Yogas & Doshas */}
      {tab === 'predictions' && (
        <div className="space-y-6">
          {/* Life & Future Predictions */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <PredictionCard
              icon={<User className="w-4 h-4 text-amber-400" />}
              title="Personality & Temperament"
              text={data.predictions.personality}
              section={data.predictions.sections?.personality}
              plainEnglish={plainEnglish}
            />
            <PredictionCard
              icon={<Briefcase className="w-4 h-4 text-indigo-400" />}
              title="Career & Profession"
              text={data.predictions.career}
              section={data.predictions.sections?.career}
              plainEnglish={plainEnglish}
            />
            <PredictionCard
              icon={<Coins className="w-4 h-4 text-emerald-400" />}
              title="Finance & Wealth"
              text={data.predictions.wealth}
              section={data.predictions.sections?.wealth}
              plainEnglish={plainEnglish}
            />
            <PredictionCard
              icon={<Heart className="w-4 h-4 text-rose-400" />}
              title="Marriage & Relationships"
              text={data.predictions.relationships}
              section={data.predictions.sections?.relationships}
              plainEnglish={plainEnglish}
            />
            <PredictionCard
              icon={<Activity className="w-4 h-4 text-cyan-400" />}
              title="Health & Vitality"
              text={data.predictions.health}
              section={data.predictions.sections?.health}
              plainEnglish={plainEnglish}
            />
            <PredictionCard
              icon={<Sparkles className="w-4 h-4 text-amber-300" />}
              title="Dasha Future Insights"
              text={data.predictions.current_dasha_forecast}
              section={data.predictions.sections?.dasha}
              plainEnglish={plainEnglish}
            />
          </div>

          {/* Doshas */}
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-4">
            <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
              <ShieldAlert className="w-4 h-4" /> Dosha Analysis
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-semibold text-sm text-slate-200">Mangal Dosha</span>
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full ${
                      data.doshas.mangal_dosha.present
                        ? 'bg-amber-500/20 text-amber-300'
                        : 'bg-emerald-500/20 text-emerald-300'
                    }`}
                  >
                    {data.doshas.mangal_dosha.status}
                  </span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">{data.doshas.mangal_dosha.description}</p>
              </div>

              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-semibold text-sm text-slate-200">Kaal Sarp Dosha</span>
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full ${
                      data.doshas.kaal_sarp_dosha.present
                        ? 'bg-amber-500/20 text-amber-300'
                        : 'bg-emerald-500/20 text-emerald-300'
                    }`}
                  >
                    {data.doshas.kaal_sarp_dosha.present ? 'Present' : 'Absent'}
                  </span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">{data.doshas.kaal_sarp_dosha.description}</p>
              </div>

              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4">
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-semibold text-sm text-slate-200">Shani Sade Sati</span>
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full ${
                      data.doshas.sade_sati.active
                        ? 'bg-amber-500/20 text-amber-300'
                        : 'bg-emerald-500/20 text-emerald-300'
                    }`}
                  >
                    {data.doshas.sade_sati.active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                <p className="text-xs text-slate-300 font-medium mb-1">{data.doshas.sade_sati.phase}</p>
                <p className="text-xs text-slate-400 leading-relaxed">{data.doshas.sade_sati.advice}</p>
              </div>
            </div>
          </div>

          {/* Yogas & Remedies */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5">
              <h3 className="text-base font-semibold text-amber-400 mb-3">Planetary Yogas</h3>
              <div className="space-y-3">
                {data.yogas.map((y, idx) => (
                  <div key={idx} className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-sm text-slate-100">{y.name}</span>
                      <span className="text-[11px] text-indigo-300 bg-indigo-500/15 px-2 py-0.5 rounded-full">
                        {y.category}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1 leading-relaxed">{y.description}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3">
              <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                <Gem className="w-4 h-4" /> Personalized Remedies
              </h3>
              <div className="space-y-2 text-sm">
                <Row label="Primary Gemstone" value={data.predictions.remedies.primary_gemstone} />
                <Row label="Favorable Day" value={data.predictions.remedies.favorable_day} />
                <Row label="Lucky Color" value={data.predictions.remedies.lucky_color} />
              </div>
              <MantraPlayer
                title="Recommended Beej Mantra"
                mantra={data.predictions.remedies.mantra}
                devanagari={data.predictions.remedies.mantra_devanagari}
                phonetic={data.predictions.remedies.mantra_phonetic}
                meaning={data.predictions.remedies.mantra_meaning}
              />
              <p className="text-xs text-slate-400 leading-relaxed bg-slate-950/60 p-3 rounded-xl border border-slate-800">
                {data.predictions.remedies.guidance}
              </p>
            </div>
          </div>

          {/* Targeted Remedies: Debt Relief, Joy & Happiness, Protection from Evil */}
          {data.predictions.targeted_remedies && data.predictions.targeted_remedies.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                <ShieldAlert className="w-4 h-4" /> Targeted Horoscope Remedies (Debt Relief, Joy, Protection, Home Peace &amp; Health)
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {data.predictions.targeted_remedies.map((rem, idx) => (
                  <div
                    key={idx}
                    className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3 flex flex-col justify-between"
                  >
                    <div className="space-y-3">
                      <h4 className="text-base font-bold text-amber-300">
                        {plainEnglish ? rem.plain_title : rem.category}
                      </h4>
                      <p className="text-base text-slate-200 leading-relaxed">
                        {plainEnglish ? rem.plain_note : rem.astro_note}
                      </p>
                      <div className="text-sm text-emerald-200/95 border-l-2 border-emerald-500/60 pl-3.5 py-0.5 leading-relaxed">
                        <span className="font-semibold text-emerald-300">What to Do: </span>
                        {rem.action}
                      </div>
                    </div>

                    <div className="space-y-2.5 pt-2">
                      <MantraPlayer
                        title="Recommended Mantra"
                        mantra={rem.mantra}
                        devanagari={rem.mantra_devanagari}
                        phonetic={rem.mantra_phonetic}
                        meaning={rem.mantra_meaning}
                      />
                      <div className="text-xs text-slate-400">
                        <span className="font-semibold text-slate-300">Basis: </span>
                        {rem.basis}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 7: Live Transits (Gochar), Daily Panchang & Muhurat */}
      {tab === 'transits' && (
        <div className="space-y-6">
          {data.live_transits && (
            <>
              {/* Today's Live Panchang */}
              <div className="bg-slate-900/80 border border-indigo-500/30 rounded-2xl p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                    <Sun className="w-4 h-4" /> Today&apos;s Live Panchang ({data.live_transits.daily_panchang.date})
                  </h3>
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                    {data.live_transits.daily_panchang.vara} • Moon in {data.live_transits.daily_panchang.moon_sign}
                  </span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                  <InfoItem label="Tithi" value={data.live_transits.daily_panchang.tithi} />
                  <InfoItem label="Nakshatra" value={`${data.live_transits.daily_panchang.nakshatra} (${data.live_transits.daily_panchang.nakshatra_lord})`} />
                  <InfoItem label="Yoga" value={data.live_transits.daily_panchang.yoga} />
                  <InfoItem label="Karana" value={data.live_transits.daily_panchang.karana} />
                </div>
              </div>

              {/* Live Gochar Transits */}
              <div className="space-y-3">
                <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                  <Sparkles className="w-4 h-4" /> Live Planetary Transits (Gochar Relative to Your Chart)
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {data.live_transits.transits.map((tr) => (
                    <div
                      key={tr.planet}
                      className={`rounded-2xl p-4 border space-y-2 ${
                        tr.is_key_transit
                          ? 'bg-slate-900/90 border-amber-500/35'
                          : 'bg-slate-900/65 border-slate-800'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-amber-300 text-sm">{tr.planet}</span>
                          {!plainEnglish && (
                            <span className="text-xs text-slate-400">
                              {tr.sign_name} ({tr.degree}°) • {tr.nakshatra}
                            </span>
                          )}
                        </div>
                        <span
                          className={`text-[11px] px-2.5 py-0.5 rounded-full font-semibold ${
                            tr.status === 'Favorable'
                              ? 'bg-emerald-500/20 text-emerald-300'
                              : 'bg-amber-500/20 text-amber-300'
                          }`}
                        >
                          {tr.status}
                        </span>
                      </div>

                      {!plainEnglish && (
                        <div className="flex flex-wrap gap-1.5 text-[11px]">
                          <span className="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300">
                            House {tr.house_from_lagna} from Lagna
                          </span>
                          <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                            House {tr.house_from_moon} from Moon
                          </span>
                        </div>
                      )}

                      <p className="text-xs text-slate-200 leading-relaxed">
                        {plainEnglish ? tr.plain_effect : tr.astro_effect}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {/* Auspicious Muhurat Suggestions */}
          {data.muhurat && data.muhurat.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                <CalendarDays className="w-4 h-4" /> Auspicious Muhurat Suggestions
              </h3>
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                {data.muhurat.map((m, idx) => (
                  <div
                    key={idx}
                    className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-3 flex flex-col justify-between"
                  >
                    <div className="space-y-2.5">
                      <h4 className="text-sm font-bold text-amber-300">{m.occasion}</h4>
                      <div className="text-xs space-y-1.5">
                        <div>
                          <span className="text-slate-400">Best Days: </span>
                          <span className="text-emerald-300 font-medium">{m.favorable_days.join(', ')}</span>
                        </div>
                        <div>
                          <span className="text-slate-400">Auspicious Nakshatras: </span>
                          <span className="text-slate-200">{m.auspicious_nakshatras.join(', ')}</span>
                        </div>
                        <div>
                          <span className="text-slate-400">Favorable Tithis: </span>
                          <span className="text-slate-200">{m.auspicious_tithis.join(', ')}</span>
                        </div>
                        <div>
                          <span className="text-slate-400">Avoid: </span>
                          <span className="text-rose-300">{m.avoid}</span>
                        </div>
                      </div>
                      <p className="text-xs text-indigo-200/90 bg-indigo-950/30 border border-indigo-500/20 rounded-xl px-3 py-2 leading-relaxed">
                        {m.guidance}
                      </p>
                    </div>
                    <div className="text-[11px] text-slate-400">
                      <span className="font-semibold text-slate-300">Basis: </span>
                      {m.basis}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 8: Numerology */}
      {tab === 'numerology' && data.numerology && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-slate-900/80 border border-amber-500/30 rounded-2xl p-4 text-center">
              <div className="text-[11px] uppercase tracking-wider text-slate-400">
                {plainEnglish ? 'Birth Number' : 'Mulank (Birth)'}
              </div>
              <div className="text-3xl font-extrabold text-amber-400 mt-1">
                {data.numerology.numbers.mulank}
              </div>
              {!plainEnglish && (
                <div className="text-xs text-indigo-300 mt-0.5">
                  {data.numerology.numbers.mulank_planet}
                </div>
              )}
            </div>

            <div className="bg-slate-900/80 border border-indigo-500/30 rounded-2xl p-4 text-center">
              <div className="text-[11px] uppercase tracking-wider text-slate-400">
                {plainEnglish ? 'Life Path Number' : 'Bhagyank (Destiny)'}
              </div>
              <div className="text-3xl font-extrabold text-indigo-300 mt-1">
                {data.numerology.numbers.bhagyank}
              </div>
              {!plainEnglish && (
                <div className="text-xs text-slate-300 mt-0.5">
                  {data.numerology.numbers.bhagyank_planet}
                </div>
              )}
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 text-center">
              <div className="text-[11px] uppercase tracking-wider text-slate-400">
                {plainEnglish ? 'Name Number' : 'Namank (Chaldean)'}
              </div>
              <div className="text-3xl font-extrabold text-emerald-400 mt-1">
                {data.numerology.numbers.namank}
              </div>
              <div className="text-[11px] text-slate-300 mt-0.5">
                {data.numerology.numbers.name_harmonizes ? 'Harmonious' : 'Neutral'}
              </div>
            </div>

            <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-4 text-center">
              <div className="text-[11px] uppercase tracking-wider text-slate-400">
                Personal Year ({data.numerology.numbers.current_year})
              </div>
              <div className="text-3xl font-extrabold text-amber-300 mt-1">
                {data.numerology.numbers.personal_year}
              </div>
              <div className="text-[11px] text-slate-400 mt-0.5">Annual Cycle</div>
            </div>
          </div>

          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 text-sm">
            <div>
              <div className="text-xs text-slate-400 mb-1">Lucky Numbers</div>
              <div className="font-semibold text-amber-300">
                {data.numerology.lucky.numbers.join(', ')}
              </div>
            </div>
            {data.numerology.lucky.avoid_numbers && (
              <div>
                <div className="text-xs text-slate-400 mb-1">Challenging Numbers</div>
                <div className="font-semibold text-rose-300">
                  {data.numerology.lucky.avoid_numbers.join(', ')}
                </div>
              </div>
            )}
            <div>
              <div className="text-xs text-slate-400 mb-1">Lucky Days</div>
              <div className="font-semibold text-emerald-300">
                {data.numerology.lucky.days.join(', ')}
              </div>
            </div>
            <div>
              <div className="text-xs text-slate-400 mb-1">Lucky Colors</div>
              <div className="font-semibold text-indigo-300">
                {data.numerology.lucky.colors.join(', ')}
              </div>
            </div>
            {data.numerology.lucky.gemstone && (
              <div>
                <div className="text-xs text-slate-400 mb-1">Lucky Gemstone</div>
                <div className="font-semibold text-amber-200">
                  {data.numerology.lucky.gemstone}
                </div>
              </div>
            )}
          </div>

          {data.numerology.character && (
            <div className="bg-slate-900/80 border border-indigo-500/30 rounded-2xl p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
                  <User className="w-4 h-4" /> Numerology Character &amp; Life Essentials
                </h3>
                <span className="text-xs px-3 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                  {data.numerology.character.headline}
                </span>
              </div>

              <p className="text-sm text-slate-200 leading-relaxed">
                {plainEnglish
                  ? data.numerology.character.plain_summary
                  : data.numerology.character.astro_summary}
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-2">
                  <div className="text-xs font-semibold text-emerald-300">Core Strengths</div>
                  <div className="flex flex-wrap gap-1.5">
                    {data.numerology.character.strengths.map((s, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-200 border border-emerald-500/25"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-2">
                  <div className="text-xs font-semibold text-amber-300">Watch-Outs &amp; Growth Areas</div>
                  <div className="flex flex-wrap gap-1.5">
                    {data.numerology.character.challenges.map((c, i) => (
                      <span
                        key={i}
                        className="text-[11px] px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-200 border border-amber-500/25"
                      >
                        {c}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 text-xs">
                  <div className="font-semibold text-indigo-300 mb-1">Recommended Career Paths</div>
                  <p className="text-slate-300 capitalize">{data.numerology.character.recommended_careers}</p>
                </div>

                <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 text-xs">
                  <div className="font-semibold text-cyan-300 mb-1">Health &amp; Wellness Focus</div>
                  <p className="text-slate-300 capitalize">{data.numerology.character.health_focus}</p>
                </div>
              </div>

              <div className="text-[11px] text-slate-400">
                <span className="font-semibold text-slate-300">Basis: </span>
                {data.numerology.character.basis}
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              data.numerology.predictions.core_nature,
              data.numerology.predictions.life_path,
              data.numerology.predictions.relationships,
              data.numerology.predictions.name_vibration,
              data.numerology.predictions.personal_year_forecast,
            ].map((item, idx) => (
              <div
                key={idx}
                className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5 space-y-2.5"
              >
                <h4 className="text-sm font-semibold text-amber-300 flex items-center gap-2">
                  <Hash className="w-4 h-4 text-indigo-400" /> {item.title}
                </h4>
                <p className="text-sm text-slate-200 leading-relaxed">
                  {plainEnglish ? item.plain : item.astro}
                </p>
                <div className="text-[11px] text-slate-400">
                  <span className="font-semibold text-slate-300">Basis: </span>
                  {item.basis}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 8: Daily Routine (Monday - Sunday Guide) */}
      {tab === 'daily_routine' && (
        <div className="space-y-4">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-5">
            <h3 className="text-base font-semibold text-amber-400 flex items-center gap-2">
              <CalendarDays className="w-4 h-4" /> Daily Vedic Routine (Monday – Sunday)
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              What to focus on each day of the week, with your Lagna Lord&apos;s day and active Mahadasha day highlighted.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.daily_routine.map((item) => (
              <div
                key={item.day}
                className={`rounded-2xl p-5 border space-y-2.5 ${
                  item.is_favorable
                    ? 'bg-amber-950/15 border-amber-500/45'
                    : 'bg-slate-900/80 border-slate-800'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-base font-bold text-amber-300">
                      {item.day} <span className="text-xs font-normal text-slate-400">• {item.planet}</span>
                    </div>
                    <div className="text-xs text-indigo-300 font-medium mt-0.5">{item.focus}</div>
                  </div>
                  <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-200">
                    {item.color}
                  </span>
                </div>

                {item.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {item.tags.map((t) => (
                      <span
                        key={t}
                        className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-semibold"
                      >
                        {t}
                      </span>
                    ))}
                  </div>
                )}

                <p className="text-base text-slate-200 leading-relaxed">{item.what_to_do}</p>
                <div className="text-sm text-slate-300 border-l-2 border-amber-500/50 pl-3.5 py-0.5">
                  <span className="text-amber-400 font-semibold">Daily Practice: </span>
                  {item.practice}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

const InfoItem: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="py-2 border-b border-slate-800/70">
    <div className="text-xs text-slate-400">{label}</div>
    <div className="text-base font-medium text-slate-100 mt-0.5">{value}</div>
  </div>
);

const Row: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="flex items-center justify-between py-1.5 border-b border-slate-800/60 last:border-b-0">
    <span className="text-slate-400">{label}</span>
    <span className="text-slate-100 font-medium text-right">{value}</span>
  </div>
);

const PredictionCard: React.FC<{
  icon: React.ReactNode;
  title: string;
  text: string;
  section?: PredictionSection;
  plainEnglish?: boolean;
}> = ({ icon, title, text, section, plainEnglish = false }) => (
  <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-6 space-y-3.5">
    <h4 className="text-base font-semibold text-amber-300 flex items-center gap-2">
      {icon} {title}
    </h4>
    {section ? (
      plainEnglish ? (
        <>
          <p className="text-base text-slate-200 leading-relaxed">
            {section.plain_summary || section.overview}
          </p>
          {section.plain_highlights && section.plain_highlights.length > 0 && (
            <ul className="space-y-1.5 text-sm text-slate-300 list-disc list-inside">
              {section.plain_highlights.map((h, i) => (
                <li key={i}>{h}</li>
              ))}
            </ul>
          )}
          <div className="text-sm text-emerald-300/95 border-l-2 border-emerald-500/60 pl-3.5 py-0.5">
            <span className="font-semibold">Guidance: </span>
            {section.advice}
          </div>
          {section.basis && (
            <div className="text-xs text-slate-400">
              <span className="font-semibold text-slate-300">Basis: </span>
              {section.basis}
            </div>
          )}
        </>
      ) : (
        <>
          <p className="text-base text-slate-200 leading-relaxed">{section.overview}</p>
          <div className="text-sm text-indigo-200/95 border-l-2 border-indigo-400/60 pl-3.5 py-0.5 leading-relaxed">
            <span className="font-semibold text-indigo-300">Star &amp; Lagna Influence: </span>
            {section.star_lagna}
          </div>
          <ul className="space-y-1.5 text-sm text-slate-300 list-disc list-inside">
            {section.highlights.map((h, i) => (
              <li key={i}>{h}</li>
            ))}
          </ul>
          <div className="text-sm text-emerald-300/95 border-l-2 border-emerald-500/60 pl-3.5 py-0.5">
            <span className="font-semibold">Guidance: </span>
            {section.advice}
          </div>
          {section.basis && (
            <div className="text-xs text-slate-400">
              <span className="font-semibold text-slate-300">Basis: </span>
              {section.basis}
            </div>
          )}
        </>
      )
    ) : (
      <p className="text-base text-slate-300 leading-relaxed">{text}</p>
    )}
  </div>
);
