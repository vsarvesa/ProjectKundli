import React, { useEffect, useState } from 'react';
import { MapPin, Search, Sparkles, UserPlus } from 'lucide-react';
import { createProfile, searchCities, updateProfile } from '../api';
import type { CitySuggestion, Profile } from '../types';

interface Props {
  onCreated: (profile: Profile) => void;
  initialProfile?: Profile | null;
  onUpdated?: (profile: Profile) => void;
  onCancel?: () => void;
}

export const ProfileForm: React.FC<Props> = ({ onCreated, initialProfile, onUpdated, onCancel }) => {
  const [name, setName] = useState(initialProfile?.name || '');
  const [gender, setGender] = useState(initialProfile?.gender || 'male');
  const [dob, setDob] = useState(initialProfile?.dob || '1996-08-15');
  const [tob, setTob] = useState(initialProfile?.tob || '09:30');
  const [pobQuery, setPobQuery] = useState(initialProfile?.pob || '');
  const [suggestions, setSuggestions] = useState<CitySuggestion[]>([]);
  const [selectedCity, setSelectedCity] = useState<CitySuggestion | null>(null);
  const [showDropdown, setShowDropdown] = useState(false);
  const [manualCoords, setManualCoords] = useState(false);
  const [lat, setLat] = useState(initialProfile ? String(initialProfile.latitude) : '28.6139');
  const [lon, setLon] = useState(initialProfile ? String(initialProfile.longitude) : '77.2090');
  const [tz, setTz] = useState(initialProfile?.timezone || 'Asia/Kolkata');
  const [loading, setLoading] = useState(false);
  const [cityError, setCityError] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (selectedCity && pobQuery === selectedCity.display_name) return;
    if (pobQuery.trim().length < 2) {
      setSuggestions([]);
      setCityError('');
      return;
    }
    const timer = setTimeout(async () => {
      try {
        setCityError('');
        const res = await searchCities(pobQuery.trim());
        setSuggestions(res);
        setShowDropdown(true);
        if (res.length === 0) {
          setCityError('No matching city found. Try another spelling or enter coordinates manually.');
        }
      } catch {
        setSuggestions([]);
        setCityError('Could not reach backend city lookup (make sure backend server is running on port 8000).');
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [pobQuery, selectedCity]);

  const handleSelectCity = (city: CitySuggestion) => {
    setSelectedCity(city);
    setPobQuery(city.display_name);
    setLat(String(city.latitude));
    setLon(String(city.longitude));
    setTz(city.timezone);
    setShowDropdown(false);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    if (!name.trim()) {
      setError('Please enter a name.');
      return;
    }
    if (!pobQuery.trim()) {
      setError('Please enter or select a place of birth.');
      return;
    }
    const numLat = parseFloat(lat);
    const numLon = parseFloat(lon);
    if (Number.isNaN(numLat) || Number.isNaN(numLon)) {
      setError('Please select a city from the list or enter valid coordinates.');
      return;
    }

    setLoading(true);
    try {
      const payload = {
        name: name.trim(),
        gender,
        dob,
        tob,
        pob: pobQuery.trim(),
        latitude: numLat,
        longitude: numLon,
        timezone: tz || undefined,
      };
      if (initialProfile) {
        const updated = await updateProfile(initialProfile.id, payload);
        onUpdated?.(updated);
      } else {
        const profile = await createProfile(payload);
        setName('');
        onCreated(profile);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-slate-900/65 backdrop-blur-md border border-white/10 rounded-3xl p-7 sm:p-8 shadow-2xl shadow-black/30 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-amber-400 flex items-center gap-2">
            <UserPlus className="w-5 h-5" /> {initialProfile ? `Edit Profile — ${initialProfile.name}` : 'Create Kundli Profile'}
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            {initialProfile ? 'Update birth details and recalculate horoscope' : 'Enter birth details to generate full horoscope, charts, dashas & predictions'}
          </p>
        </div>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="text-xs text-slate-400 hover:text-slate-200 px-3 py-1.5 rounded-lg border border-slate-700 cursor-pointer"
          >
            Cancel
          </button>
        )}
      </div>

      {error && (
        <div className="bg-red-950/60 border border-red-700/60 text-red-200 text-sm px-4 py-2.5 rounded-xl">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Full Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g., Aarav Sharma"
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
            required
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Gender</label>
          <select
            value={gender}
            onChange={(e) => setGender(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
          >
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="unspecified">Other / Prefer not to say</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Date of Birth</label>
          <input
            type="date"
            value={dob}
            onChange={(e) => setDob(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
            required
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Time of Birth (24h)</label>
          <input
            type="time"
            value={tob}
            onChange={(e) => setTob(e.target.value)}
            className="w-full bg-slate-950 border border-slate-700 rounded-xl px-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
            required
          />
        </div>
      </div>

      <div className="relative">
        <div className="flex items-center justify-between mb-1.5">
          <label className="block text-xs font-medium text-slate-300">Place of Birth</label>
          <button
            type="button"
            onClick={() => setManualCoords(!manualCoords)}
            className="text-xs text-amber-400 hover:text-amber-300"
          >
            {manualCoords ? 'Hide coordinates' : 'Edit coordinates manually'}
          </button>
        </div>
        <div className="relative">
          <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-3" />
          <input
            type="text"
            value={pobQuery}
            onChange={(e) => {
              setPobQuery(e.target.value);
              setSelectedCity(null);
            }}
            onFocus={() => suggestions.length > 0 && setShowDropdown(true)}
            placeholder="Start typing city name (e.g., Delhi, Mumbai, Jaipur, London)..."
            className="w-full bg-slate-950 border border-slate-700 rounded-xl pl-10 pr-3.5 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-amber-500"
            required
          />
        </div>

        {cityError && (
          <p className="text-xs text-amber-400 mt-1.5">{cityError}</p>
        )}

        {showDropdown && suggestions.length > 0 && (
          <div className="absolute z-20 w-full mt-1.5 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl max-h-60 overflow-y-auto">
            {suggestions.map((c, idx) => (
              <button
                key={`${c.display_name}-${idx}`}
                type="button"
                onClick={() => handleSelectCity(c)}
                className="w-full text-left px-4 py-2.5 hover:bg-slate-800 flex items-center justify-between border-b border-slate-800/60 last:border-b-0"
              >
                <span className="text-sm text-slate-100 flex items-center gap-2">
                  <MapPin className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                  {c.display_name}
                </span>
                <span className="text-xs text-slate-400">
                  {c.latitude.toFixed(2)}, {c.longitude.toFixed(2)} ({c.timezone})
                </span>
              </button>
            ))}
          </div>
        )}
      </div>

      {manualCoords && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-slate-950/60 p-3.5 rounded-xl border border-slate-800">
          <div>
            <label className="block text-[11px] text-slate-400 mb-1">Latitude</label>
            <input
              type="number"
              step="0.0001"
              value={lat}
              onChange={(e) => setLat(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-100"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1">Longitude</label>
            <input
              type="number"
              step="0.0001"
              value={lon}
              onChange={(e) => setLon(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-100"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1">Timezone (IANA)</label>
            <input
              type="text"
              value={tz}
              onChange={(e) => setTz(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-100"
            />
          </div>
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-400 hover:to-orange-400 disabled:opacity-50 text-slate-950 font-semibold py-2.5 px-5 rounded-xl flex items-center justify-center gap-2 transition cursor-pointer"
      >
        <Sparkles className="w-4 h-4" />
        {loading
          ? initialProfile ? 'Updating Kundli...' : 'Generating Kundli...'
          : initialProfile ? 'Save Changes & Recalculate Kundli' : 'Generate & Save Kundli Profile'}
      </button>
    </form>
  );
};
