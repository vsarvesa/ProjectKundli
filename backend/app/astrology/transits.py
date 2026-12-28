"""Live Gochar (Transits), Today's Daily Panchang, and Auspicious Muhurat Suggestions."""

from __future__ import annotations

from datetime import datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo
import astronomy

from .constants import KARANAS, NAKSHATRAS, PANCHANG_YOGAS, SIGNS, TITHIS

GOCHAR_BODIES = {
    "Jupiter": astronomy.Body.Jupiter,
    "Saturn": astronomy.Body.Saturn,
    "Moon": astronomy.Body.Moon,
    "Sun": astronomy.Body.Sun,
    "Mars": astronomy.Body.Mars,
    "Mercury": astronomy.Body.Mercury,
    "Venus": astronomy.Body.Venus,
}

# Classical Gochar favorable houses from natal Moon
FAVORABLE_FROM_MOON = {
    "Sun": {3, 6, 10, 11},
    "Moon": {1, 3, 6, 7, 10, 11},
    "Mars": {3, 6, 11},
    "Mercury": {2, 4, 6, 8, 10, 11},
    "Jupiter": {2, 5, 7, 9, 11},
    "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12},
    "Saturn": {3, 6, 11},
    "Rahu": {3, 6, 11},
    "Ketu": {3, 6, 11},
}

HOUSE_ACTIVATION = {
    1: "personal vitality, confidence, and self-direction",
    2: "finances, savings, speech, and family matters",
    3: "courage, communication, short travel, and new skills",
    4: "home, mother, property, and emotional peace",
    5: "creativity, romance, children, and learning",
    6: "work routine, health, service, and overcoming competition",
    7: "marriage, partnerships, and public dealings",
    8: "transformation, research, and shared finances",
    9: "luck, mentors, higher wisdom, and long journeys",
    10: "career momentum, authority, and reputation",
    11: "income gains, networks, and goal fulfillment",
    12: "rest, spiritual reflection, expenses, and foreign ties",
}


def _norm(deg: float) -> float:
    return deg % 360.0


def _lahiri(t: astronomy.Time) -> float:
    return 23.85325 + (50.290966 / 3600.0) * (t.tt / 365.25)


def _trop_lon(body: astronomy.Body, t: astronomy.Time) -> float:
    if body == astronomy.Body.Moon:
        return _norm(astronomy.EclipticGeoMoon(t).lon)
    return _norm(astronomy.Ecliptic(astronomy.GeoVector(body, t, True)).elon)


def _rahu_trop(t: astronomy.Time) -> float:
    T = t.tt / 36525.0
    return _norm(125.04452 - 1934.136261 * T + 0.0020708 * (T ** 2) + (T ** 3) / 450000.0)


