import { useEffect, useState } from 'react';
import { HeartHandshake, Moon, Pencil, Plus, Sparkles, Sun, Trash2, User } from 'lucide-react';
import { deleteProfile, getProfileKundli, listProfiles } from './api';
import { KundliDashboard } from './components/KundliDashboard';
import { MatchmakingView } from './components/MatchmakingView';
import { ProfileForm } from './components/ProfileForm';
import type { KundliData, Profile } from './types';

type AppView = 'kundli' | 'match' | 'create' | 'edit';

export function App() {
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [editingProfile, setEditingProfile] = useState<Profile | null>(null);
  const [kundli, setKundli] = useState<KundliData | null>(null);
  const [view, setView] = useState<AppView>('create');
  const [loadingKundli, setLoadingKundli] = useState(false);
  const [plainEnglish, setPlainEnglish] = useState(false);
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [darkMode]);

  const loadProfiles = async () => {
    try {
      const list = await listProfiles();
      setProfiles(list);
      if (list.length > 0 && selectedId === null) {
        handleSelectProfile(list[0].id);
      }
    } catch {
      // Backend might be starting up
    }
  };

  useEffect(() => {
    loadProfiles();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSelectProfile = async (id: number) => {
    setSelectedId(id);
    setView('kundli');
    setLoadingKundli(true);
    try {
      const data = await getProfileKundli(id);
      setKundli(data);
    } finally {
      setLoadingKundli(false);
    }
  };

  const handleCreated = async (profile: Profile) => {
    setProfiles((prev) => [profile, ...prev]);
    await handleSelectProfile(profile.id);
  };

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    await deleteProfile(id);
    const remaining = profiles.filter((p) => p.id !== id);
    setProfiles(remaining);
    if (selectedId === id) {
      setSelectedId(null);
      setKundli(null);
      if (remaining.length > 0) {
        handleSelectProfile(remaining[0].id);
      } else {
        setView('create');
      }
    }
  };

  return (
    <div className="min-h-screen text-slate-100 flex flex-col">
      {/* Top Navbar */}
      <header className="border-b border-white/10 bg-slate-950/70 backdrop-blur-xl sticky top-0 z-30 no-print">
        <div className="w-full px-5 sm:px-10 h-20 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-400 to-orange-600 flex items-center justify-center text-slate-950 font-bold">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-amber-400 leading-tight">Kundli Studio</h1>
              <p className="text-[11px] text-slate-400">Vedic Horoscope & Matchmaking</p>
            </div>
          </div>

          <nav className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setDarkMode((d) => !d)}
              title={darkMode ? 'Switch to Warm Daylight theme' : 'Switch to Soft Dark theme'}
              className="px-3 py-2 rounded-xl text-xs font-medium bg-slate-900 text-slate-300 border border-slate-800 hover:bg-slate-800 flex items-center gap-1.5 transition cursor-pointer"
            >
              {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-500" />}
              {darkMode ? 'Daylight' : 'Soft Dark'}
            </button>
            <div className="flex bg-slate-900 p-1 rounded-xl border border-slate-800 text-[11px] mr-1">
              <button
                type="button"
                onClick={() => setPlainEnglish(true)}
                className={`px-2.5 py-1 rounded-lg font-medium transition cursor-pointer ${
                  plainEnglish ? 'bg-indigo-500 text-white' : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Plain English
              </button>
              <button
                type="button"
                onClick={() => setPlainEnglish(false)}
                className={`px-2.5 py-1 rounded-lg font-medium transition cursor-pointer ${
                  !plainEnglish ? 'bg-indigo-500 text-white' : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Astrological
              </button>
            </div>
            <button
              onClick={() => setView('create')}
              className={`px-3.5 py-2 rounded-xl text-xs font-medium flex items-center gap-1.5 transition cursor-pointer ${
                view === 'create'
                  ? 'bg-amber-500 text-slate-950 font-semibold'
                  : 'bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <Plus className="w-4 h-4" /> New Profile
            </button>
            <button
              onClick={() => setView('kundli')}
              disabled={!kundli}
              className={`px-3.5 py-2 rounded-xl text-xs font-medium flex items-center gap-1.5 transition cursor-pointer disabled:opacity-40 ${
                view === 'kundli'
                  ? 'bg-amber-500 text-slate-950 font-semibold'
                  : 'bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <User className="w-4 h-4" /> Personal Kundli
            </button>
            <button
              onClick={() => setView('match')}
              className={`px-3.5 py-2 rounded-xl text-xs font-medium flex items-center gap-1.5 transition cursor-pointer ${
                view === 'match'
                  ? 'bg-amber-500 text-slate-950 font-semibold'
                  : 'bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <HeartHandshake className="w-4 h-4" /> Match Pairing
            </button>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <div className="w-full px-5 sm:px-10 py-8 flex-1 flex flex-col lg:flex-row gap-8">
        {/* Saved Profiles Sidebar */}
        <aside className="w-full lg:w-64 xl:w-72 shrink-0 space-y-4 no-print">
          <div className="flex items-center justify-between px-1">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Saved Profiles ({profiles.length})
            </h2>
          </div>

          {profiles.length === 0 ? (
            <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 text-xs text-slate-400">
              No profiles yet. Create your first birth profile to view your Kundli.
            </div>
          ) : (
            <div className="space-y-2">
              {profiles.map((p) => {
                const active = selectedId === p.id && view === 'kundli';
                return (
                  <div
                    key={p.id}
                    onClick={() => handleSelectProfile(p.id)}
                    className={`group rounded-2xl p-4 border cursor-pointer transition-all duration-200 flex items-start justify-between gap-3 ${
                      active
                        ? 'bg-amber-500/12 border-amber-500/50 shadow-lg shadow-amber-500/10'
                        : 'bg-slate-900/55 backdrop-blur-md border-white/8 hover:border-white/20 hover:bg-slate-900/80'
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="font-semibold text-base text-slate-100 truncate">{p.name}</div>
                      <div className="text-sm text-slate-400 mt-0.5">
                        {p.dob} • {p.tob}
                      </div>
                      <div className="text-xs text-slate-500 truncate mt-0.5">{p.pob}</div>
                    </div>
                    <div className="flex items-center gap-1 shrink-0">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setEditingProfile(p);
                          setView('edit');
                        }}
                        title="Edit profile"
                        className="text-slate-500 hover:text-amber-400 p-1 rounded-lg opacity-70 group-hover:opacity-100 transition cursor-pointer"
                      >
                        <Pencil className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={(e) => handleDelete(p.id, e)}
                        title="Delete profile"
                        className="text-slate-500 hover:text-rose-400 p-1 rounded-lg opacity-70 group-hover:opacity-100 transition cursor-pointer"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </aside>

        {/* Main Workspace */}
        <main className="flex-1 min-w-0">
          {view === 'create' && <ProfileForm onCreated={handleCreated} />}

          {view === 'edit' && editingProfile && (
            <ProfileForm
              key={editingProfile.id}
              initialProfile={editingProfile}
              onCreated={handleCreated}
              onUpdated={async (updated) => {
                setProfiles((prev) => prev.map((item) => (item.id === updated.id ? updated : item)));
                setEditingProfile(null);
                await handleSelectProfile(updated.id);
              }}
              onCancel={() => {
                setEditingProfile(null);
                setView(kundli ? 'kundli' : 'create');
              }}
            />
          )}

          {view === 'kundli' && (
            loadingKundli ? (
              <div className="bg-slate-900/70 border border-slate-800 rounded-2xl p-12 text-center text-slate-400">
                Calculating planetary positions, charts, and Dashas...
              </div>
            ) : kundli ? (
              <KundliDashboard data={kundli} plainEnglish={plainEnglish} />
            ) : (
              <ProfileForm onCreated={handleCreated} />
            )
          )}

          {view === 'match' && (
            <MatchmakingView
              profiles={profiles}
              plainEnglish={plainEnglish}
              onProfileCreated={(p) => setProfiles((prev) => [p, ...prev])}
            />
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
