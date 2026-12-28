"""Ashtakoota (36-point) Vedic Kundli Matchmaking & Compatibility Engine."""

from __future__ import annotations

from .constants import NAKSHATRAS, PLANET_FRIENDS, SIGN_VARNA, SIGN_VASHYA, SIGNS, VARNA_RANK

# Yoni compatibility matrix (0..13 index -> animal group)
# Animals: Horse, Elephant, Sheep, Serpent, Dog, Cat, Rat, Cow, Buffalo, Tiger, Deer, Monkey, Mongoose, Lion
YONI_ENEMIES = {
    ("Horse", "Buffalo"), ("Buffalo", "Horse"),
    ("Elephant", "Lion"), ("Lion", "Elephant"),
    ("Sheep", "Monkey"), ("Monkey", "Sheep"),
    ("Serpent", "Mongoose"), ("Mongoose", "Serpent"),
    ("Dog", "Deer"), ("Deer", "Dog"),
    ("Cat", "Rat"), ("Rat", "Cat"),
    ("Cow", "Tiger"), ("Tiger", "Cow"),
}

YONI_FRIENDS = {
    ("Horse", "Horse"), ("Elephant", "Elephant"), ("Sheep", "Sheep"),
    ("Serpent", "Serpent"), ("Dog", "Dog"), ("Cat", "Cat"),
    ("Rat", "Rat"), ("Cow", "Cow"), ("Buffalo", "Buffalo"),
    ("Tiger", "Tiger"), ("Deer", "Deer"), ("Monkey", "Monkey"),
    ("Mongoose", "Mongoose"), ("Lion", "Lion"),
}


def _varna_score(boy_sign: int, girl_sign: int) -> tuple[float, str]:
    b_varna = SIGN_VARNA[boy_sign]
    g_varna = SIGN_VARNA[girl_sign]
    score = 1.0 if VARNA_RANK[b_varna] >= VARNA_RANK[g_varna] else 0.0
    return score, f"Groom: {b_varna}, Bride: {g_varna}"


def _vashya_score(boy_sign: int, girl_sign: int) -> tuple[float, str]:
    bv = SIGN_VASHYA[boy_sign]
    gv = SIGN_VASHYA[girl_sign]
    if bv == gv:
        score = 2.0
    elif {bv, gv} in ({"Manava", "Chatushpada"}, {"Manava", "Jalachara"}, {"Chatushpada", "Jalachara"}):
        score = 1.0
    elif "Vanachara" in (bv, gv) or "Keeta" in (bv, gv):
        score = 0.5
    else:
        score = 1.0
    return score, f"Groom: {bv}, Bride: {gv}"


def _tara_score(boy_nak: int, girl_nak: int) -> tuple[float, str]:
    # Count from girl's nakshatra to boy's and vice-versa (mod 9)
    t1 = ((boy_nak - girl_nak) % 27) % 9 + 1
    t2 = ((girl_nak - boy_nak) % 27) % 9 + 1
    inauspicious = {3, 5, 7}
    bad1 = t1 in inauspicious
    bad2 = t2 in inauspicious
    if not bad1 and not bad2:
        score = 3.0
    elif not bad1 or not bad2:
        score = 1.5
    else:
        score = 0.0
    return score, f"Tara counts: {t1} & {t2}"


def _yoni_score(boy_nak: int, girl_nak: int) -> tuple[float, str]:
    by = NAKSHATRAS[boy_nak]["yoni"]
    gy = NAKSHATRAS[girl_nak]["yoni"]
    if by == gy:
        score = 4.0
    elif (by, gy) in YONI_ENEMIES:
        score = 0.0
    elif {by, gy} & {"Dog", "Cat", "Rat"} and {by, gy} & {"Tiger", "Lion"}:
        score = 1.0
    else:
        score = 2.5
    return score, f"Groom: {by}, Bride: {gy}"


def _graha_maitri_score(boy_sign: int, girl_sign: int) -> tuple[float, str]:
    bl = SIGNS[boy_sign]["lord"]
    gl = SIGNS[girl_sign]["lord"]
    if bl == gl:
        return 5.0, f"Same Moon Lord ({bl})"

    b_friends = PLANET_FRIENDS[bl]["friends"]
    b_neutral = PLANET_FRIENDS[bl]["neutral"]
    g_friends = PLANET_FRIENDS[gl]["friends"]
    g_neutral = PLANET_FRIENDS[gl]["neutral"]

    if gl in b_friends and bl in g_friends:
        score = 5.0
    elif (gl in b_friends and bl in g_neutral) or (bl in g_friends and gl in b_neutral):
        score = 4.0
    elif gl in b_neutral and bl in g_neutral:
        score = 3.0
    elif (gl in b_friends and bl not in g_friends) or (bl in g_friends and gl not in b_friends):
        score = 1.0
    elif (gl in b_neutral) or (bl in g_neutral):
        score = 0.5
    else:
        score = 0.0
    return score, f"Groom Lord: {bl}, Bride Lord: {gl}"


