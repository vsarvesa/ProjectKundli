"""Core Vedic Astrology (Kundli) calculation engine using Astronomy Engine (Lahiri Ayanamsa)."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo
import astronomy

from .constants import (
    DASHA_SEQUENCE,
    DASHA_YEARS,
    KARANAS,
    NAKSHATRAS,
    PANCHANG_YOGAS,
    PLANET_FRIENDS,
    PLANET_META,
    SIGN_REMEDIES,
    SIGN_VARNA,
    SIGN_VASHYA,
    SIGNS,
    TITHIS,
)
from .predictions import LAGNA_PROFILES, NAKSHATRA_STAR_TRAITS, build_detailed_predictions
from .numerology import calculate_numerology
from .transits import calculate_live_transits_and_panchang, calculate_muhurat_suggestions

PLANET_BODIES = {
    "Sun": astronomy.Body.Sun,
    "Moon": astronomy.Body.Moon,
    "Mars": astronomy.Body.Mars,
    "Mercury": astronomy.Body.Mercury,
    "Jupiter": astronomy.Body.Jupiter,
    "Venus": astronomy.Body.Venus,
    "Saturn": astronomy.Body.Saturn,
}


def _norm_deg(deg: float) -> float:
    return deg % 360.0


def _deg_to_dms(deg: float) -> str:
    d = int(deg)
    m_float = (deg - d) * 60.0
    m = int(m_float)
    s = int(round((m_float - m) * 60.0))
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{d:02d}° {m:02d}' {s:02d}\""


def _lahiri_ayanamsa(t: astronomy.Time) -> float:
    """Calculate Lahiri (Chitrapaksha) Ayanamsa in degrees for an astronomy.Time."""
    # t.tt is days since J2000.0 (2000-01-01 12:00 TT)
    years_since_j2000 = t.tt / 365.25
    # Lahiri ayanamsa at J2000.0 = 23° 51' 11.7" = 23.85325 deg
    # Precession rate ~ 50.290966 arcsec/year
    return 23.85325 + (50.290966 / 3600.0) * years_since_j2000


def _tropical_lon(body: astronomy.Body, t: astronomy.Time) -> float:
    """Get geocentric tropical ecliptic longitude (0..360) for Sun, Moon, or planets."""
    if body == astronomy.Body.Moon:
        return _norm_deg(astronomy.EclipticGeoMoon(t).lon)
    vec = astronomy.GeoVector(body, t, True)
    ecl = astronomy.Ecliptic(vec)
    return _norm_deg(ecl.elon)


def _rahu_tropical_lon(t: astronomy.Time) -> float:
    """Mean Lunar Ascending Node (Rahu) tropical longitude using Meeus Ch. 47."""
    T = t.tt / 36525.0
    omega = 125.04452 - 1934.136261 * T + 0.0020708 * (T ** 2) + (T ** 3) / 450000.0
    return _norm_deg(omega)


def _calculate_lagna_sidereal(t: astronomy.Time, lat: float, lon: float, ayanamsa: float) -> float:
    """Calculate Sidereal Ascendant (Lagna) longitude in degrees."""
    gast_hours = astronomy.SiderealTime(t)
    lst_deg = _norm_deg(gast_hours * 15.0 + lon)
    lst_rad = math.radians(lst_deg)
    lat_rad = math.radians(lat)
    T = t.tt / 36525.0
    eps_deg = 23.4392911 - 0.013004167 * T - 0.0000001639 * (T ** 2) + 0.0000005036 * (T ** 3)
    eps_rad = math.radians(eps_deg)

    y = math.cos(lst_rad)
    x = -(math.sin(lst_rad) * math.cos(eps_rad) + math.tan(lat_rad) * math.sin(eps_rad))
    asc_trop = _norm_deg(math.degrees(math.atan2(y, x)))
    return _norm_deg(asc_trop - ayanamsa)


def _get_dignity(planet: str, sign_id: int) -> str:
    meta = PLANET_META[planet]
    if meta["exalted"] == sign_id:
        return "Exalted"
    if meta["debilitated"] == sign_id:
        return "Debilitated"
    if sign_id in meta["own"]:
        return "Own Sign"
    sign_lord = SIGNS[sign_id]["lord"]
    if sign_lord == planet:
        return "Own Sign"
    rels = PLANET_FRIENDS.get(planet, {})
    if sign_lord in rels.get("friends", []):
        return "Friendly"
    if sign_lord in rels.get("enemies", []):
        return "Enemy"
    return "Neutral"


def _navamsa_sign(lon: float) -> int:
    """Calculate D9 (Navamsa) sign index (0-11) from sidereal longitude."""
    sign_id = int(lon // 30)
    deg_in_sign = lon % 30
    pada_in_sign = int(deg_in_sign // (30.0 / 9.0))
    start_map = {0: 0, 1: 9, 2: 6, 3: 3}
    return (start_map[sign_id % 4] + pada_in_sign) % 12


def _dashamsha_sign(lon: float) -> int:
    """Calculate D10 (Dashamsha) sign index (0-11) from sidereal longitude."""
    sign_id = int(lon // 30)
    deg_in_sign = lon % 30
    part = int(deg_in_sign // 3.0)
    if sign_id % 2 == 0:
        return (sign_id + part) % 12
    return (sign_id + 8 + part) % 12


def _to_astro_time(dob: str, tob: str, tz_name: str) -> tuple[astronomy.Time, datetime, datetime]:
    """Convert local date (YYYY-MM-DD) & time (HH:MM[:SS]) + IANA timezone to astronomy.Time."""
    time_parts = tob.strip().split(":")
    hh = int(time_parts[0])
    mm = int(time_parts[1])
    ss = int(time_parts[2]) if len(time_parts) > 2 else 0

    year, month, day = map(int, dob.strip().split("-"))
    tz = ZoneInfo(tz_name)
    local_dt = datetime(year, month, day, hh, mm, ss, tzinfo=tz)
    utc_dt = local_dt.astimezone(dt_timezone.utc)
    astro_t = astronomy.Time.Make(utc_dt.year, utc_dt.month, utc_dt.day, utc_dt.hour, utc_dt.minute, utc_dt.second)
    return astro_t, local_dt, utc_dt


def _calculate_vimshottari_dasha(
    moon_lon: float,
    birth_utc: datetime,
    planets_by_name: dict[str, dict] | None = None,
) -> dict:
    """Compute Vimshottari Mahadasha, Antardasha, and Pratyantardasha timelines with personalized themes."""
    nak_span = 360.0 / 27.0
    nak_idx = int(moon_lon // nak_span)
    deg_in_nak = moon_lon - (nak_idx * nak_span)
    frac_elapsed = deg_in_nak / nak_span
    frac_remaining = 1.0 - frac_elapsed

    nak_lord = NAKSHATRAS[nak_idx]["lord"]
    seq_lords = [d[0] for d in DASHA_SEQUENCE]
    start_idx = seq_lords.index(nak_lord)

    total_years_first = DASHA_YEARS[nak_lord]
    elapsed_days_first = frac_elapsed * total_years_first * 365.2425
    cursor = birth_utc - timedelta(days=elapsed_days_first)
    now_utc = datetime.now(dt_timezone.utc)

    dasha_themes = {
        "Sun": "authority, career visibility, leadership, vitality, and recognition",
        "Moon": "emotional fulfillment, home, mother, travel, and public connection",
        "Mars": "courage, property, technical drive, initiative, and decisive action",
        "Mercury": "education, business, communication, analytical skill, and networking",
        "Jupiter": "wisdom, expansion, marriage, children, higher learning, and prosperity",
        "Venus": "relationships, comforts, artistic pursuits, luxury, and harmony",
        "Saturn": "discipline, long-term career building, responsibility, and steady rewards",
        "Rahu": "ambition, unconventional paths, foreign connections, and rapid shifts",
        "Ketu": "spiritual insight, research, detachment from clutter, and inner clarity",
    }

    house_domains = {
        1: "self-identity, physical vitality, and personal direction",
        2: "accumulated wealth, family values, and speech",
        3: "courage, communication, siblings, and self-initiated effort",
        4: "home, inner peace, mother, and property/vehicles",
        5: "creativity, intellect, romance, and speculative wisdom",
        6: "daily discipline, service, health, and overcoming obstacles",
        7: "marriage, partnerships, contracts, and public dealings",
        8: "deep transformation, research, shared finances, and inner resilience",
        9: "dharma, higher wisdom, mentors, fortune, and long journeys",
        10: "career authority, public reputation, and karma in the world",
        11: "financial gains, influential networks, and fulfillment of aspirations",
        12: "spiritual retreat, foreign connections, letting go, and quiet reflection",
    }

    pd_actions = {
        "Sun": "Rise early, offer water to the morning Sun, honor commitments with integrity, and lead without ego.",
        "Moon": "Prioritize restful sleep, stay hydrated, nurture your mother or family, and keep emotional reactions calm.",
        "Mars": "Channel restless energy into structured exercise and decisive work; avoid harsh speech or impulsive conflict.",
        "Mercury": "Read, organize finances, communicate clearly in writing, and verify details before signing agreements.",
        "Jupiter": "Seek wise counsel, study uplifting knowledge, practice generosity on Thursdays, and uphold ethical choices.",
        "Venus": "Cultivate grace in relationships, keep your surroundings clean and harmonious, and appreciate art or music.",
        "Saturn": "Honor patience, serve elders or workers humbly, finish overdue duties, and avoid shortcuts.",
        "Rahu": "Stay grounded in facts, avoid get-rich-quick temptations, and direct innovation toward a clear, ethical goal.",
        "Ketu": "Spend 10–15 minutes daily in silent meditation or journaling; release what no longer serves your growth.",
    }

    mahadashas = []
    current_md = None
    current_ad = None
    current_pd = None

    for i in range(9):
        lord, years = DASHA_SEQUENCE[(start_idx + i) % 9]
        md_start = cursor
        md_end = md_start + timedelta(days=years * 365.2425)
        cursor = md_end

        ad_start_idx = seq_lords.index(lord)
        ad_cursor = md_start
        antardashas = []
        for j in range(9):
            ad_lord, ad_years = DASHA_SEQUENCE[(ad_start_idx + j) % 9]
            ad_days = (years * ad_years / 120.0) * 365.2425
            ad_end = ad_cursor + timedelta(days=ad_days)
            is_ad_current = ad_cursor <= now_utc < ad_end

            # Pratyantardashas (3rd level) within this Antardasha
            pd_start_idx = seq_lords.index(ad_lord)
            pd_cursor = ad_cursor
            pratyantardashas = []
            for k in range(9):
                pd_lord, pd_years = DASHA_SEQUENCE[(pd_start_idx + k) % 9]
                pd_days = ad_days * (pd_years / 120.0)
                pd_end = pd_cursor + timedelta(days=pd_days)
                is_pd_current = pd_cursor <= now_utc < pd_end
                pd_house = None
                pd_sign = None
                pd_dignity = None
                pd_synergy = "Neutral"
                pd_prediction = f"Short-term focus on {dasha_themes.get(pd_lord, 'daily growth')}."
                if planets_by_name and pd_lord in planets_by_name:
                    pp = planets_by_name[pd_lord]
                    pd_house = pp["house"]
                    pd_sign = pp["sign_name"]
                    pd_dignity = pp["dignity"]
                    domain = house_domains.get(pd_house, "life growth")

                    # Check planetary friendship with Antardasha lord
                    if pd_lord == ad_lord:
                        pd_synergy = "Amplified (Same Lord)"
                        syn_note = f"As {pd_lord} echoes the Antardasha lord, its themes intensify noticeably."
                    elif ad_lord in PLANET_FRIENDS.get(pd_lord, {}).get("friends", []):
                        pd_synergy = "Harmonious"
                        syn_note = f"{pd_lord} works in friendly harmony with {ad_lord}, easing progress."
                    elif ad_lord in PLANET_FRIENDS.get(pd_lord, {}).get("enemies", []):
                        pd_synergy = "Growth Through Effort"
                        syn_note = f"{pd_lord} and {ad_lord} carry contrasting energies—patience and conscious balance are key."
                    else:
                        pd_synergy = "Balanced"
                        syn_note = f"{pd_lord} blends steadily with {ad_lord} Antardasha."

                    state_flags = []
                    if pp.get("retrograde") and pd_lord not in ("Rahu", "Ketu"):
                        state_flags.append("retrograde (calling for inward review)")
                    if pp.get("combust"):
                        state_flags.append("combust (requiring humility and patience)")
                    flag_note = f" Being {' and '.join(state_flags)}, deliberate reflection pays off." if state_flags else ""

                    pd_prediction = (
                        f"Under {lord} Mahadasha and {ad_lord} Antardasha, {pd_lord} activates House {pd_house} "
                        f"({pd_sign}, {pd_dignity})—governing {domain}. Expect {dasha_themes.get(pd_lord, 'steady developments')}. "
                        f"{syn_note}{flag_note}"
                    )

                pd_remedy = SIGN_REMEDIES.get(pd_lord, SIGN_REMEDIES["Jupiter"])
                pd_plain = (
                    f"This short phase highlights {dasha_themes.get(pd_lord, 'daily growth')} "
                    f"and brings focus to {house_domains.get(pd_house, 'personal development') if pd_house else 'personal growth'}."
                )
                pd_obj = {
                    "lord": pd_lord,
                    "start": pd_cursor.strftime("%Y-%m-%d"),
                    "end": pd_end.strftime("%Y-%m-%d"),
                    "is_current": is_pd_current,
                    "house": pd_house,
                    "sign_name": pd_sign,
                    "dignity": pd_dignity,
                    "synergy": pd_synergy,
                    "prediction": pd_prediction,
                    "plain_prediction": pd_plain,
                    "what_to_do": pd_actions.get(pd_lord, "Stay mindful, disciplined, and grateful."),
                    "mantra": pd_remedy["mantra"],
                    "mantra_devanagari": pd_remedy["mantra_devanagari"],
                    "mantra_phonetic": pd_remedy["mantra_phonetic"],
                    "mantra_meaning": pd_remedy["mantra_meaning"],
                }
                if is_pd_current:
                    current_pd = pd_obj
                pratyantardashas.append(pd_obj)
                pd_cursor = pd_end

            ad_obj = {
                "lord": ad_lord,
                "start": ad_cursor.strftime("%Y-%m-%d"),
                "end": ad_end.strftime("%Y-%m-%d"),
                "is_current": is_ad_current,
                "pratyantardashas": pratyantardashas,
            }
            if is_ad_current:
                current_ad = ad_obj
            antardashas.append(ad_obj)
            ad_cursor = ad_end

        is_md_current = md_start <= now_utc < md_end
        planet_ctx = ""
        md_house = None
        md_sign = None
        md_dignity = None
        if planets_by_name and lord in planets_by_name:
            p = planets_by_name[lord]
            md_house = p["house"]
            md_sign = p["sign_name"]
            md_dignity = p["dignity"]
            planet_ctx = f"In your chart, {lord} sits in House {md_house} ({md_sign}, {md_dignity}). "

        md_obj = {
            "lord": lord,
            "years": years,
            "start": max(md_start, birth_utc).strftime("%Y-%m-%d") if i == 0 else md_start.strftime("%Y-%m-%d"),
            "end": md_end.strftime("%Y-%m-%d"),
            "is_current": is_md_current,
            "house": md_house,
            "sign_name": md_sign,
            "dignity": md_dignity,
            "prediction": f"{planet_ctx}This {years}-year period emphasizes {dasha_themes.get(lord, 'personal growth')}.",
            "plain_prediction": f"A {years}-year life chapter focused on {dasha_themes.get(lord, 'personal growth')}.",
            "antardashas": antardashas,
        }
        if is_md_current:
            current_md = md_obj
        mahadashas.append(md_obj)

    return {
        "balance_at_birth": f"{nak_lord} ({round(frac_remaining * total_years_first, 2)} yrs remaining)",
        "current_mahadasha": current_md["lord"] if current_md else mahadashas[0]["lord"],
        "current_antardasha": current_ad["lord"] if current_ad else mahadashas[0]["antardashas"][0]["lord"],
        "current_pratyantardasha": current_pd["lord"] if current_pd else mahadashas[0]["antardashas"][0]["pratyantardashas"][0]["lord"],
        "mahadashas": mahadashas,
    }


def _build_chart_houses(lagna_sign: int, planet_sign_map: dict[str, list[str]]) -> list[dict]:
    """Build 12 houses (Rashi-based) with planets placed in each house."""
    houses = []
    for h in range(1, 13):
        sign_id = (lagna_sign + h - 1) % 12
        houses.append({
            "house": h,
            "sign_id": sign_id,
            "sign_name": SIGNS[sign_id]["name"],
            "sign_sanskrit": SIGNS[sign_id]["sanskrit"],
            "sign_lord": SIGNS[sign_id]["lord"],
            "planets": planet_sign_map.get(sign_id, []),
        })
    return houses


def _analyze_doshas_and_yogas(
    lagna_sign: int,
    moon_sign: int,
    venus_sign: int,
    planets_by_name: dict[str, dict],
    current_saturn_sign: int,
) -> tuple[dict, list[dict]]:
    """Detect Mangal Dosha, Kaal Sarp Dosha, Sade Sati, and major Vedic Yogas."""
    mars_house = planets_by_name["Mars"]["house"]
    mars_sign = planets_by_name["Mars"]["sign_id"]
    mars_house_from_moon = ((mars_sign - moon_sign) % 12) + 1

    manglik_houses = {1, 2, 4, 7, 8, 12}
    is_manglik_lagna = mars_house in manglik_houses
    is_manglik_moon = mars_house_from_moon in manglik_houses
    is_manglik = is_manglik_lagna or is_manglik_moon

    cancellations = []
    if is_manglik:
        if mars_sign in (0, 7, 9):
            cancellations.append("Mars is in its own or exalted sign")
        jup_house = planets_by_name["Jupiter"]["house"]
        if jup_house in (1, 4, 7, 10) or ((mars_house - jup_house) % 12) in (0, 4, 6, 8):
            cancellations.append("Jupiter aspects or occupies Kendra/aspects Mars")
        if mars_house == 2 and mars_sign in (2, 5):
            cancellations.append("Mars in 2nd house in Gemini/Virgo")

    mangal_status = "None"
    if is_manglik:
        if cancellations:
            mangal_status = "Mild / Cancelled"
        elif is_manglik_lagna and is_manglik_moon:
            mangal_status = "High (Anshik/Purna)"
        else:
            mangal_status = "Present"

    rahu_lon = planets_by_name["Rahu"]["longitude"]
    ketu_lon = planets_by_name["Ketu"]["longitude"]
    seven_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    side_a = all(((planets_by_name[p]["longitude"] - rahu_lon) % 360) < 180 for p in seven_planets)
    side_b = all(((planets_by_name[p]["longitude"] - ketu_lon) % 360) < 180 for p in seven_planets)
    has_kaal_sarp = side_a or side_b

    sat_rel = (current_saturn_sign - moon_sign) % 12
    if sat_rel == 11:
        sade_sati = {"active": True, "phase": "Rising (1st Phase - 12th from Moon)", "advice": "Focus on patience, budgeting, and spiritual grounding."}
    elif sat_rel == 0:
        sade_sati = {"active": True, "phase": "Peak (2nd Phase - Over Natal Moon)", "advice": "Stay disciplined, avoid impulsive decisions, and prioritize mental calm."}
    elif sat_rel == 1:
        sade_sati = {"active": True, "phase": "Setting (3rd Phase - 2nd from Moon)", "advice": "Gradual relief; steady efforts bring long-term stability."}
    else:
        sade_sati = {"active": False, "phase": "Not Active", "advice": "Saturn is not transiting your Sade Sati houses currently."}

    doshas = {
        "mangal_dosha": {
            "present": is_manglik,
            "status": mangal_status,
            "mars_house_lagna": mars_house,
            "mars_house_moon": mars_house_from_moon,
            "cancellations": cancellations,
            "description": (
                f"Mars is in house {mars_house} from Lagna and house {mars_house_from_moon} from Moon. "
                + ("Cancellation factors reduce its intensity." if cancellations else "Standard Manglik compatibility check recommended for marriage.")
            ) if is_manglik else "Mars is well-placed; no Mangal Dosha detected.",
        },
        "kaal_sarp_dosha": {
            "present": has_kaal_sarp,
            "description": (
                "All seven classical planets fall between the Rahu-Ketu axis, indicating intense karmic focus and sudden turning points."
                if has_kaal_sarp else "Planets are distributed across both sides of the Rahu-Ketu axis; no Kaal Sarp Dosha."
            ),
        },
        "sade_sati": sade_sati,
    }

    yogas = []
    jup_house = planets_by_name["Jupiter"]["house"]
    moon_house = planets_by_name["Moon"]["house"]
    sun_house = planets_by_name["Sun"]["house"]
    merc_house = planets_by_name["Mercury"]["house"]

    if ((jup_house - moon_house) % 12) in (0, 3, 6, 9):
        yogas.append({
            "name": "Gajakesari Yoga",
            "category": "Prosperity & Wisdom",
            "description": "Jupiter is in a Kendra from Moon, conferring intelligence, respect, leadership, and lasting reputation.",
        })

    if sun_house == merc_house:
        yogas.append({
            "name": "Budhaditya Yoga",
            "category": "Intellect & Career",
            "description": "Sun and Mercury conjoin, sharpening analytical ability, communication, and administrative skill.",
        })

    mahapurusha_map = [
        ("Mars", "Ruchaka Yoga", "Courage, physical vitality, command, and executive leadership."),
        ("Mercury", "Bhadra Yoga", "Sharp intellect, business acumen, eloquence, and adaptability."),
        ("Jupiter", "Hamsa Yoga", "Wisdom, ethical strength, spiritual grace, and respected counsel."),
        ("Venus", "Malavya Yoga", "Artistic refinement, luxury, charm, and harmonious relationships."),
        ("Saturn", "Shasha Yoga", "Perseverance, organizational mastery, authority, and enduring success."),
    ]
    for p_name, y_name, y_desc in mahapurusha_map:
        p = planets_by_name[p_name]
        if p["house"] in (1, 4, 7, 10) and p["dignity"] in ("Own Sign", "Exalted"):
            yogas.append({"name": y_name, "category": "Pancha Mahapurusha", "description": y_desc})

    if moon_house == mars_house:
        yogas.append({
            "name": "Chandra-Mangal Yoga",
            "category": "Wealth & Drive",
            "description": "Moon and Mars conjoin, supporting financial ambition, determination, and self-made enterprise.",
        })

    kendra_lords = {SIGNS[(lagna_sign + h - 1) % 12]["lord"] for h in (1, 4, 7, 10)}
    trikona_lords = {SIGNS[(lagna_sign + h - 1) % 12]["lord"] for h in (1, 5, 9)}
    for kl in kendra_lords:
        for tl in trikona_lords:
            if kl != tl and planets_by_name[kl]["house"] == planets_by_name[tl]["house"]:
                yogas.append({
                    "name": f"Raj Yoga ({kl} + {tl})",
                    "category": "Success & Status",
                    "description": f"Conjunction of Kendra lord {kl} and Trikona lord {tl} in house {planets_by_name[kl]['house']} elevates status and achievements.",
                })
                break

    if not yogas:
        yogas.append({
            "name": "Balanced Planetary Distribution",
            "category": "General",
            "description": "No single extreme Yoga dominates; life progress comes steadily through personal effort and Dasha timing.",
        })

    return doshas, yogas


def _generate_predictions(
    lagna_sign: int,
    moon_sign: int,
    nak_idx: int,
    planets_by_name: dict[str, dict],
    dasha_info: dict,
    doshas: dict,
    yogas: list[dict],
) -> dict:
    """Generate structured life & future predictions based on Lagna, Moon, Planets, Yogas, and Dasha."""
    lagna_info = SIGNS[lagna_sign]
    moon_info = SIGNS[moon_sign]
    nak_info = NAKSHATRAS[nak_idx]

    lagna_lord = lagna_info["lord"]
    lagna_lord_house = planets_by_name[lagna_lord]["house"]
    tenth_sign = (lagna_sign + 9) % 12
    tenth_lord = SIGNS[tenth_sign]["lord"]
    tenth_lord_house = planets_by_name[tenth_lord]["house"]
    seventh_sign = (lagna_sign + 6) % 12
    seventh_lord = SIGNS[seventh_sign]["lord"]
    seventh_lord_house = planets_by_name[seventh_lord]["house"]
    second_lord = SIGNS[(lagna_sign + 1) % 12]["lord"]
    eleventh_lord = SIGNS[(lagna_sign + 10) % 12]["lord"]

    cur_md = dasha_info["current_mahadasha"]
    cur_ad = dasha_info["current_antardasha"]

    element_traits = {
        "Fire": "energetic, pioneering, decisive, and naturally drawn to leadership",
        "Earth": "grounded, practical, methodical, and focused on tangible results",
        "Air": "communicative, curious, analytical, and socially adaptable",
        "Water": "intuitive, empathetic, emotionally deep, and protective of loved ones",
    }

    dasha_themes = {
        "Sun": "authority, career visibility, father/mentors, self-confidence, and leadership roles",
        "Moon": "emotional fulfillment, home, travel, mother, public connection, and creative intuition",
        "Mars": "courage, property/real estate, technical drive, decisive action, and managing conflict",
        "Mercury": "education, business, communication, analytical breakthroughs, and networking",
        "Jupiter": "wisdom, expansion, marriage/children, higher learning, financial growth, and grace",
        "Venus": "relationships, comforts, artistic pursuits, luxury, partnerships, and harmony",
        "Saturn": "discipline, long-term career building, karma, responsibility, and steady rewards",
        "Rahu": "ambition, unconventional paths, foreign connections, rapid shifts, and innovation",
        "Ketu": "spiritual insight, detachment from superficiality, research, and inner clarity",
    }

    yoga_names = ", ".join(y["name"] for y in yogas[:3])
    remedy = SIGN_REMEDIES.get(lagna_lord, SIGN_REMEDIES["Jupiter"])

    return {
        "personality": (
            f"With {lagna_info['name']} ({lagna_info['sanskrit']}) Ascendant ruled by {lagna_lord}, you are "
            f"{element_traits[lagna_info['element']]}. Your Lagna lord {lagna_lord} sits in house {lagna_lord_house} "
            f"({planets_by_name[lagna_lord]['dignity']}), shaping your core life direction. Your Moon in {moon_info['name']} "
            f"and {nak_info['name']} Nakshatra (deity: {nak_info['deity']}) gives an emotional temperament marked by "
            f"{nak_info['gan']} Gana qualities."
        ),
        "career": (
            f"Your 10th house of profession falls in {SIGNS[tenth_sign]['name']}, ruled by {tenth_lord} "
            f"(placed in house {tenth_lord_house}, {planets_by_name[tenth_lord]['dignity']}). "
            f"Presence of {yoga_names} supports steady professional recognition. "
            f"Fields aligned with {tenth_lord} and {lagna_lord} bring the strongest long-term growth."
        ),
        "wealth": (
            f"Wealth houses (2nd & 11th) are governed by {second_lord} (house {planets_by_name[second_lord]['house']}) "
            f"and {eleventh_lord} (house {planets_by_name[eleventh_lord]['house']}). "
            f"Jupiter in house {planets_by_name['Jupiter']['house']} ({planets_by_name['Jupiter']['dignity']}) "
            f"guides asset accumulation and financial judgment. Steady compounding works better than speculative risks."
        ),
        "relationships": (
            f"Your 7th house of partnership is {SIGNS[seventh_sign]['name']}, ruled by {seventh_lord} in house {seventh_lord_house}. "
            f"Venus in house {planets_by_name['Venus']['house']} ({planets_by_name['Venus']['dignity']}) shapes romance and marital harmony. "
            + (
                f"Note: {doshas['mangal_dosha']['status']} Mangal Dosha is indicated—proper chart matching is advised."
                if doshas["mangal_dosha"]["present"]
                else "No Mangal Dosha is present, supporting smooth partnership dynamics."
            )
        ),
        "health": (
            f"Physical vitality is governed by Lagna lord {lagna_lord} in house {lagna_lord_house} and Moon in {moon_info['name']}. "
            f"Maintain balanced sleep and stress management, especially during challenging Saturn or Rahu transits."
        ),
        "current_dasha_forecast": (
            f"You are currently running {cur_md} Mahadasha and {cur_ad} Antardasha. "
            f"{cur_md} activates themes of {dasha_themes.get(cur_md, 'growth')}, while {cur_ad} brings focus to "
            f"{dasha_themes.get(cur_ad, 'daily developments')}. "
            + (f"Sade Sati ({doshas['sade_sati']['phase']}) is also active: {doshas['sade_sati']['advice']}" if doshas["sade_sati"]["active"] else "Saturn's transit is currently outside your Sade Sati zone.")
        ),
        "remedies": {
            "primary_gemstone": remedy["gemstone"],
            "favorable_day": remedy["day"],
            "lucky_color": remedy["color"],
            "mantra": remedy["mantra"],
            "mantra_devanagari": remedy["mantra_devanagari"],
            "mantra_phonetic": remedy["mantra_phonetic"],
            "mantra_meaning": remedy["mantra_meaning"],
            "guidance": f"Strengthening your Lagna lord {lagna_lord} through mindful routines on {remedy['day']}s supports overall balance.",
        },
    }


def _generate_daily_routine(lagna_sign: int, dasha_info: dict) -> list[dict]:
    """Generate a personalized 7-day Vedic daily guide (Monday-Sunday)."""
    lagna_lord = SIGNS[lagna_sign]["lord"]
    cur_md = dasha_info["current_mahadasha"]

    days = [
        {
            "day": "Monday",
            "planet": "Moon",
            "color": "White / Silver",
            "focus": "Emotional Calm & Family",
            "what_to_do": "Begin the week with hydration and calm breathing. Spend time with family or mother, wear light/white shades, and avoid hasty emotional decisions.",
            "practice": "Offer water or milk to a Shiva Lingam or meditate for 10 minutes on mental clarity.",
        },
        {
            "day": "Tuesday",
            "planet": "Mars",
            "color": "Red / Saffron",
            "focus": "Energy, Courage & Action",
            "what_to_do": "Tackle high-effort tasks, physical exercise, or pending technical/property work. Channel drive constructively and avoid arguments.",
            "practice": "Recite Hanuman Chalisa or practice focused strength/cardio training.",
        },
        {
            "day": "Wednesday",
            "planet": "Mercury",
            "color": "Green",
            "focus": "Intellect, Learning & Communication",
            "what_to_do": "Ideal for meetings, writing, financial planning, studying, and networking. Keep communication clear and organized.",
            "practice": "Feed green leafy vegetables to cows or donate stationery/books to students.",
        },
        {
            "day": "Thursday",
            "planet": "Jupiter",
            "color": "Yellow / Gold",
            "focus": "Wisdom, Growth & Mentorship",
            "what_to_do": "Focus on long-term planning, teaching, learning, investments, and seeking advice from mentors or elders.",
            "practice": "Wear yellow, read something uplifting, or express gratitude to your teachers.",
        },
        {
            "day": "Friday",
            "planet": "Venus",
            "color": "White / Pastel",
            "focus": "Harmony, Creativity & Relationships",
            "what_to_do": "Nurture your relationships, enjoy creative arts, organize your living space, and focus on self-care and grace.",
            "practice": "Light a ghee diya in the evening and share sweets or kindness with loved ones.",
        },
        {
            "day": "Saturday",
            "planet": "Saturn",
            "color": "Navy Blue / Black",
            "focus": "Discipline, Service & Review",
            "what_to_do": "Declutter, review weekly goals, complete overdue responsibilities, and help elders or workers with humility.",
            "practice": "Donate black sesame, mustard oil, or food to the needy; keep a steady, patient pace.",
        },
        {
            "day": "Sunday",
            "planet": "Sun",
            "color": "Orange / Gold",
            "focus": "Vitality, Purpose & Reset",
            "what_to_do": "Get morning sunlight, reflect on your personal goals, honor your father/mentors, and recharge for the week ahead.",
            "practice": "Offer water to the rising Sun (Surya Arghya) and set one clear intention for the week.",
        },
    ]

    for d in days:
        tags = []
        if d["planet"] == lagna_lord:
            tags.append("Your Lagna Lord Day")
        if d["planet"] == cur_md:
            tags.append("Active Mahadasha Day")
        d["tags"] = tags
        d["is_favorable"] = len(tags) > 0

    return days


def calculate_kundli(
    name: str,
    dob: str,
    tob: str,
    pob: str,
    latitude: float,
    longitude: float,
    timezone: str,
    gender: str = "unspecified",
) -> dict:
    """Compute complete Vedic Kundli for a birth profile."""
    astro_t, local_dt, utc_dt = _to_astro_time(dob, tob, timezone)
    astro_t_next = astro_t.AddDays(1.0 / 24.0)  # +1 hour for retrograde speed check
    ayanamsa = _lahiri_ayanamsa(astro_t)

    lagna_lon = _calculate_lagna_sidereal(astro_t, latitude, longitude, ayanamsa)
    lagna_sign = int(lagna_lon // 30)
    lagna_deg = lagna_lon % 30
    lagna_nak_idx = int(lagna_lon // (360.0 / 27.0))
    lagna_pada = int((lagna_lon % (360.0 / 27.0)) // (360.0 / 108.0)) + 1

    planets = []
    planets_by_name: dict[str, dict] = {}
    sun_lon = 0.0

    for p_name, body in PLANET_BODIES.items():
        trop = _tropical_lon(body, astro_t)
        lon = _norm_deg(trop - ayanamsa)
        trop_next = _tropical_lon(body, astro_t_next)
        lon_next = _norm_deg(trop_next - ayanamsa)
        delta = (lon_next - lon + 180.0) % 360.0 - 180.0

        if p_name == "Sun":
            sun_lon = lon

        sign_id = int(lon // 30)
        deg_in_sign = lon % 30
        nak_idx = int(lon // (360.0 / 27.0))
        pada = int((lon % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
        house = ((sign_id - lagna_sign) % 12) + 1
        is_retro = delta < 0 and p_name not in ("Sun", "Moon")
        dignity = _get_dignity(p_name, sign_id)

        combust = False
        combust_limit = PLANET_META[p_name]["combust_deg"]
        if combust_limit > 0 and p_name != "Sun":
            diff = abs(lon - sun_lon)
            diff = min(diff, 360.0 - diff)
            combust = diff < combust_limit

        p_obj = {
            "name": p_name,
            "abbr": PLANET_META[p_name]["abbr"],
            "sanskrit": PLANET_META[p_name]["sanskrit"],
            "longitude": round(lon, 4),
            "sign_id": sign_id,
            "sign_name": SIGNS[sign_id]["name"],
            "sign_sanskrit": SIGNS[sign_id]["sanskrit"],
            "degree": round(deg_in_sign, 2),
            "dms": _deg_to_dms(deg_in_sign),
            "nakshatra_id": nak_idx,
            "nakshatra": NAKSHATRAS[nak_idx]["name"],
            "nakshatra_lord": NAKSHATRAS[nak_idx]["lord"],
            "pada": pada,
            "house": house,
            "retrograde": is_retro,
            "combust": combust,
            "dignity": dignity,
            "navamsa_sign_id": _navamsa_sign(lon),
            "navamsa_sign_name": SIGNS[_navamsa_sign(lon)]["name"],
            "dashamsha_sign_id": _dashamsha_sign(lon),
            "dashamsha_sign_name": SIGNS[_dashamsha_sign(lon)]["name"],
        }
        planets.append(p_obj)
        planets_by_name[p_name] = p_obj

    # Rahu & Ketu
    rahu_lon = _norm_deg(_rahu_tropical_lon(astro_t) - ayanamsa)
    ketu_lon = _norm_deg(rahu_lon + 180.0)
    for node_name, node_lon in [("Rahu", rahu_lon), ("Ketu", ketu_lon)]:
        n_sign = int(node_lon // 30)
        n_deg = node_lon % 30
        n_nak = int(node_lon // (360.0 / 27.0))
        n_pada = int((node_lon % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
        n_obj = {
            "name": node_name,
            "abbr": PLANET_META[node_name]["abbr"],
            "sanskrit": node_name,
            "longitude": round(node_lon, 4),
            "sign_id": n_sign,
            "sign_name": SIGNS[n_sign]["name"],
            "sign_sanskrit": SIGNS[n_sign]["sanskrit"],
            "degree": round(n_deg, 2),
            "dms": _deg_to_dms(n_deg),
            "nakshatra_id": n_nak,
            "nakshatra": NAKSHATRAS[n_nak]["name"],
            "nakshatra_lord": NAKSHATRAS[n_nak]["lord"],
            "pada": n_pada,
            "house": ((n_sign - lagna_sign) % 12) + 1,
            "retrograde": True,
            "combust": False,
            "dignity": _get_dignity(node_name, n_sign),
            "navamsa_sign_id": _navamsa_sign(node_lon),
            "navamsa_sign_name": SIGNS[_navamsa_sign(node_lon)]["name"],
            "dashamsha_sign_id": _dashamsha_sign(node_lon),
            "dashamsha_sign_name": SIGNS[_dashamsha_sign(node_lon)]["name"],
        }
        planets.append(n_obj)
        planets_by_name[node_name] = n_obj

    moon_lon = planets_by_name["Moon"]["longitude"]
    moon_sign = planets_by_name["Moon"]["sign_id"]
    moon_nak_idx = planets_by_name["Moon"]["nakshatra_id"]
    venus_sign = planets_by_name["Venus"]["sign_id"]

    # Panchang elements
    diff_moon_sun = _norm_deg(moon_lon - sun_lon)
    tithi_idx = int(diff_moon_sun // 12.0)
    paksha = "Shukla Paksha" if tithi_idx < 15 else "Krishna Paksha"
    yoga_idx = int(_norm_deg(moon_lon + sun_lon) // (360.0 / 27.0))
    karana_idx = int(diff_moon_sun // 6.0) % 7
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    vara = weekdays[local_dt.weekday()]

    # Charts: map sign_id -> list of planet abbreviations
    d1_map: dict[int, list[str]] = {}
    d9_map: dict[int, list[str]] = {}
    d10_map: dict[int, list[str]] = {}
    for p in planets:
        d1_map.setdefault(p["sign_id"], []).append(p["abbr"])
        d9_map.setdefault(p["navamsa_sign_id"], []).append(p["abbr"])
        d10_map.setdefault(p["dashamsha_sign_id"], []).append(p["abbr"])

    d9_lagna = _navamsa_sign(lagna_lon)
    d10_lagna = _dashamsha_sign(lagna_lon)

    charts = {
        "d1": {"name": "Lagna Chart (D1)", "lagna_sign": lagna_sign, "houses": _build_chart_houses(lagna_sign, d1_map)},
        "moon": {"name": "Chandra Chart (Moon)", "lagna_sign": moon_sign, "houses": _build_chart_houses(moon_sign, d1_map)},
        "d9": {"name": "Navamsa Chart (D9)", "lagna_sign": d9_lagna, "houses": _build_chart_houses(d9_lagna, d9_map)},
        "d10": {"name": "Dashamsha Chart (D10)", "lagna_sign": d10_lagna, "houses": _build_chart_houses(d10_lagna, d10_map)},
    }

    now_utc = datetime.now(dt_timezone.utc)
    now_t = astronomy.Time.Make(now_utc.year, now_utc.month, now_utc.day, now_utc.hour, now_utc.minute, now_utc.second)
    sat_now_lon = _norm_deg(_tropical_lon(astronomy.Body.Saturn, now_t) - _lahiri_ayanamsa(now_t))
    current_saturn_sign = int(sat_now_lon // 30)

    dasha_info = _calculate_vimshottari_dasha(moon_lon, utc_dt, planets_by_name)
    doshas, yogas = _analyze_doshas_and_yogas(lagna_sign, moon_sign, venus_sign, planets_by_name, current_saturn_sign)
    predictions = build_detailed_predictions(lagna_sign, moon_sign, moon_nak_idx, planets_by_name, dasha_info, doshas, yogas)
    daily_routine = _generate_daily_routine(lagna_sign, dasha_info)
    numerology = calculate_numerology(name, dob)
    live_transits = calculate_live_transits_and_panchang(lagna_sign, moon_sign, timezone)
    muhurat = calculate_muhurat_suggestions(lagna_sign, moon_sign, moon_nak_idx, planets_by_name, dasha_info)

    nak_info = NAKSHATRAS[moon_nak_idx]
    lagna_prof = LAGNA_PROFILES[lagna_sign]
    star_trait = NAKSHATRA_STAR_TRAITS[nak_info["lord"]]
    gan_desc = {
        "Deva": "gentle, idealistic, and harmony-seeking",
        "Manushya": "practical, balanced, and socially grounded",
        "Rakshasa": "independent, fearless, and strong-willed",
    }.get(nak_info["gan"], "balanced")

    character_profile = {
        "headline": f"{SIGNS[lagna_sign]['element']} Energy • {nak_info['gan']} Temperament",
        "plain_description": (
            f"This person is naturally {lagna_prof['personality']}. "
            f"Beneath the surface, they are {star_trait}, with a {gan_desc} approach to people and life."
        ),
        "astro_description": (
            f"{SIGNS[lagna_sign]['name']} Lagna gives a {lagna_prof['personality']} outer nature, while "
            f"{SIGNS[moon_sign]['name']} Moon and {nak_info['name']} Nakshatra ({nak_info['gan']} Gana, ruled by {nak_info['lord']}) "
            f"make their inner mind {star_trait}."
        ),
        "traits": [
            lagna_prof["personality"].split(",")[0].strip().capitalize(),
            lagna_prof["personality"].split(",")[1].strip().capitalize() if "," in lagna_prof["personality"] else "Grounded",
            f"{nak_info['gan']} Gana ({gan_desc.split(',')[0]})",
            f"{SIGNS[lagna_sign]['element']} Element Drive",
        ],
        "basis": f"{SIGNS[lagna_sign]['name']} Ascendant (Lagna), {SIGNS[moon_sign]['name']} Moon Sign, and {nak_info['name']} Birth Star ({nak_info['gan']} Gana).",
    }

    return {
        "meta": {
            "name": name,
            "gender": gender,
            "dob": dob,
            "tob": tob,
            "pob": pob,
            "latitude": latitude,
            "longitude": longitude,
            "timezone": timezone,
            "ayanamsa": f"Lahiri ({round(ayanamsa, 4)}°)",
        },
        "basic_details": {
            "ascendant": SIGNS[lagna_sign]["name"],
            "ascendant_sanskrit": SIGNS[lagna_sign]["sanskrit"],
            "ascendant_lord": SIGNS[lagna_sign]["lord"],
            "ascendant_degree": _deg_to_dms(lagna_deg),
            "ascendant_nakshatra": f"{NAKSHATRAS[lagna_nak_idx]['name']} (Pada {lagna_pada})",
            "moon_sign": SIGNS[moon_sign]["name"],
            "moon_sign_sanskrit": SIGNS[moon_sign]["sanskrit"],
            "moon_sign_lord": SIGNS[moon_sign]["lord"],
            "sun_sign": planets_by_name["Sun"]["sign_name"],
            "nakshatra": nak_info["name"],
            "nakshatra_pada": planets_by_name["Moon"]["pada"],
            "nakshatra_lord": nak_info["lord"],
            "name_syllable": nak_info["syllables"][planets_by_name["Moon"]["pada"] - 1],
        },
        "character_profile": character_profile,
        "panchang": {
            "vara": vara,
            "tithi": f"{TITHIS[tithi_idx]} ({paksha})",
            "nakshatra": nak_info["name"],
            "yoga": PANCHANG_YOGAS[yoga_idx],
            "karana": KARANAS[karana_idx],
        },
        "avakahada": {
            "varna": SIGN_VARNA[moon_sign],
            "vashya": SIGN_VASHYA[moon_sign],
            "yoni": nak_info["yoni"],
            "gan": nak_info["gan"],
            "nadi": nak_info["nadi"],
            "tatva": SIGNS[moon_sign]["element"],
            "deity": nak_info["deity"],
        },
        "planets": planets,
        "charts": charts,
        "dasha": dasha_info,
        "doshas": doshas,
        "yogas": yogas,
        "predictions": predictions,
        "daily_routine": daily_routine,
        "numerology": numerology,
        "live_transits": live_transits,
        "muhurat": muhurat,
    }
