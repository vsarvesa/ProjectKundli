"""FastAPI entry point for the Vedic Kundli & Matchmaking application."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .astrology.kundli import calculate_kundli
from .astrology.matchmaking import match_kundlis
from .db import (
    create_profile,
    delete_match_history,
    delete_profile,
    get_profile,
    init_db,
    list_match_history,
    list_profiles,
    save_match_history,
    update_profile,
)
from .services.geocoding import resolve_timezone, search_cities

app = FastAPI(title="Kundli Studio API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


class BirthInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    gender: str = Field(default="unspecified")
    dob: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    tob: str = Field(..., pattern=r"^\d{2}:\d{2}(:\d{2})?$")
    pob: str = Field(..., min_length=1)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timezone: str | None = None


class MatchRequest(BaseModel):
    person1_id: int | None = None
    person2_id: int | None = None
    person1: BirthInput | None = None
    person2: BirthInput | None = None


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/cities")
async def get_cities(q: str = Query(..., min_length=2), limit: int = 10) -> list[dict]:
    return await search_cities(q, limit=limit)


@app.get("/api/profiles")
def api_list_profiles() -> list[dict]:
    return list_profiles()


@app.post("/api/profiles", status_code=201)
def api_create_profile(payload: BirthInput) -> dict:
    tz = payload.timezone or resolve_timezone(payload.latitude, payload.longitude)
    data = payload.model_dump()
    data["timezone"] = tz
    return create_profile(data)


@app.get("/api/profiles/{profile_id}")
def api_get_profile(profile_id: int) -> dict:
    profile = get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@app.put("/api/profiles/{profile_id}")
def api_update_profile(profile_id: int, payload: BirthInput) -> dict:
    tz = payload.timezone or resolve_timezone(payload.latitude, payload.longitude)
    data = payload.model_dump()
    data["timezone"] = tz
    updated = update_profile(profile_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Profile not found")
    return updated


@app.delete("/api/profiles/{profile_id}")
def api_delete_profile(profile_id: int) -> dict:
    if not delete_profile(profile_id):
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"deleted": True}


@app.get("/api/profiles/{profile_id}/kundli")
def api_profile_kundli(profile_id: int) -> dict:
    profile = get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return calculate_kundli(
        name=profile["name"],
        dob=profile["dob"],
        tob=profile["tob"],
        pob=profile["pob"],
        latitude=profile["latitude"],
        longitude=profile["longitude"],
        timezone=profile["timezone"],
        gender=profile["gender"],
    )


@app.post("/api/kundli/calculate")
def api_calculate_kundli(payload: BirthInput) -> dict:
    tz = payload.timezone or resolve_timezone(payload.latitude, payload.longitude)
    return calculate_kundli(
        name=payload.name,
        dob=payload.dob,
        tob=payload.tob,
        pob=payload.pob,
        latitude=payload.latitude,
        longitude=payload.longitude,
        timezone=tz,
        gender=payload.gender,
    )


@app.post("/api/match")
def api_match_kundlis(payload: MatchRequest) -> dict:
    def _resolve_kundli(pid: int | None, birth: BirthInput | None, label: str) -> dict:
        if pid is not None:
            prof = get_profile(pid)
            if not prof:
                raise HTTPException(status_code=404, detail=f"{label} profile not found")
            return calculate_kundli(
                name=prof["name"],
                dob=prof["dob"],
                tob=prof["tob"],
                pob=prof["pob"],
                latitude=prof["latitude"],
                longitude=prof["longitude"],
                timezone=prof["timezone"],
                gender=prof["gender"],
            )
        if birth is not None:
            tz = birth.timezone or resolve_timezone(birth.latitude, birth.longitude)
            return calculate_kundli(
                name=birth.name,
                dob=birth.dob,
                tob=birth.tob,
                pob=birth.pob,
                latitude=birth.latitude,
                longitude=birth.longitude,
                timezone=tz,
                gender=birth.gender,
            )
        raise HTTPException(status_code=400, detail=f"Missing {label} input")

    k1 = _resolve_kundli(payload.person1_id, payload.person1, "Person 1")
    k2 = _resolve_kundli(payload.person2_id, payload.person2, "Person 2")
    result = match_kundlis(k1, k2)
    saved = save_match_history(result)
    result["history_id"] = saved["id"]
    return result


@app.get("/api/matches")
def api_list_matches() -> list[dict]:
    return list_match_history()


@app.delete("/api/matches/{match_id}")
def api_delete_match(match_id: int) -> dict:
    if not delete_match_history(match_id):
        raise HTTPException(status_code=404, detail="Match history item not found")
    return {"deleted": True}