def _gana_score(boy_nak: int, girl_nak: int) -> tuple[float, str]:
    bg = NAKSHATRAS[boy_nak]["gan"]
    gg = NAKSHATRAS[girl_nak]["gan"]
    if bg == gg:
        score = 6.0
    elif {bg, gg} == {"Deva", "Manushya"}:
        score = 5.5 if gg == "Manushya" else 5.0
    elif (bg == "Rakshasa" and gg == "Deva") or (bg == "Deva" and gg == "Rakshasa"):
        score = 1.0
    else:
        score = 0.0
    return score, f"Groom: {bg}, Bride: {gg}"


def _bhakoot_score(boy_sign: int, girl_sign: int) -> tuple[float, str]:
    diff1 = ((boy_sign - girl_sign) % 12) + 1
    diff2 = ((girl_sign - boy_sign) % 12) + 1
    pair = {diff1, diff2}
    # Inauspicious Bhakoot pairs: 2-12, 5-9, 6-8
    if pair in ({2, 12}, {5, 9}, {6, 8}):
        # Check Bhakoot cancellation: same sign lord or mutual friends
        bl = SIGNS[boy_sign]["lord"]
        gl = SIGNS[girl_sign]["lord"]
        if bl == gl or (gl in PLANET_FRIENDS[bl]["friends"] and bl in PLANET_FRIENDS[gl]["friends"]):
            return 7.0, f"{diff1}-{diff2} Bhakoot (Cancelled by friendly lords)"
        return 0.0, f"{diff1}-{diff2} Bhakoot Dosha"
    return 7.0, f"Harmonious ({diff1}-{diff2} axis)"


def _nadi_score(boy_nak: int, girl_nak: int, boy_sign: int, girl_sign: int) -> tuple[float, str]:
    bn = NAKSHATRAS[boy_nak]["nadi"]
    gn = NAKSHATRAS[girl_nak]["nadi"]
    if bn != gn:
        return 8.0, f"Groom: {bn}, Bride: {gn} (Compatible)"
    # Nadi exception: same Moon sign but different Nakshatra, or same Nakshatra but different sign
    if (boy_sign == girl_sign and boy_nak != girl_nak) or (boy_nak == girl_nak and boy_sign != girl_sign):
        return 8.0, f"Both {bn} (Exception applies: different Rashi/Nakshatra)"
    return 0.0, f"Both {bn} (Nadi Dosha)"


