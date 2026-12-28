"""Offline-first city geocoding and timezone lookup using geonamescache + timezonefinder."""

from __future__ import annotations

import unicodedata
import geonamescache
from timezonefinder import TimezoneFinder
import httpx

_gc = geonamescache.GeonamesCache()
_cities = _gc.get_cities()
_countries = _gc.get_countries()
_tf = TimezoneFinder()

# Common historical/alternate city name aliases -> canonical GeoNames name
CITY_ALIASES = {
    "bangalore": "bengaluru",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
    "trivandrum": "thiruvananthapuram",
    "poona": "pune",
    "cochin": "kochi",
    "baroda": "vadodara",
    "benares": "varanasi",
    "banaras": "varanasi",
    "cawnpore": "kanpur",
    "gurgaon": "gurugram",
    "allahabad": "prayagraj",
    "mysore": "mysuru",
    "mangalore": "mangaluru",
    "pondicherry": "puducherry",
    "calicut": "kozhikode",
    "simla": "shimla",
    "gauhati": "guwahati",
    "baroda": "vadodara",
    "vizag": "visakhapatnam",
    "waltair": "visakhapatnam",
    "quilon": "kollam",
    "trichur": "thrissur",
    "alleppey": "alappuzha",
    "belgaum": "belagavi",
    "hubli": "hubballi",
    "gulbarga": "kalaburagi",
}


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower().strip()


def _format_city(c: dict) -> dict:
    country_code = c.get("countrycode", "")
    country_name = _countries.get(country_code, {}).get("name", country_code)
    lat = float(c["latitude"])
    lon = float(c["longitude"])
    tz = c.get("timezone") or _tf.timezone_at(lat=lat, lng=lon) or "UTC"
    return {
        "name": c["name"],
        "display_name": f"{c['name']}, {country_name}",
        "country": country_name,
        "latitude": round(lat, 4),
        "longitude": round(lon, 4),
        "timezone": tz,
        "population": c.get("population", 0),
    }


async def search_cities(query: str, limit: int = 10) -> list[dict]:
    """Search cities from offline GeoNames cache (including alternate names & aliases), with Nominatim fallback."""
    q = _normalize(query)
    if len(q) < 2:
        return []

    # Expand alias if user typed a common alternate name (e.g. "Bangalore" -> "Bengaluru")
    queries = [q]
    for alias, canonical in CITY_ALIASES.items():
        if alias.startswith(q) or q in alias:
            if canonical not in queries:
                queries.append(canonical)

    prefix_matches = []
    substring_matches = []
    seen_ids = set()

    for cid, c in _cities.items():
        name_norm = _normalize(c["name"])
        alt_names = [_normalize(a) for a in c.get("alternatenames", [])]
        all_names = [name_norm] + alt_names

        matched_prefix = any(any(n.startswith(qv) for n in all_names) for qv in queries)
        matched_sub = not matched_prefix and any(any(qv in n for n in all_names) for qv in queries)

        if matched_prefix and cid not in seen_ids:
            seen_ids.add(cid)
            prefix_matches.append(c)
        elif matched_sub and cid not in seen_ids:
            seen_ids.add(cid)
            substring_matches.append(c)

    prefix_matches.sort(key=lambda x: x.get("population", 0), reverse=True)
    substring_matches.sort(key=lambda x: x.get("population", 0), reverse=True)

    combined = (prefix_matches + substring_matches)[:limit]
    if combined:
        return [_format_city(c) for c in combined]

    # Fallback to OpenStreetMap Nominatim for smaller towns
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": query, "format": "json", "limit": limit},
                headers={"User-Agent": "KundliStudio/1.0"},
            )
            if resp.status_code == 200:
                results = []
                for item in resp.json():
                    lat = float(item["lat"])
                    lon = float(item["lon"])
                    tz = _tf.timezone_at(lat=lat, lng=lon) or "UTC"
                    results.append({
                        "name": item.get("name") or item["display_name"].split(",")[0],
                        "display_name": item["display_name"],
                        "country": "",
                        "latitude": round(lat, 4),
                        "longitude": round(lon, 4),
                        "timezone": tz,
                        "population": 0,
                    })
                return results
    except Exception:
        pass

    return []


def resolve_timezone(latitude: float, longitude: float) -> str:
    """Resolve IANA timezone string from coordinates."""
    return _tf.timezone_at(lat=latitude, lng=longitude) or "UTC"
