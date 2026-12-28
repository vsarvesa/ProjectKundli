export interface CitySuggestion {
  name: string;
  display_name: string;
  country: string;
  latitude: number;
  longitude: number;
  timezone: string;
  population: number;
}

export interface Profile {
  id: number;
  name: string;
  gender: string;
  dob: string;
  tob: string;
  pob: string;
  latitude: number;
  longitude: number;
  timezone: string;
  created_at: string;
}

export interface PlanetPosition {
  name: string;
  abbr: string;
  sanskrit: string;
  longitude: number;
  sign_id: number;
  sign_name: string;
  sign_sanskrit: string;
  degree: number;
  dms: string;
  nakshatra_id: number;
  nakshatra: string;
  nakshatra_lord: string;
  pada: number;
  house: number;
  retrograde: boolean;
  combust: boolean;
  dignity: string;
  navamsa_sign_id: number;
  navamsa_sign_name: string;
  dashamsha_sign_id: number;
  dashamsha_sign_name: string;
}

export interface ChartHouse {
  house: number;
  sign_id: number;
  sign_name: string;
  sign_sanskrit: string;
  sign_lord: string;
  planets: string[];
}

export interface KundliChart {
  name: string;
  lagna_sign: number;
  houses: ChartHouse[];
}

export interface Pratyantardasha {
  lord: string;
  start: string;
  end: string;
  is_current: boolean;
  house?: number | null;
  sign_name?: string | null;
  dignity?: string | null;
  synergy?: string;
  prediction?: string;
  plain_prediction?: string;
  what_to_do?: string;
  mantra?: string;
  mantra_devanagari?: string;
  mantra_phonetic?: string;
  mantra_meaning?: string;
}

export interface Antardasha {
  lord: string;
  start: string;
  end: string;
  is_current: boolean;
  pratyantardashas: Pratyantardasha[];
}

export interface Mahadasha {
  lord: string;
  years: number;
  start: string;
  end: string;
  is_current: boolean;
  house: number | null;
  sign_name: string | null;
  dignity: string | null;
  prediction: string;
  plain_prediction?: string;
  antardashas: Antardasha[];
}

export interface TargetedRemedy {
  category: string;
  plain_title: string;
  action: string;
  astro_note: string;
  plain_note: string;
  basis: string;
  mantra: string;
  mantra_devanagari: string;
  mantra_phonetic: string;
  mantra_meaning: string;
}

export interface PredictionSection {
  overview: string;
  plain_summary?: string;
  plain_highlights?: string[];
  star_lagna: string;
  highlights: string[];
  advice: string;
  basis?: string;
}

export interface NumerologyPredictionItem {
  title: string;
  plain: string;
  astro: string;
  basis: string;
}

export interface NumerologyData {
  numbers: {
    mulank: number;
    mulank_planet: string;
    bhagyank: number;
    bhagyank_root: number;
    bhagyank_planet: string;
    namank: number;
    namank_planet: string;
    name_harmonizes: boolean;
    personal_year: number;
    current_year: number;
  };
  lucky: {
    numbers: number[];
    avoid_numbers?: number[];
    days: string[];
    colors: string[];
    gemstone?: string;
  };
  character?: {
    headline: string;
    plain_summary: string;
    astro_summary: string;
    strengths: string[];
    challenges: string[];
    recommended_careers: string;
    health_focus: string;
    basis: string;
  };
  predictions: {
    core_nature: NumerologyPredictionItem;
    life_path: NumerologyPredictionItem;
    relationships: NumerologyPredictionItem;
    name_vibration: NumerologyPredictionItem;
    personal_year_forecast: NumerologyPredictionItem;
  };
}

export interface LiveTransitItem {
  planet: string;
  is_key_transit: boolean;
  sign_name: string;
  degree: number;
  nakshatra: string;
  house_from_moon: number;
  house_from_lagna: number;
  status: string;
  astro_effect: string;
  plain_effect: string;
}

export interface LiveTransitsData {
  daily_panchang: {
    date: string;
    vara: string;
    tithi: string;
    nakshatra: string;
    nakshatra_lord: string;
    yoga: string;
    karana: string;
    moon_sign: string;
  };
  transits: LiveTransitItem[];
}

export interface MuhuratItem {
  occasion: string;
  favorable_days: string[];
  auspicious_nakshatras: string[];
  auspicious_tithis: string[];
  avoid: string;
  guidance: string;
  basis: string;
}

export interface DailyRoutineItem {
  day: string;
  planet: string;
  color: string;
  focus: string;
  what_to_do: string;
  practice: string;
  tags: string[];
  is_favorable: boolean;
}