def _generate_match_predictions(
    p1: dict,
    p2: dict,
    kootas: list[dict],
    manglik_compat: dict,
    total: float,
) -> dict:
    """Generate relationship, life, and Dasha-based future period insights for a matched pair."""
    k_map = {k["name"]: k for k in kootas}
    b1, b2 = p1["basic_details"], p2["basic_details"]
    a1, a2 = p1["avakahada"], p2["avakahada"]
    d1, d2 = p1["dasha"], p2["dasha"]

    p1_planets = {pl["name"]: pl for pl in p1["planets"]}
    p2_planets = {pl["name"]: pl for pl in p2["planets"]}

    # Personality
    gana_score = k_map["Gana"]["obtained"]
    maitri_score = k_map["Graha Maitri"]["obtained"]
    personality = (
        f"{p1['meta']['name']} ({b1['ascendant']} Lagna, {b1['moon_sign']} Moon, {a1['gan']} Gana) and "
        f"{p2['meta']['name']} ({b2['ascendant']} Lagna, {b2['moon_sign']} Moon, {a2['gan']} Gana) "
        f"score {maitri_score}/5 in Graha Maitri and {gana_score}/6 in Gana. "
        + (
            "Their mental wavelengths and core temperaments align naturally, making day-to-day communication smooth."
            if maitri_score >= 4 and gana_score >= 5
            else "They bring contrasting emotional styles—mutual patience and open communication will turn differences into strengths."
        )
    )

    # Career
    career = (
        f"{p1['meta']['name']}'s career is anchored by {b1['ascendant_lord']} and Saturn in house {p1_planets['Saturn']['house']}, "
        f"while {p2['meta']['name']} is guided by {b2['ascendant_lord']} and Saturn in house {p2_planets['Saturn']['house']}. "
        + (
            "Together they form a practical, growth-oriented team capable of supporting each other's long-term professional ambitions."
            if total >= 22
            else "Clear division of responsibilities and respecting each other's work rhythms will help both thrive professionally."
        )
    )

    # Marriage
    yoni_score = k_map["Yoni"]["obtained"]
    vashya_score = k_map["Vashya"]["obtained"]
    marriage = (
        f"Yoni compatibility is {yoni_score}/4 and Vashya is {vashya_score}/2. {manglik_compat['summary']} "
        f"With {p1['meta']['name']}'s Venus in {p1_planets['Venus']['sign_name']} and "
        f"{p2['meta']['name']}'s Venus in {p2_planets['Venus']['sign_name']}, "
        + (
            "the bond shows strong affection, mutual attraction, and lasting domestic harmony."
            if total >= 24 and manglik_compat["compatible"]
            else "intentional quality time and mutual respect will strengthen marital bonding over time."
        )
    )

    # Health
    nadi_score = k_map["Nadi"]["obtained"]
    tara_score = k_map["Tara"]["obtained"]
    health = (
        f"Nadi score is {nadi_score}/8 ({k_map['Nadi']['detail']}) and Tara score is {tara_score}/3. "
        + (
            "Strong Nadi compatibility supports physical vitality, balanced constitutional energy, and family well-being."
            if nadi_score >= 8
            else "Because Nadi Dosha is indicated, prioritizing preventive healthcare, balanced lifestyle habits, and astrological remedies is recommended."
        )
    )

    # Finance
    bhakoot_score = k_map["Bhakoot"]["obtained"]
    finance = (
        f"Bhakoot compatibility is {bhakoot_score}/7 ({k_map['Bhakoot']['detail']}). "
        f"Jupiter sits in house {p1_planets['Jupiter']['house']} for {p1['meta']['name']} and house {p2_planets['Jupiter']['house']} for {p2['meta']['name']}. "
        + (
            "This indicates steady financial growth, shared prosperity, and sound joint asset building after marriage."
            if bhakoot_score >= 7
            else "Since Bhakoot is low, maintaining transparent budgeting and avoiding impulsive joint financial risks is advised."
        )
    )

    # Dasha-based future period insights
    md1, ad1 = d1["current_mahadasha"], d1["current_antardasha"]
    md2, ad2 = d2["current_mahadasha"], d2["current_antardasha"]
    benefics = {"Jupiter", "Venus", "Moon", "Mercury"}
    both_benefic = md1 in benefics and md2 in benefics
    same_md = md1 == md2

    dasha_insights = (
        f"{p1['meta']['name']} is currently in {md1} Mahadasha / {ad1} Antardasha, while "
        f"{p2['meta']['name']} is in {md2} Mahadasha / {ad2} Antardasha. "
        + (
            "Both partners are running benefic Mahadashas simultaneously—an auspicious window for marriage, home expansion, and shared milestones."
            if both_benefic
            else "One or both partners are in a karmic/transformative Dasha (Saturn, Rahu, Ketu, or Mars), emphasizing patience, discipline, and steady mutual support over the coming years."
        )
        + (
            f" Note: Both sharing {md1} Mahadasha creates a synchronized life rhythm."
            if same_md
            else " Watch Dasha transition (Dasha Sandhi) dates closely when either partner shifts Mahadasha."
        )
    )

    return {
        "personality": personality,
        "career": career,
        "marriage": marriage,
        "health": health,
        "finance": finance,
        "dasha_insights": dasha_insights,
    }


