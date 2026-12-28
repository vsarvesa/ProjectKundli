"""Detailed Vedic prediction engine based on Lagna, Nakshatra (Star), Houses, Yogas, and Dasha."""

from __future__ import annotations

from .constants import NAKSHATRAS, SIGN_REMEDIES, SIGNS

LAGNA_PROFILES = {
    0: {  # Aries
        "personality": "bold, action-oriented, independent, and quick to take initiative",
        "career_fields": "leadership, engineering, defense, entrepreneurship, surgery, sports, or operations",
        "finance_style": "earns through decisive action and self-started ventures; benefits from curbing impulsive spending",
        "marriage_style": "passionate and protective; thrives with a balanced, diplomatic partner (Libra 7th house)",
        "health_focus": "head, migraines, blood pressure, and managing stress/heat",
    },
    1: {  # Taurus
        "personality": "steady, grounded, artistic, and deeply loyal once committed",
        "career_fields": "finance, banking, luxury/design, real estate, agriculture, media, or hospitality",
        "finance_style": "natural wealth builder who prefers tangible assets, savings, and steady compounding",
        "marriage_style": "devoted, sensual, and stability-seeking; values emotional and material security",
        "health_focus": "throat, thyroid, neck, and avoiding rich-food lethargy",
    },
    2: {  # Gemini
        "personality": "curious, articulate, adaptable, and mentally agile",
        "career_fields": "software/IT, media, journalism, marketing, consulting, trading, or teaching",
        "finance_style": "multiple income streams suit you; focus on long-term consistency over scattered bets",
        "marriage_style": "needs intellectual rapport, humor, and open conversation in a partner",
        "health_focus": "nervous system, lungs/respiration, shoulders, and sleep hygiene",
    },
    3: {  # Cancer
        "personality": "intuitive, nurturing, emotionally perceptive, and protective of home",
        "career_fields": "healthcare, psychology, hospitality, real estate, education, marine/logistics, or HR",
        "finance_style": "cautious and security-minded; real estate and family-backed investments work well",
        "marriage_style": "deeply caring and family-oriented; seeks emotional safety and loyalty",
        "health_focus": "chest, digestion, emotional stress, and water retention",
    },
    4: {  # Leo
        "personality": "dignified, generous, confident, and naturally drawn to center stage",
        "career_fields": "management, government/administration, entertainment, politics, law, or executive roles",
        "finance_style": "generous spender; prospers through authority, reputation, and leadership positions",
        "marriage_style": "warm and proud; needs mutual respect and loyalty without ego clashes",
        "health_focus": "heart, spine, vitality, and balancing workaholism with rest",
    },
    5: {  # Virgo
        "personality": "analytical, detail-oriented, practical, and service-minded",
        "career_fields": "data/analytics, accounting, medicine, research, law, editing, or quality engineering",
        "finance_style": "methodical budgeter who excels at risk management and structured savings",
        "marriage_style": "thoughtful and supportive; benefits from avoiding over-criticism in relationships",
        "health_focus": "gut health, intestines, anxiety, and maintaining a clean daily routine",
    },
    6: {  # Libra
        "personality": "diplomatic, fair-minded, socially graceful, and aesthetically inclined",
        "career_fields": "law, diplomacy, design, PR, partnerships, luxury retail, or arbitration",
        "finance_style": "thrives through partnerships and client-facing roles; balance lifestyle spending with saving",
        "marriage_style": "relationship-centric and romantic; seeks harmony, equality, and shared beauty",
        "health_focus": "kidneys, lower back, sugar balance, and hydration",
    },
    7: {  # Scorpio
        "personality": "intense, perceptive, resilient, and strategic beneath a calm exterior",
        "career_fields": "research, cybersecurity, medicine/surgery, investigation, insurance, or occult/psychology",
        "finance_style": "strong instincts for hidden value, transformations, and long-term wealth",
        "marriage_style": "deeply loyal and intense; needs trust, honesty, and emotional depth",
        "health_focus": "reproductive health, immunity, detox, and releasing pent-up stress",
    },
    8: {  # Sagittarius
        "personality": "optimistic, philosophical, truth-seeking, and freedom-loving",
        "career_fields": "education, law, publishing, travel, international business, advisory, or spirituality",
        "finance_style": "fortunate in higher learning and ethical ventures; avoid over-optimistic speculation",
        "marriage_style": "values shared ideals, growth, and space for exploration",
        "health_focus": "hips, thighs, liver, and outdoor physical activity",
    },
    9: {  # Capricorn
        "personality": "disciplined, ambitious, pragmatic, and built for long-term mastery",
        "career_fields": "corporate leadership, engineering, architecture, government, finance, or manufacturing",
        "finance_style": "slow-and-steady wealth accumulation that peaks strongly after age 30–35",
        "marriage_style": "committed and responsible; expresses love through reliability and action",
        "health_focus": "knees, joints, bones, skin, and avoiding chronic fatigue",
    },
    10: {  # Aquarius
        "personality": "visionary, humanitarian, independent, and unconventional thinker",
        "career_fields": "technology, AI/science, social impact, aviation, large networks, or innovation",
        "finance_style": "gains through networks, tech, and original ideas; automate savings for stability",
        "marriage_style": "values friendship, intellectual equality, and personal freedom within commitment",
        "health_focus": "ankles, circulation, calves, and grounding erratic sleep schedules",
    },
    11: {  # Pisces
        "personality": "compassionate, imaginative, spiritual, and deeply empathetic",
        "career_fields": "arts, healing, counseling, film/music, charity, maritime, or spiritual teaching",
        "finance_style": "intuition-guided; thrives when pairing creativity with a trusted financial plan",
        "marriage_style": "romantic, soulful, and forgiving; needs clear boundaries and mutual care",
        "health_focus": "feet, lymphatic system, sleep quality, and emotional boundaries",
    },
}