export interface KundliData {
  meta: {
    name: string;
    gender: string;
    dob: string;
    tob: string;
    pob: string;
    latitude: number;
    longitude: number;
    timezone: string;
    ayanamsa: string;
  };
  basic_details: {
    ascendant: string;
    ascendant_sanskrit: string;
    ascendant_lord: string;
    ascendant_degree: string;
    ascendant_nakshatra: string;
    moon_sign: string;
    moon_sign_sanskrit: string;
    moon_sign_lord: string;
    sun_sign: string;
    nakshatra: string;
    nakshatra_pada: number;
    nakshatra_lord: string;
    name_syllable: string;
  };
  character_profile?: {
    headline: string;
    plain_description: string;
    astro_description: string;
    traits: string[];
    basis: string;
  };
  panchang: {
    vara: string;
    tithi: string;
    nakshatra: string;
    yoga: string;
    karana: string;
  };
  avakahada: {
    varna: string;
    vashya: string;
    yoni: string;
    gan: string;
    nadi: string;
    tatva: string;
    deity: string;
  };
  planets: PlanetPosition[];
  charts: {
    d1: KundliChart;
    moon: KundliChart;
    d9: KundliChart;
    d10: KundliChart;
  };
  dasha: {
    balance_at_birth: string;
    current_mahadasha: string;
    current_antardasha: string;
    current_pratyantardasha: string;
    mahadashas: Mahadasha[];
  };
  doshas: {
    mangal_dosha: {
      present: boolean;
      status: string;
      mars_house_lagna: number;
      mars_house_moon: number;
      cancellations: string[];
      description: string;
    };
    kaal_sarp_dosha: {
      present: boolean;
      description: string;
    };
    sade_sati: {
      active: boolean;
      phase: string;
      advice: string;
    };
  };
  yogas: Array<{
    name: string;
    category: string;
    description: string;
  }>;
  predictions: {
    personality: string;
    career: string;
    wealth: string;
    relationships: string;
    health: string;
    current_dasha_forecast: string;
    sections?: {
      personality: PredictionSection;
      career: PredictionSection;
      wealth: PredictionSection;
      relationships: PredictionSection;
      health: PredictionSection;
      dasha: PredictionSection;
    };
    remedies: {
      primary_gemstone: string;
      favorable_day: string;
      lucky_color: string;
      mantra: string;
      mantra_devanagari: string;
      mantra_phonetic: string;
      mantra_meaning: string;
      guidance: string;
    };
    targeted_remedies?: TargetedRemedy[];
  };
  daily_routine: DailyRoutineItem[];
  numerology?: NumerologyData;
  live_transits?: LiveTransitsData;
  muhurat?: MuhuratItem[];
}

export interface PartnerRemedy {
  name: string;
  primary_gemstone: string;
  favorable_day: string;
  lucky_color: string;
  mantra: string;
  mantra_devanagari: string;
  mantra_phonetic: string;
  mantra_meaning: string;
  guidance: string;
}

export interface CoupleMantra {
  title: string;
  mantra: string;
  mantra_devanagari: string;
  mantra_phonetic: string;
  mantra_meaning: string;
}

export interface MarriedPathObservation {
  area: string;
  plain_area?: string;
  status: string;
  basis?: string;
  observation: string;
  plain_observation?: string;
  guidance: string;
}

export interface MatchResult {
  person1: {
    name: string;
    moon_sign: string;
    nakshatra: string;
    ascendant: string;
    manglik: string;
    current_dasha: string;
  };
  person2: {
    name: string;
    moon_sign: string;
    nakshatra: string;
    ascendant: string;
    manglik: string;
    current_dasha: string;
  };
  total_points: number;
  max_points: number;
  percentage: number;
  verdict: string;
  summary: string;
  indicator?: {
    rating: string;
    color: string;
    graha_maitri_reasoning: string;
    chart_reasoning: string;
    plain_graha_maitri_reasoning?: string;
    plain_chart_reasoning?: string;
    basis?: string;
  };
  manglik_compatibility: {
    compatible: boolean;
    summary: string;
  };
  kootas: Array<{
    name: string;
    area: string;
    obtained: number;
    max: number;
    detail: string;
  }>;
  predictions: {
    personality: string;
    career: string;
    marriage: string;
    health: string;
    finance: string;
    dasha_insights: string;
  };
  remedies: {
    couple_remedies: string[];
    couple_mantra: CoupleMantra;
    person1_remedy: PartnerRemedy;
    person2_remedy: PartnerRemedy;
  };
  married_path_observations?: MarriedPathObservation[];
  history_id?: number;
}

export interface MatchHistoryItem {
  id: number;
  person1_name: string;
  person2_name: string;
  total_points: number;
  verdict: string;
  rating: string;
  result: MatchResult;
  created_at: string;
}