def _generate_match_remedies(
    p1: dict,
    p2: dict,
    kootas: list[dict],
    manglik_compat: dict,
) -> dict:
    """Generate targeted compatibility remedies for Doshas and partner Lagna lords."""
    k_map = {k["name"]: k for k in kootas}
    couple_remedies: list[str] = []

    if not manglik_compat["compatible"]:
        couple_remedies.append(
            "Manglik Mismatch: Perform Kumbh Vivah / Mangal Shanti Puja before marriage, and recite Hanuman Chalisa on Tuesdays."
        )
    if k_map["Nadi"]["obtained"] == 0:
        couple_remedies.append(
            "Nadi Dosha Remedy: Perform Nadi Nivaran Puja, donate grains/gold (Swarna Daan) to needy families, and chant Mahamrityunjaya Mantra."
        )
    if k_map["Bhakoot"]["obtained"] == 0:
        couple_remedies.append(
            "Bhakoot Dosha Remedy: Worship Lord Shiva and Goddess Parvati together on Mondays, and practice transparent financial planning."
        )
    if k_map["Gana"]["obtained"] <= 1:
        couple_remedies.append(
            "Gana Mismatch: Offer prayers to Lord Ganesha on Wednesdays to harmonize temperament and reduce ego friction."
        )
    if k_map["Tara"]["obtained"] < 1.5:
        couple_remedies.append(
            "Tara Dosha Remedy: Donate white clothes or rice on Fridays/Mondays and observe mindfulness during key life transitions."
        )

    if not couple_remedies:
        couple_remedies.append(
            "Your chart shows strong natural compatibility. Light a diya together on Thursdays or Fridays and offer gratitude for continued harmony."
        )

    if k_map["Nadi"]["obtained"] == 0:
        couple_mantra = {
            "title": "Mahamrityunjaya Mantra (For Nadi & Health Harmony)",
            "mantra": "Om Tryambakam Yajamahe Sugandhim Pushtivardhanam, Urvarukamiva Bandhanan Mrityor Mukshiya Maamritat",
            "mantra_devanagari": "ॐ त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम् । उर्वारुकमिव बन्धनान् मृत्योर्मुक्षीय माऽमृतात् ॥",
            "mantra_phonetic": "Ohm • Tryam-ba-kam • Ya-jaa-ma-he • Su-gan-dhim • Push-ti-var-dha-nam • Ur-vaa-ru-ka-mi-va • Ban-dha-naan • Mrit-yor • Muk-shee-ya • Maam-ri-taat",
            "mantra_meaning": "Full Mahamrityunjaya prayer to Lord Shiva for health, longevity, and vitality for both partners.",
        }
    elif not manglik_compat["compatible"]:
        couple_mantra = {
            "title": "Mangal Shanti Mantra (For Mangal Balance)",
            "mantra": "Om Kram Krim Kraum Sah Bhaumaya Namah",
            "mantra_devanagari": "ॐ क्रां क्रीं क्रौं सः भौमाय नमः",
            "mantra_phonetic": "Ohm • Kraam • Kreem • Kraum • Sah • Bhau-maa-ya • Na-ma-ha",
            "mantra_meaning": "Harmonizes Mars energy for peaceful partnership and mutual patience.",
        }
    else:
        couple_mantra = {
            "title": "Ganesha Harmony Mantra (For Auspicious Beginnings)",
            "mantra": "Om Gam Ganapataye Namah",
            "mantra_devanagari": "ॐ गं गणपतये नमः",
            "mantra_phonetic": "Ohm • Gum • Ga-na-pa-ta-ye • Na-ma-ha",
            "mantra_meaning": "Invokes Lord Ganesha to remove obstacles and bless the union with wisdom.",
        }

    return {
        "couple_remedies": couple_remedies,
        "couple_mantra": couple_mantra,
        "person1_remedy": {
            "name": p1["meta"]["name"],
            **p1["predictions"]["remedies"],
        },
        "person2_remedy": {
            "name": p2["meta"]["name"],
            **p2["predictions"]["remedies"],
        },
    }


