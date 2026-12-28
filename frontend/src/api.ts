import type { CitySuggestion, KundliData, MatchHistoryItem, MatchResult, Profile } from './types';

const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json();
}

export function searchCities(q: string): Promise<CitySuggestion[]> {
  return request(`/cities?q=${encodeURIComponent(q)}&limit=8`);
}

export function listProfiles(): Promise<Profile[]> {
  return request('/profiles');
}

export function createProfile(payload: {
  name: string;
  gender: string;
  dob: string;
  tob: string;
  pob: string;
  latitude: number;
  longitude: number;
  timezone?: string;
}): Promise<Profile> {
  return request('/profiles', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function deleteProfile(id: number): Promise<{ deleted: boolean }> {
  return request(`/profiles/${id}`, { method: 'DELETE' });
}

export function updateProfile(id: number, payload: BirthPayload): Promise<Profile> {
  return request(`/profiles/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function listMatches(): Promise<MatchHistoryItem[]> {
  return request('/matches');
}

export function deleteMatch(id: number): Promise<{ deleted: boolean }> {
  return request(`/matches/${id}`, { method: 'DELETE' });
}

export function getProfileKundli(id: number): Promise<KundliData> {
  return request(`/profiles/${id}/kundli`);
}

export interface BirthPayload {
  name: string;
  gender: string;
  dob: string;
  tob: string;
  pob: string;
  latitude: number;
  longitude: number;
  timezone?: string;
}

export function matchProfiles(person1Id: number, person2Id: number): Promise<MatchResult> {
  return request('/match', {
    method: 'POST',
    body: JSON.stringify({ person1_id: person1Id, person2_id: person2Id }),
  });
}

export function matchKundliRequest(payload: {
  person1_id?: number;
  person2_id?: number;
  person1?: BirthPayload;
  person2?: BirthPayload;
}): Promise<MatchResult> {
  return request('/match', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