# Star (Nakshatra) temperament & life themes grouped by Nakshatra lord + star qualities
NAKSHATRA_STAR_TRAITS = {
    "Ketu": "mystical, sharp, investigative, and driven by inner truth and quick breakthroughs",
    "Venus": "creative, refined, charm-filled, and drawn to beauty, comfort, and harmonious bonds",
    "Sun": "dignified, ambitious, self-reliant, and oriented toward authority and clear purpose",
    "Moon": "empathetic, nurturing, imaginative, and deeply attuned to emotional currents",
    "Mars": "courageous, energetic, competitive, and capable of decisive execution",
    "Rahu": "unconventional, ambitious, curious, and skilled at navigating modern or foreign realms",
    "Jupiter": "wise, ethical, expansive, and naturally inclined toward teaching and mentoring",
    "Saturn": "patient, disciplined, enduring, and capable of building lasting foundations",
    "Mercury": "articulate, analytical, witty, and adaptable across communication and commerce",
}

HOUSE_PLAIN_MEANING = {
    1: "personal identity, presence, and how you carry yourself",
    2: "family values, voice, and financial stability",
    3: "courage, communication, skills, and self-driven effort",
    4: "home, inner peace, emotional roots, and comfort",
    5: "creativity, intelligence, romance, and joyful expression",
    6: "daily work ethic, problem-solving, and health discipline",
    7: "one-on-one relationships, marriage, and partnerships",
    8: "deep research, transformation, and quiet resilience",
    9: "luck, higher learning, travel, and guiding principles",
    10: "career ambition, reputation, and public achievement",
    11: "social networks, friendships, and long-term gains",
    12: "imagination, solitude, foreign connections, and spiritual depth",
}