def _generate_married_path_observations(
    p1: dict,
    p2: dict,
    kootas: list[dict],
    manglik_compat: dict,
    total: float,
) -> list[dict]:
    """Generate deep Vedic observations on the couple's married path (7th house, D9, 2nd/12th, 5th, Moon/Mercury, Dasha)."""
    k_map = {k["name"]: k for k in kootas}
    p1_planets = {pl["name"]: pl for pl in p1["planets"]}
    p2_planets = {pl["name"]: pl for pl in p2["planets"]}
    p1_houses = {h["house"]: h for h in p1["charts"]["d1"]["houses"]}
    p2_houses = {h["house"]: h for h in p2["charts"]["d1"]["houses"]}

    n1, n2 = p1["meta"]["name"], p2["meta"]["name"]

    # 1. 7th House & 7th Lord (Core Marriage Pillar)
    h7_1, h7_2 = p1_houses[7], p2_houses[7]
    l7_1 = p1_planets[h7_1["sign_lord"]]
    l7_2 = p2_planets[h7_2["sign_lord"]]
    strong_7th = l7_1["dignity"] in ("Exalted", "Own Sign", "Friendly") and l7_2["dignity"] in ("Exalted", "Own Sign", "Friendly")
    obs_7th = {
        "area": "7th House & Partnership",
        "plain_area": "Marriage & Partnership Foundation",
        "status": "Strong" if strong_7th and manglik_compat["compatible"] else "Moderate",
        "basis": f"Groom & Bride 7th House ({h7_1['sign_name']} / {h7_2['sign_name']}), 7th Lord dignity, and Mangal Dosha check",
        "observation": (
            f"{n1}'s 7th house is {h7_1['sign_name']} (lord {l7_1['name']} in House {l7_1['house']}, {l7_1['dignity']}), "
            f"and {n2}'s 7th house is {h7_2['sign_name']} (lord {l7_2['name']} in House {l7_2['house']}, {l7_2['dignity']}). "
            f"{manglik_compat['summary']}"
        ),
        "plain_observation": (
            f"Both partners show {'a strong, supportive' if strong_7th else 'a workable, growth-oriented'} foundation for marriage. "
            f"{manglik_compat['summary']}"
        ),
        "guidance": "Build marriage on mutual respect for each other's independent roles and clear shared commitments.",
    }

    # 2. Navamsa (D9) & Venus/Jupiter Alignment (Post-Marriage Evolution)
    v1, v2 = p1_planets["Venus"], p2_planets["Venus"]
    j1, j2 = p1_planets["Jupiter"], p2_planets["Jupiter"]
    obs_d9 = {
        "area": "Navamsa (D9) & Marital Longevity",
        "plain_area": "Long-Term Marriage Growth",
        "status": "Harmonious" if total >= 22 else "Needs Care",
        "basis": f"Navamsa (D9) Venus & 7th Lord positions, Jupiter placement, and {total}/36 Ashtakoota score",
        "observation": (
            f"In Navamsa (D9), {n1}'s Venus is in {v1['navamsa_sign_name']} and 7th lord {l7_1['name']} in {l7_1['navamsa_sign_name']}; "
            f"{n2}'s Venus is in {v2['navamsa_sign_name']} and 7th lord {l7_2['name']} in {l7_2['navamsa_sign_name']}. "
            f"Jupiter (grace & wisdom) sits in House {j1['house']} for {n1} and House {j2['house']} for {n2}."
        ),
        "plain_observation": (
            f"Over the years, the bond {'naturally deepens into lasting companionship and mutual support' if total >= 22 else 'grows stronger through conscious effort, patience, and shared goals'}."
        ),
        "guidance": "Navamsa reflects how the marriage deepens after the first 2–3 years; shared spiritual or ethical values anchor longevity.",
    }

    # 3. Family Life, Speech & Intimacy (2nd & 12th Houses + Yoni)
    h2_1, h2_2 = p1_houses[2], p2_houses[2]
    yoni_pts = k_map["Yoni"]["obtained"]
    bhakoot_pts = k_map["Bhakoot"]["obtained"]
    obs_family = {
        "area": "Family Life & Intimacy (2nd / 12th House)",
        "plain_area": "Home Life & Closeness",
        "status": "Favorable" if yoni_pts >= 2.5 and bhakoot_pts >= 7 else "Mindful",
        "basis": f"2nd House signs ({h2_1['sign_name']} / {h2_2['sign_name']}), Yoni Koota ({yoni_pts}/4), and Bhakoot ({bhakoot_pts}/7)",
        "observation": (
            f"2nd house of family harmony falls in {h2_1['sign_name']} for {n1} and {h2_2['sign_name']} for {n2}. "
            f"Yoni compatibility is {yoni_pts}/4 ({k_map['Yoni']['detail']}) and Bhakoot is {bhakoot_pts}/7."
        ),
        "plain_observation": (
            f"Physical affection and closeness score {yoni_pts}/4, and family harmony scores {bhakoot_pts}/7. "
            + ("Home life feels warm and affectionate." if yoni_pts >= 2.5 and bhakoot_pts >= 7 else "Open communication about family expectations will keep home life peaceful.")
        ),
        "guidance": "Kind speech within extended family and prioritizing private quality time together keep domestic peace strong.",
    }

    # 4. Progeny, Joy & Shared Future (5th House & Nadi)
    nadi_pts = k_map["Nadi"]["obtained"]
    h5_1, h5_2 = p1_houses[5], p2_houses[5]
    obs_progeny = {
        "area": "Children, Joy & Constitutional Health (5th House & Nadi)",
        "plain_area": "Family Health & Children",
        "status": "Auspicious" if nadi_pts >= 8 else "Remedy Advised",
        "basis": f"5th House signs ({h5_1['sign_name']} / {h5_2['sign_name']}) and Nadi Koota ({nadi_pts}/8)",
        "observation": (
            f"5th house of children and joy is {h5_1['sign_name']} for {n1} and {h5_2['sign_name']} for {n2}. "
            f"Nadi Koota scores {nadi_pts}/8 ({k_map['Nadi']['detail']})."
        ),
        "plain_observation": (
            f"Health and energy balance between both partners scores {nadi_pts}/8. "
            + ("This is very supportive for family well-being and children." if nadi_pts >= 8 else "Traditional remedies and mindful health habits are recommended.")
        ),
        "guidance": (
            "Strong Nadi & 5th house alignment supports healthy family growth."
            if nadi_pts >= 8
            else "Observe Nadi remedies and proactive health planning together."
        ),
    }

    # 5. Communication & Conflict Resolution (Moon & Mercury)
    m1, m2 = p1_planets["Mercury"], p2_planets["Mercury"]
    maitri_pts = k_map["Graha Maitri"]["obtained"]
    gana_pts = k_map["Gana"]["obtained"]
    obs_comm = {
        "area": "Emotional Bond & Conflict Resolution",
        "plain_area": "Communication & Handling Disagreements",
        "status": "Aligned" if maitri_pts >= 4 else "Complementary",
        "basis": f"Graha Maitri ({maitri_pts}/5), Gana Koota ({gana_pts}/6), and Mercury houses (H{m1['house']} / H{m2['house']})",
        "observation": (
            f"Graha Maitri scores {maitri_pts}/5 and Gana {gana_pts}/6. "
            f"{n1}'s Mercury is in House {m1['house']} ({m1['sign_name']}) while {n2}'s Mercury is in House {m2['house']} ({m2['sign_name']}), "
            f"shaping how both express feelings and resolve disagreements."
        ),
        "plain_observation": (
            f"Mental wavelength scores {maitri_pts}/5 and temperament scores {gana_pts}/6. "
            + ("You naturally understand each other's point of view." if maitri_pts >= 4 else "You think differently, which brings balance when you listen patiently.")
        ),
        "guidance": "Pause before reacting during heated moments; listen to understand rather than to win an argument.",
    }

    # 6. Married Path Timeline & Sade Sati / Dasha Check
    ss1 = p1["doshas"]["sade_sati"]
    ss2 = p2["doshas"]["sade_sati"]
    d1, d2 = p1["dasha"], p2["dasha"]
    ss_note = (
        f"Sade Sati is active for {n1} ({ss1['phase']})" if ss1["active"] else f"{n1} is outside Sade Sati"
    ) + " and " + (
        f"active for {n2} ({ss2['phase']})" if ss2["active"] else f"{n2} is outside Sade Sati"
    )
    obs_timeline = {
        "area": "Married Path Timeline (Dashas & Transits)",
        "plain_area": "Current & Upcoming Life Phase",
        "status": "Steady" if not (ss1["active"] and ss2["active"]) else "Patience Needed",
        "basis": f"Active Vimshottari Dashas ({d1['current_mahadasha']} & {d2['current_mahadasha']}) and current Saturn Sade Sati transit",
        "observation": (
            f"Currently {n1} runs {d1['current_mahadasha']}/{d1['current_antardasha']} and {n2} runs {d2['current_mahadasha']}/{d2['current_antardasha']}. "
            f"{ss_note}."
        ),
        "plain_observation": (
            f"Right now, {n1} and {n2} are in {'a steady, supportive life phase for building together' if not (ss1['active'] and ss2['active']) else 'a testing phase that rewards patience and teamwork'}."
        ),
        "guidance": "During Saturn transits or Mahadasha shifts, lean on teamwork, financial discipline, and shared routines.",
    }

    return [obs_7th, obs_d9, obs_family, obs_progeny, obs_comm, obs_timeline]