def calculate_live_transits_and_panchang(
    lagna_sign: int,
    moon_sign: int,
    tz_name: str,
) -> dict:
    """Compute today's Panchang and Gochar transits relative to natal Moon and Lagna."""
    now_utc = datetime.now(dt_timezone.utc)
    try:
        local_now = now_utc.astimezone(ZoneInfo(tz_name))
    except Exception:
        local_now = now_utc

    t = astronomy.Time.Make(
        now_utc.year, now_utc.month, now_utc.day,
        now_utc.hour, now_utc.minute, now_utc.second,
    )
    ayan = _lahiri(t)

    lons: dict[str, float] = {}
    for name, body in GOCHAR_BODIES.items():
        lons[name] = _norm(_trop_lon(body, t) - ayan)
    lons["Rahu"] = _norm(_rahu_trop(t) - ayan)
    lons["Ketu"] = _norm(lons["Rahu"] + 180.0)

    # Today's Live Panchang
    sun_lon = lons["Sun"]
    moon_lon = lons["Moon"]
    diff = _norm(moon_lon - sun_lon)
    tithi_idx = int(diff // 12.0)
    paksha = "Shukla Paksha" if tithi_idx < 15 else "Krishna Paksha"
    nak_idx = int(moon_lon // (360.0 / 27.0))
    yoga_idx = int(_norm(moon_lon + sun_lon) // (360.0 / 27.0))
    karana_idx = int(diff // 6.0) % 7
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    daily_panchang = {
        "date": local_now.strftime("%Y-%m-%d"),
        "vara": weekdays[local_now.weekday()],
        "tithi": f"{TITHIS[tithi_idx]} ({paksha})",
        "nakshatra": NAKSHATRAS[nak_idx]["name"],
        "nakshatra_lord": NAKSHATRAS[nak_idx]["lord"],
        "yoga": PANCHANG_YOGAS[yoga_idx],
        "karana": KARANAS[karana_idx],
        "moon_sign": SIGNS[int(moon_lon // 30)]["name"],
    }

    order = ["Jupiter", "Saturn", "Rahu", "Ketu", "Moon", "Sun", "Mars", "Mercury", "Venus"]
    transits = []
    for p_name in order:
        lon = lons[p_name]
        s_id = int(lon // 30)
        deg = round(lon % 30, 2)
        p_nak = NAKSHATRAS[int(lon // (360.0 / 27.0))]["name"]
        h_from_moon = ((s_id - moon_sign) % 12) + 1
        h_from_lagna = ((s_id - lagna_sign) % 12) + 1
        is_fav = h_from_moon in FAVORABLE_FROM_MOON[p_name]
        status = "Favorable" if is_fav else "Mindful"

        transits.append({
            "planet": p_name,
            "is_key_transit": p_name in ("Jupiter", "Saturn", "Rahu", "Ketu", "Moon"),
            "sign_name": SIGNS[s_id]["name"],
            "degree": deg,
            "nakshatra": p_nak,
            "house_from_moon": h_from_moon,
            "house_from_lagna": h_from_lagna,
            "status": status,
            "astro_effect": (
                f"{p_name} transits {SIGNS[s_id]['name']} ({deg}°), activating House {h_from_moon} from Moon "
                f"and House {h_from_lagna} from Lagna—focusing on {HOUSE_ACTIVATION[h_from_lagna]}."
            ),
            "plain_effect": (
                f"{p_name}'s current movement highlights {HOUSE_ACTIVATION[h_from_lagna]}. "
                + ("This is a supportive window for steady progress." if is_fav else "Take a patient, measured approach in this area.")
            ),
        })

    return {
        "daily_panchang": daily_panchang,
        "transits": transits,
    }


def calculate_muhurat_suggestions(
    lagna_sign: int,
    moon_sign: int,
    nak_idx: int,
    planets_by_name: dict[str, dict],
    dasha_info: dict,
) -> list[dict]:
    """Generate personalized auspicious Muhurat guidelines for Marriage, Business, and Housewarming."""
    lagna_lord = SIGNS[lagna_sign]["lord"]
    day_map = {
        "Sun": "Sunday",
        "Moon": "Monday",
        "Mars": "Tuesday",
        "Mercury": "Wednesday",
        "Jupiter": "Thursday",
        "Venus": "Friday",
        "Saturn": "Saturday",
    }
    lagna_day = day_map.get(lagna_lord, "Thursday")
    cur_md = dasha_info["current_mahadasha"]
    jup_house = planets_by_name["Jupiter"]["house"]
    ven_house = planets_by_name["Venus"]["house"]

    return [
        {
            "occasion": "Marriage (Vivaha Muhurat)",
            "favorable_days": sorted({lagna_day, "Thursday", "Friday", "Monday"}),
            "auspicious_nakshatras": ["Rohini", "Mrigashira", "Uttara Phalguni", "Hasta", "Swati", "Anuradha", "Uttara Ashadha", "Revati"],
            "auspicious_tithis": ["Dwitiya", "Tritiya", "Panchami", "Saptami", "Dashami", "Ekadashi", "Trayodashi"],
            "avoid": "Amavasya, Chaturthi, Navami, Chaturdashi, and Rahu Kaal",
            "guidance": (
                f"With Jupiter in House {jup_house} and Venus in House {ven_house}, Thursday and Friday mornings "
                f"during Shukla Paksha (waxing Moon) are especially supportive for marriage ceremonies."
            ),
            "basis": f"{SIGNS[lagna_sign]['name']} Lagna ({lagna_day}), {NAKSHATRAS[nak_idx]['name']} Birth Star, Jupiter (H{jup_house}), and Venus (H{ven_house}).",
        },
        {
            "occasion": "New Business & Ventures (Vyapar Muhurat)",
            "favorable_days": sorted({lagna_day, "Wednesday", "Thursday", "Friday"}),
            "auspicious_nakshatras": ["Ashwini", "Rohini", "Pushya", "Hasta", "Chitra", "Swati", "Shravana", "Dhanishta", "Revati"],
            "auspicious_tithis": ["Pratipada (Shukla)", "Dwitiya", "Tritiya", "Panchami", "Saptami", "Dashami", "Ekadashi"],
            "avoid": "Rikta Tithis (4, 9, 14), Amavasya, and Tuesday/Saturday late afternoons",
            "guidance": (
                f"Running {cur_md} Mahadasha, launch contracts or new ventures on {lagna_day} or Wednesday "
                f"during Abhijit Muhurat (midday) when Moon is waxing."
            ),
            "basis": f"Lagna Lord {lagna_lord} ({lagna_day}), Mercury/Jupiter alignment, and active {cur_md} Mahadasha.",
        },
        {
            "occasion": "Housewarming (Griha Pravesh Muhurat)",
            "favorable_days": sorted({lagna_day, "Monday", "Wednesday", "Thursday", "Friday"}),
            "auspicious_nakshatras": ["Rohini", "Mrigashira", "Uttara Phalguni", "Chitra", "Anuradha", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"],
            "auspicious_tithis": ["Dwitiya", "Tritiya", "Panchami", "Saptami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi"],
            "avoid": "Amavasya, Pitru Paksha, and Tuesday/Saturday unless specifically prescribed",
            "guidance": (
                f"For {SIGNS[moon_sign]['name']} Moon, Shukla Paksha mornings under fixed/gentle Nakshatras (Rohini, Anuradha, Uttara Phalguni) "
                f"bring lasting domestic peace."
            ),
            "basis": f"4th House of Home, {SIGNS[moon_sign]['name']} Moon Sign, and {SIGNS[lagna_sign]['name']} Lagna.",
        },
    ]