def build_detailed_predictions(
    lagna_sign: int,
    moon_sign: int,
    nak_idx: int,
    planets_by_name: dict[str, dict],
    dasha_info: dict,
    doshas: dict,
    yogas: list[dict],
) -> dict:
    """Generate rich, multi-layered predictions based on Lagna, Star (Nakshatra), Houses, D9/D10, and Dasha."""
    lagna_info = SIGNS[lagna_sign]
    moon_info = SIGNS[moon_sign]
    nak_info = NAKSHATRAS[nak_idx]
    lagna_prof = LAGNA_PROFILES[lagna_sign]

    lagna_lord = lagna_info["lord"]
    lagna_lord_p = planets_by_name[lagna_lord]
    moon_p = planets_by_name["Moon"]
    sun_p = planets_by_name["Sun"]
    merc_p = planets_by_name["Mercury"]
    jup_p = planets_by_name["Jupiter"]
    ven_p = planets_by_name["Venus"]
    sat_p = planets_by_name["Saturn"]

    tenth_sign = (lagna_sign + 9) % 12
    tenth_lord = SIGNS[tenth_sign]["lord"]
    tenth_lord_p = planets_by_name[tenth_lord]

    seventh_sign = (lagna_sign + 6) % 12
    seventh_lord = SIGNS[seventh_sign]["lord"]
    seventh_lord_p = planets_by_name[seventh_lord]

    second_lord = SIGNS[(lagna_sign + 1) % 12]["lord"]
    eleventh_lord = SIGNS[(lagna_sign + 10) % 12]["lord"]
    sixth_sign = (lagna_sign + 5) % 12
    sixth_lord = SIGNS[sixth_sign]["lord"]
    sixth_lord_p = planets_by_name[sixth_lord]
    fourth_sign = (lagna_sign + 3) % 12
    fourth_lord = SIGNS[fourth_sign]["lord"]
    fourth_lord_p = planets_by_name[fourth_lord]
    eighth_sign = (lagna_sign + 7) % 12
    eighth_lord = SIGNS[eighth_sign]["lord"]
    mars_p = planets_by_name["Mars"]
    rahu_p = planets_by_name["Rahu"]

    star_trait = NAKSHATRA_STAR_TRAITS[nak_info["lord"]]
    yoga_names = ", ".join(y["name"] for y in yogas[:3])

    cur_md = dasha_info["current_mahadasha"]
    cur_ad = dasha_info["current_antardasha"]
    cur_pd = dasha_info.get("current_pratyantardasha", cur_ad)
    cur_md_p = planets_by_name.get(cur_md, lagna_lord_p)
    cur_ad_p = planets_by_name.get(cur_ad, moon_p)

    remedy = SIGN_REMEDIES.get(lagna_lord, SIGN_REMEDIES["Jupiter"])

    personality_detail = {
        "overview": (
            f"Your {lagna_info['name']} ({lagna_info['sanskrit']}) Lagna makes you {lagna_prof['personality']}. "
            f"Lagna lord {lagna_lord} is placed in House {lagna_lord_p['house']} ({lagna_lord_p['sign_name']}, {lagna_lord_p['dignity']}), "
            f"directing your core life energy."
        ),
        "plain_summary": (
            f"With {lagna_info['name']} as your rising sign, you naturally come across as {lagna_prof['personality']}. "
            f"Because your ruling planet ({lagna_lord}) is in the {lagna_lord_p['house']}th house of {HOUSE_PLAIN_MEANING[lagna_lord_p['house']]}, "
            f"much of your character and motivation revolves around that area. "
            f"Beneath the surface, your birth star {nak_info['name']} makes you {star_trait}."
        ),
        "plain_highlights": [
            f"Outer Character ({lagna_info['name']} Rising): {lagna_prof['personality'].capitalize()}.",
            f"Main Life Drive ({lagna_lord} in House {lagna_lord_p['house']}): Drawn toward {HOUSE_PLAIN_MEANING[lagna_lord_p['house']]}.",
            f"Emotional & Inner Nature ({nak_info['name']} Star): {star_trait.capitalize()}.",
            f"Confidence & Thinking: Sun in House {sun_p['house']} shapes your willpower, while Mercury in House {merc_p['house']} shapes how you communicate.",
        ],
        "star_lagna": (
            f"Born under {nak_info['name']} Nakshatra (Pada {moon_p['pada']}, ruled by {nak_info['lord']}, deity {nak_info['deity']}), "
            f"your emotional nature is {star_trait}. Your {nak_info['gan']} Gana and {moon_info['name']} Moon add "
            f"{'strong social grace and empathy' if nak_info['gan'] == 'Deva' else 'practical determination' if nak_info['gan'] == 'Manushya' else 'fierce independence and resilience'}."
        ),
        "highlights": [
            f"Ascendant Sign: {lagna_info['name']} ({lagna_info['element']} element, {lagna_info['quality']} quality)",
            f"Birth Star (Janma Nakshatra): {nak_info['name']} Pada {moon_p['pada']} • Yoni: {nak_info['yoni']} • Nadi: {nak_info['nadi']}",
            f"Sun in House {sun_p['house']} ({sun_p['sign_name']}) shapes confidence & willpower; Mercury in House {merc_p['house']} shapes thinking style.",
        ],
        "advice": f"Lean into your {lagna_lord} strengths in House {lagna_lord_p['house']} while balancing {moon_info['name']} emotional sensitivities.",
        "basis": f"{lagna_info['name']} Lagna, Lagna Lord {lagna_lord} (H{lagna_lord_p['house']}), {nak_info['name']} Star (Pada {moon_p['pada']}), and {moon_info['name']} Moon.",
    }

    career_detail = {
        "overview": (
            f"Your 10th house of profession is {SIGNS[tenth_sign]['name']}, ruled by {tenth_lord} in House {tenth_lord_p['house']} "
            f"({tenth_lord_p['sign_name']}, {tenth_lord_p['dignity']}). In Dashamsha (D10), {tenth_lord} moves to {tenth_lord_p['dashamsha_sign_name']}, "
            f"showing how your career matures over time."
        ),
        "plain_summary": (
            f"Your chart strongly suits {lagna_prof['career_fields']}. "
            f"Your career planet ({tenth_lord}) sits in your {tenth_lord_p['house']}th house of {HOUSE_PLAIN_MEANING[tenth_lord_p['house']]}, "
            f"meaning professional breakthroughs often come through that theme, while Saturn in House {sat_p['house']} builds lasting credibility over time."
        ),
        "plain_highlights": [
            f"Best-Fit Domains: {lagna_prof['career_fields'].capitalize()}.",
            f"Career Trigger ({tenth_lord} in House {tenth_lord_p['house']}): Work thrives when connected to {HOUSE_PLAIN_MEANING[tenth_lord_p['house']]}.",
            f"Long-Term Growth: Saturn in House {sat_p['house']} rewards patience, consistency, and expertise.",
        ],
        "star_lagna": (
            f"{lagna_info['name']} Lagna combined with {nak_info['name']} Star naturally favors {lagna_prof['career_fields']}. "
            f"Active Yogas ({yoga_names}) amplify recognition when you take ownership."
        ),
        "highlights": [
            f"10th Lord {tenth_lord} in House {tenth_lord_p['house']} ({tenth_lord_p['dignity']})",
            f"Saturn (Karma Karaka) in House {sat_p['house']} ({sat_p['sign_name']}) rewards steady, structured effort",
            f"D10 Dashamsha placement of Lagna Lord {lagna_lord}: {lagna_lord_p['dashamsha_sign_name']}",
        ],
        "advice": f"Roles aligned with {tenth_lord} and {nak_info['lord']} bring the strongest upward mobility.",
        "basis": f"10th House ({SIGNS[tenth_sign]['name']}), 10th Lord {tenth_lord} (H{tenth_lord_p['house']}), Dashamsha (D10), Saturn (H{sat_p['house']}), and active Yogas.",
    }

    wealth_detail = {
        "overview": (
            f"Your 2nd house of accumulated wealth is ruled by {second_lord} (House {planets_by_name[second_lord]['house']}, "
            f"{planets_by_name[second_lord]['dignity']}) and 11th house of gains by {eleventh_lord} "
            f"(House {planets_by_name[eleventh_lord]['house']}, {planets_by_name[eleventh_lord]['dignity']})."
        ),
        "plain_summary": (
            f"With {lagna_info['name']} rising, you {lagna_prof['finance_style']}. "
            f"Your income planet ({eleventh_lord}) in House {planets_by_name[eleventh_lord]['house']} connects gains to {HOUSE_PLAIN_MEANING[planets_by_name[eleventh_lord]['house']]}, "
            f"while Jupiter in House {jup_p['house']} guides long-term prosperity."
        ),
        "plain_highlights": [
            f"Saving Style: {lagna_prof['finance_style'].capitalize()}.",
            f"Main Income Channel: Connected to {HOUSE_PLAIN_MEANING[planets_by_name[eleventh_lord]['house']]} (House {planets_by_name[eleventh_lord]['house']}).",
            f"Wealth Multiplier: Jupiter in House {jup_p['house']} ({jup_p['dignity']}) supports steady, ethical compounding.",
        ],
        "star_lagna": (
            f"For {lagna_info['name']} Lagna, {lagna_prof['finance_style']}. "
            f"Jupiter (Dhana Karaka) in House {jup_p['house']} ({jup_p['sign_name']}, {jup_p['dignity']}) governs long-term abundance."
        ),
        "highlights": [
            f"2nd Lord ({second_lord}) in House {planets_by_name[second_lord]['house']} • 11th Lord ({eleventh_lord}) in House {planets_by_name[eleventh_lord]['house']}",
            f"Jupiter in {jup_p['sign_name']} ({jup_p['dignity']}) supports wise expansion",
            "Steady asset compounding outperforms impulsive speculation in your chart",
        ],
        "advice": "Align major investments with favorable Jupiter, Venus, or 11th-lord Dasha/Antardasha periods.",
        "basis": f"2nd Lord {second_lord} (H{planets_by_name[second_lord]['house']}), 11th Lord {eleventh_lord} (H{planets_by_name[eleventh_lord]['house']}), and Jupiter (H{jup_p['house']}).",
    }

    marriage_detail = {
        "overview": (
            f"Your 7th house of marriage is {SIGNS[seventh_sign]['name']}, ruled by {seventh_lord} in House {seventh_lord_p['house']} "
            f"({seventh_lord_p['sign_name']}, {seventh_lord_p['dignity']}). In Navamsa (D9), {seventh_lord} is in {seventh_lord_p['navamsa_sign_name']}."
        ),
        "plain_summary": (
            f"In relationships, you are {lagna_prof['marriage_style']}. "
            f"Your partnership planet ({seventh_lord}) sits in the {seventh_lord_p['house']}th house of {HOUSE_PLAIN_MEANING[seventh_lord_p['house']]}, "
            f"and Venus in House {ven_p['house']} shapes how you show affection and build domestic harmony."
        ),
        "plain_highlights": [
            f"Relationship Style: {lagna_prof['marriage_style'].capitalize()}.",
            f"Where You Meet / Bond: Through {HOUSE_PLAIN_MEANING[seventh_lord_p['house']]} (House {seventh_lord_p['house']}).",
            f"Mangal Dosha Status: {doshas['mangal_dosha']['status']}.",
        ],
        "star_lagna": (
            f"With {lagna_info['name']} Lagna, {lagna_prof['marriage_style']}. "
            f"Venus in House {ven_p['house']} ({ven_p['sign_name']}) and {nak_info['name']} Star ({nak_info['yoni']} Yoni) shape affection and partner compatibility."
        ),
        "highlights": [
            f"7th Lord {seventh_lord} in House {seventh_lord_p['house']} • Navamsa (D9): {seventh_lord_p['navamsa_sign_name']}",
            f"Mangal Dosha Status: {doshas['mangal_dosha']['status']}",
            f"Venus in House {ven_p['house']} ({ven_p['dignity']}) • Jupiter in House {jup_p['house']}",
        ],
        "advice": (
            "Mangal Dosha is indicated—proper Ashtakoota + Navamsa matching is advised before marriage."
            if doshas["mangal_dosha"]["present"]
            else "No Mangal Dosha is present; focus on mental (Graha Maitri) and Nadi harmony in partner matching."
        ),
        "basis": f"7th House ({SIGNS[seventh_sign]['name']}), 7th Lord {seventh_lord} (H{seventh_lord_p['house']} & D9 {seventh_lord_p['navamsa_sign_name']}), Venus (H{ven_p['house']}), and Mangal Dosha.",
    }

    health_detail = {
        "overview": (
            f"Physical vitality is anchored by Lagna lord {lagna_lord} in House {lagna_lord_p['house']} ({lagna_lord_p['dignity']}) "
            f"and 6th lord {sixth_lord} in House {planets_by_name[sixth_lord]['house']}."
        ),
        "plain_summary": (
            f"For your {lagna_info['name']} constitution, pay extra attention to {lagna_prof['health_focus']}. "
            f"Your Moon in {moon_info['name']} ({nak_info['name']} star) links physical energy closely to your sleep quality and emotional calm."
        ),
        "plain_highlights": [
            f"Areas to Care For: {lagna_prof['health_focus'].capitalize()}.",
            f"Vitality Anchor: Lagna ruler {lagna_lord} in House {lagna_lord_p['house']} ({lagna_lord_p['dignity']}).",
            f"Current Saturn Transit (Sade Sati): {doshas['sade_sati']['phase']}.",
        ],
        "star_lagna": (
            f"{lagna_info['name']} Ascendant typically needs care around {lagna_prof['health_focus']}. "
            f"Your {nak_info['name']} Moon ({SIGNS[moon_sign]['element']} element) responds strongly to daily rhythm and sleep quality."
        ),
        "highlights": [
            f"Key areas to protect: {lagna_prof['health_focus']}",
            f"Moon in {moon_info['name']} (House {moon_p['house']}) governs emotional & mental resilience",
            f"Sade Sati Status: {doshas['sade_sati']['phase']}",
        ],
        "advice": "Consistent sleep, hydration, and grounding routines on your Lagna Lord's day keep energy balanced.",
        "basis": f"{lagna_info['name']} Lagna, Lagna Lord {lagna_lord} (H{lagna_lord_p['house']}), 6th Lord {sixth_lord}, {moon_info['name']} Moon, and Shani Sade Sati.",
    }

    dasha_detail = {
        "overview": (
            f"You are currently in {cur_md} Mahadasha → {cur_ad} Antardasha → {cur_pd} Pratyantardasha. "
            f"{cur_md} sits in House {cur_md_p['house']} ({cur_md_p['sign_name']}, {cur_md_p['dignity']}), "
            f"while {cur_ad} sits in House {cur_ad_p['house']} ({cur_ad_p['sign_name']}, {cur_ad_p['dignity']})."
        ),
        "plain_summary": (
            f"Right now, you are in a {cur_md} major life chapter and {cur_ad} sub-chapter. "
            f"This actively spotlights your {cur_md_p['house']}th house ({HOUSE_PLAIN_MEANING[cur_md_p['house']]}) "
            f"and {cur_ad_p['house']}th house ({HOUSE_PLAIN_MEANING[cur_ad_p['house']]}), shaping your immediate priorities."
        ),
        "plain_highlights": [
            f"Major Chapter ({cur_md}): Focuses on {HOUSE_PLAIN_MEANING[cur_md_p['house']]}.",
            f"Sub-Chapter ({cur_ad}): Activates {HOUSE_PLAIN_MEANING[cur_ad_p['house']]}.",
            f"Short-Term Timing ({cur_pd}): Fine-tunes daily momentum and decisions.",
        ],
        "star_lagna": (
            f"Your birth star {nak_info['name']} ({nak_info['lord']}) sets your 120-year Vimshottari rhythm. "
            + (
                f"Sade Sati ({doshas['sade_sati']['phase']}) is also active: {doshas['sade_sati']['advice']}"
                if doshas["sade_sati"]["active"]
                else "Saturn's current transit is outside your Sade Sati zone, giving cleaner momentum."
            )
        ),
        "highlights": [
            f"Mahadasha Lord {cur_md}: House {cur_md_p['house']} ({cur_md_p['dignity']})",
            f"Antardasha Lord {cur_ad}: House {cur_ad_p['house']} ({cur_ad_p['dignity']})",
            f"Pratyantardasha Lord {cur_pd}: fine-tunes short-term opportunities",
        ],
        "advice": "Use the Pratyantardasha tab to time important launches, travel, or financial commitments.",
        "basis": f"Vimshottari Dasha from {nak_info['name']} Moon: {cur_md} MD (H{cur_md_p['house']}) → {cur_ad} AD (H{cur_ad_p['house']}) → {cur_pd} PD.",
    }

    targeted_remedies = [
        {
            "category": "Relief from Bad Loans & Debts",
            "plain_title": "Peace from Loans & Financial Burden",
            "action": (
                f"Offer red lentils (masoor dal) or jaggery on Tuesdays, chant the Rin Mochan mantra before starting work, "
                f"and automate small, consistent debt repayments starting on a Tuesday or Thursday."
            ),
            "astro_note": (
                f"Your 6th house of debts is {SIGNS[sixth_sign]['name']} (lord {sixth_lord} in House {sixth_lord_p['house']}, {sixth_lord_p['dignity']}), "
                f"and Mars sits in House {mars_p['house']} ({mars_p['sign_name']}). Strengthening {sixth_lord} and Mars eases debt pressure."
            ),
            "plain_note": "Consistent Tuesday remedies and disciplined weekly budgeting calm financial stress and help clear old liabilities steadily.",
            "basis": f"6th House ({SIGNS[sixth_sign]['name']}), 6th Lord {sixth_lord} (H{sixth_lord_p['house']}), Mars (H{mars_p['house']}), and 2nd/11th Houses.",
            "mantra": "Om Rinamochanaaya Mangalaaya Namah",
            "mantra_devanagari": "ॐ ऋणमोचनाय मंगलाय नमः",
            "mantra_phonetic": "Ohm • Ri-na-mo-cha-naa-ya • Man-ga-laa-ya • Na-ma-ha",
            "mantra_meaning": "Prayer to Lord Mangala for freedom from debts, loans, and financial strain.",
        },
        {
            "category": "Joyfulness & Inner Happiness",
            "plain_title": "Peace of Mind, Joy & Emotional Happiness",
            "action": (
                "Light a small ghee diya on Monday or Friday evenings, spend 10 minutes in calm gratitude or near nature/water, "
                "and keep your bedroom clutter-free with soothing light colors."
            ),
            "astro_note": (
                f"Your 4th house of happiness (Sukha Bhava) is {SIGNS[fourth_sign]['name']} (lord {fourth_lord} in House {fourth_lord_p['house']}, "
                f"{fourth_lord_p['dignity']}), with Moon in {moon_info['name']} (House {moon_p['house']}). Nurturing {fourth_lord} and Moon restores inner joy."
            ),
            "plain_note": "Calming evening routines, gratitude, and nurturing your home environment restore emotional lightness and everyday joy.",
            "basis": f"4th House ({SIGNS[fourth_sign]['name']}), 4th Lord {fourth_lord} (H{fourth_lord_p['house']}), Moon (H{moon_p['house']}), and Venus (H{ven_p['house']}).",
            "mantra": "Om Som Somaya Namah",
            "mantra_devanagari": "ॐ सों सोमाय नमः",
            "mantra_phonetic": "Ohm • Sohm • So-maa-ya • Na-ma-ha",
            "mantra_meaning": "Invokes lunar serenity, emotional peace, and heartfelt contentment.",
        },
        {
            "category": "Protection from Evil & Negativity",
            "plain_title": "Protection from Negativity & Unseen Obstacles",
            "action": (
                "Burn natural camphor (kapoor) or loban at dusk to clear stagnant energy, recite a protection mantra before travel or major meetings, "
                "and donate black sesame or food on Saturdays."
            ),
            "astro_note": (
                f"Your 8th house is {SIGNS[eighth_sign]['name']} (lord {eighth_lord}), Rahu sits in House {rahu_p['house']} ({rahu_p['sign_name']}), "
                f"and Kaal Sarp is {'present' if doshas['kaal_sarp_dosha']['present'] else 'absent'}. Goddess Durga & Hanuman prayers create a strong protective shield."
            ),
            "plain_note": "Simple evening cleansing with camphor, Saturday charity, and a daily protection prayer guard against negativity and envy.",
            "basis": f"8th House ({SIGNS[eighth_sign]['name']}), Rahu (H{rahu_p['house']}), Saturn (H{sat_p['house']}), and Sade Sati / Kaal Sati check.",
            "mantra": "Om Dum Durgayei Namah",
            "mantra_devanagari": "ॐ दुं दुर्गायै नमः",
            "mantra_phonetic": "Ohm • Dum • Dur-gaa-yai • Na-ma-ha",
            "mantra_meaning": "Invokes Maa Durga's protective grace against negativity, fear, and hidden obstacles.",
        },
        {
            "category": "Nullifying Negativity in the House",
            "plain_title": "Clearing Home Negativity & Bringing Peace",
            "action": (
                "Mop floors on Thursdays or Saturdays with a pinch of sea salt (sendha namak) in water, "
                "burn natural camphor (kapoor) with 2 cloves at dusk, and keep the main entrance clean and well-lit."
            ),
            "astro_note": (
                f"Home atmosphere is governed by your 4th house ({SIGNS[fourth_sign]['name']}, lord {fourth_lord} in House {fourth_lord_p['house']}) "
                f"and 2nd house ({SIGNS[(lagna_sign + 1) % 12]['name']}). Sea salt cleansing, dusk camphor, and Gayatri chanting purify Griha energy."
            ),
            "plain_note": "Salt-water mopping, dusk camphor with cloves, and keeping your entrance bright and clutter-free clear heavy energy and restore calm at home.",
            "basis": f"4th House of Home ({SIGNS[fourth_sign]['name']}), 4th Lord {fourth_lord} (H{fourth_lord_p['house']}), 2nd House of Family, and Rahu (H{rahu_p['house']}).",
            "mantra": "Om Bhur Bhuvah Svah Tat Savitur Varenyam, Bhargo Devasya Dhimahi Dhiyo Yo Nah Prachodayat",
            "mantra_devanagari": "ॐ भूर्भुवः स्वः तत्सवितुर्वरेण्यं भर्गो देवस्य धीमहि धियो यो नः प्रचोदयात् ॥",
            "mantra_phonetic": "Ohm • Bhoor • Bhu-vah • Svah • Tat • Sa-vi-tur • Va-ren-yam • Bhar-go • De-vas-ya • Dhee-ma-hi • Dhi-yo • Yo • Nah • Pra-cho-da-yaat",
            "mantra_meaning": "Full Gayatri Mantra that purifies the home environment and invites clarity, wisdom, and peace.",
        },
        {
            "category": "Recovery from Constant Health Issues",
            "plain_title": "Relief from Ongoing Health Issues & Low Vitality",
            "action": (
                "Offer water to the morning Sun (Surya Arghya), eat warm freshly cooked meals on regular timings, "
                "prioritize restorative sleep, and donate fruits or medicines to those in need on Sundays or Mondays."
            ),
            "astro_note": (
                f"Vitality is governed by Lagna lord {lagna_lord} (House {lagna_lord_p['house']}, {lagna_lord_p['dignity']}), "
                f"Sun (House {sun_p['house']}), and 6th lord {sixth_lord} (House {sixth_lord_p['house']}). "
                f"Chanting Mahamrityunjaya Mantra and supporting {lagna_lord} strengthen immunity alongside medical care."
            ),
            "plain_note": "Alongside proper medical care, morning sunlight, regular warm meals, rest, and the Mahamrityunjaya healing prayer support steady recovery and resilience.",
            "basis": f"Lagna ({lagna_info['name']}), Lagna Lord {lagna_lord} (H{lagna_lord_p['house']}), 6th Lord {sixth_lord} (H{sixth_lord_p['house']}), Sun (H{sun_p['house']}), and Moon (H{moon_p['house']}).",
            "mantra": "Om Tryambakam Yajamahe Sugandhim Pushtivardhanam, Urvarukamiva Bandhanan Mrityor Mukshiya Maamritat",
            "mantra_devanagari": "ॐ त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम् । उर्वारुकमिव बन्धनान् मृत्योर्मुक्षीय माऽमृतात् ॥",
            "mantra_phonetic": "Ohm • Tryam-ba-kam • Ya-jaa-ma-he • Su-gan-dhim • Push-ti-var-dha-nam • Ur-vaa-ru-ka-mi-va • Ban-dha-naan • Mrit-yor • Muk-shee-ya • Maam-ri-taat",
            "mantra_meaning": "Full Mahamrityunjaya healing prayer to Lord Shiva for vitality, recovery, and freedom from lingering ailments.",
        },
    ]

    return {
        "personality": personality_detail["overview"] + " " + personality_detail["star_lagna"],
        "career": career_detail["overview"] + " " + career_detail["star_lagna"],
        "wealth": wealth_detail["overview"] + " " + wealth_detail["star_lagna"],
        "relationships": marriage_detail["overview"] + " " + marriage_detail["star_lagna"],
        "health": health_detail["overview"] + " " + health_detail["star_lagna"],
        "current_dasha_forecast": dasha_detail["overview"] + " " + dasha_detail["star_lagna"],
        "sections": {
            "personality": personality_detail,
            "career": career_detail,
            "wealth": wealth_detail,
            "relationships": marriage_detail,
            "health": health_detail,
            "dasha": dasha_detail,
        },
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
        "targeted_remedies": targeted_remedies,
    }