def match_kundlis(person1_kundli: dict, person2_kundli: dict) -> dict:
    """Compare two calculated Kundlis using Ashtakoota Gun Milan and Manglik compatibility."""
    p1_moon = next(p for p in person1_kundli["planets"] if p["name"] == "Moon")
    p2_moon = next(p for p in person2_kundli["planets"] if p["name"] == "Moon")

    b_sign, b_nak = p1_moon["sign_id"], p1_moon["nakshatra_id"]
    g_sign, g_nak = p2_moon["sign_id"], p2_moon["nakshatra_id"]

    varna, varna_note = _varna_score(b_sign, g_sign)
    vashya, vashya_note = _vashya_score(b_sign, g_sign)
    tara, tara_note = _tara_score(b_nak, g_nak)
    yoni, yoni_note = _yoni_score(b_nak, g_nak)
    maitri, maitri_note = _graha_maitri_score(b_sign, g_sign)
    gana, gana_note = _gana_score(b_nak, g_nak)
    bhakoot, bhakoot_note = _bhakoot_score(b_sign, g_sign)
    nadi, nadi_note = _nadi_score(b_nak, g_nak, b_sign, g_sign)

    kootas = [
        {"name": "Varna", "area": "Spiritual & Ego", "obtained": varna, "max": 1.0, "detail": varna_note},
        {"name": "Vashya", "area": "Mutual Attraction", "obtained": vashya, "max": 2.0, "detail": vashya_note},
        {"name": "Tara", "area": "Destiny & Longevity", "obtained": tara, "max": 3.0, "detail": tara_note},
        {"name": "Yoni", "area": "Intimacy & Nature", "obtained": yoni, "max": 4.0, "detail": yoni_note},
        {"name": "Graha Maitri", "area": "Mental Compatibility", "obtained": maitri, "max": 5.0, "detail": maitri_note},
        {"name": "Gana", "area": "Temperament", "obtained": gana, "max": 6.0, "detail": gana_note},
        {"name": "Bhakoot", "area": "Family & Prosperity", "obtained": bhakoot, "max": 7.0, "detail": bhakoot_note},
        {"name": "Nadi", "area": "Health & Progeny", "obtained": nadi, "max": 8.0, "detail": nadi_note},
    ]

    total = round(sum(k["obtained"] for k in kootas), 1)

    # Manglik compatibility
    m1 = person1_kundli["doshas"]["mangal_dosha"]["present"]
    m2 = person2_kundli["doshas"]["mangal_dosha"]["present"]
    if m1 and m2:
        manglik_compat = {"compatible": True, "summary": "Both partners have Mangal Dosha — mutually balanced."}
    elif not m1 and not m2:
        manglik_compat = {"compatible": True, "summary": "Neither partner has Mangal Dosha — fully compatible."}
    else:
        one_cancelled = (
            person1_kundli["doshas"]["mangal_dosha"]["status"] == "Mild / Cancelled"
            or person2_kundli["doshas"]["mangal_dosha"]["status"] == "Mild / Cancelled"
        )
        if one_cancelled:
            manglik_compat = {"compatible": True, "summary": "One partner has mild/cancelled Mangal Dosha — manageable with minor remedies."}
        else:
            manglik_compat = {"compatible": False, "summary": "Mangal Dosha mismatch (one partner is Manglik, the other is not). Consult an astrologer for remedies."}

    if total >= 28 and manglik_compat["compatible"]:
        rating = "Excellent"
        rating_color = "emerald"
        verdict = "Excellent Match"
        summary = "Exceptional Ashtakoota harmony across temperament, emotional bonding, and family prosperity."
    elif total >= 22 or (total >= 28 and not manglik_compat["compatible"]):
        rating = "Good"
        rating_color = "sky"
        verdict = "Good Match"
        summary = "Strong overall compatibility with healthy mental and emotional alignment."
    elif total >= 18:
        rating = "OK"
        rating_color = "amber"
        verdict = "OK Match"
        summary = "Meets the traditional 18-point threshold; review specific Kootas, Graha Maitri, and Manglik status."
    else:
        rating = "Caution"
        rating_color = "rose"
        verdict = "Challenging Match"
        summary = "Score is below 18/36. Careful evaluation of Navamsa (D9), Graha Maitri, and remedies is advised."

    # Detailed Chart & Graha Maitri reasoning
    b_lord = SIGNS[b_sign]["lord"]
    g_lord = SIGNS[g_sign]["lord"]
    if b_lord == g_lord:
        gm_rel = f"Both partners share {b_lord} as their Moon sign lord, creating effortless mental resonance ({maitri}/5)."
        plain_gm = f"You share a very similar way of thinking and feeling, making day-to-day understanding natural ({maitri}/5)."
    elif g_lord in PLANET_FRIENDS[b_lord]["friends"] and b_lord in PLANET_FRIENDS[g_lord]["friends"]:
        gm_rel = f"{b_lord} (Groom's Moon lord) and {g_lord} (Bride's Moon lord) are mutual friends, giving strong mental harmony and understanding ({maitri}/5)."
        plain_gm = f"Your mindsets and emotional styles naturally get along like good friends, supporting easy communication ({maitri}/5)."
    elif g_lord in PLANET_FRIENDS[b_lord]["friends"] or b_lord in PLANET_FRIENDS[g_lord]["friends"]:
        gm_rel = f"{b_lord} and {g_lord} have one-sided friendliness, offering supportive communication with minor adjustments ({maitri}/5)."
        plain_gm = f"Your mindsets are mostly supportive of each other, with only small differences in how you express feelings ({maitri}/5)."
    elif g_lord in PLANET_FRIENDS[b_lord]["neutral"] and b_lord in PLANET_FRIENDS[g_lord]["neutral"]:
        gm_rel = f"{b_lord} and {g_lord} are mutually neutral, indicating balanced day-to-day rapport ({maitri}/5)."
        plain_gm = f"You have a calm, balanced mental rapport without major friction ({maitri}/5)."
    else:
        gm_rel = f"{b_lord} and {g_lord} carry contrasting planetary natures ({maitri}/5), so conscious patience in communication is important."
        plain_gm = f"You approach life and emotions differently ({maitri}/5), so patient listening will be important."

    p1_asc = person1_kundli["basic_details"]["ascendant"]
    p2_asc = person2_kundli["basic_details"]["ascendant"]
    p1_h7_lord = person1_kundli["charts"]["d1"]["houses"][6]["sign_lord"]
    p2_h7_lord = person2_kundli["charts"]["d1"]["houses"][6]["sign_lord"]
    chart_reasoning = (
        f"Rated {rating} with {total}/36 Ashtakoota points ({round((total / 36.0) * 100, 1)}%). "
        f"Groom has {p1_asc} Lagna (7th lord {p1_h7_lord}) and Bride has {p2_asc} Lagna (7th lord {p2_h7_lord}). "
        f"Nadi scored {nadi}/8 and Bhakoot {bhakoot}/7. {manglik_compat['summary']}"
    )
    plain_chart_reasoning = (
        f"Overall match is rated {rating} ({total}/36 points, {round((total / 36.0) * 100, 1)}%). "
        f"Family prosperity scores {bhakoot}/7 and health/energy harmony scores {nadi}/8. {manglik_compat['summary']}"
    )

    indicator = {
        "rating": rating,
        "color": rating_color,
        "graha_maitri_reasoning": gm_rel,
        "chart_reasoning": chart_reasoning,
        "plain_graha_maitri_reasoning": plain_gm,
        "plain_chart_reasoning": plain_chart_reasoning,
        "basis": (
            f"36-point Ashtakoota Gun Milan ({total}/36), Moon-lord Graha Maitri ({b_lord} & {g_lord}: {maitri}/5), "
            f"Lagna & 7th-house lords ({p1_asc}/{p1_h7_lord} & {p2_asc}/{p2_h7_lord}), and Mangal Dosha rules."
        ),
    }

    predictions = _generate_match_predictions(person1_kundli, person2_kundli, kootas, manglik_compat, total)
    remedies = _generate_match_remedies(person1_kundli, person2_kundli, kootas, manglik_compat)
    married_path_observations = _generate_married_path_observations(person1_kundli, person2_kundli, kootas, manglik_compat, total)

    return {
        "person1": {
            "name": person1_kundli["meta"]["name"],
            "moon_sign": person1_kundli["basic_details"]["moon_sign"],
            "nakshatra": person1_kundli["basic_details"]["nakshatra"],
            "ascendant": person1_kundli["basic_details"]["ascendant"],
            "manglik": person1_kundli["doshas"]["mangal_dosha"]["status"],
            "current_dasha": f"{person1_kundli['dasha']['current_mahadasha']} / {person1_kundli['dasha']['current_antardasha']}",
        },
        "person2": {
            "name": person2_kundli["meta"]["name"],
            "moon_sign": person2_kundli["basic_details"]["moon_sign"],
            "nakshatra": person2_kundli["basic_details"]["nakshatra"],
            "ascendant": person2_kundli["basic_details"]["ascendant"],
            "manglik": person2_kundli["doshas"]["mangal_dosha"]["status"],
            "current_dasha": f"{person2_kundli['dasha']['current_mahadasha']} / {person2_kundli['dasha']['current_antardasha']}",
        },
        "total_points": total,
        "max_points": 36.0,
        "percentage": round((total / 36.0) * 100, 1),
        "verdict": verdict,
        "summary": summary,
        "indicator": indicator,
        "manglik_compatibility": manglik_compat,
        "kootas": kootas,
        "predictions": predictions,
        "remedies": remedies,
        "married_path_observations": married_path_observations,
    }
