"""Vedic & Chaldean Numerology calculation and prediction engine."""

from __future__ import annotations

from datetime import datetime, timezone

CHALDEAN_MAP = {
    "A": 1, "I": 1, "J": 1, "Q": 1, "Y": 1,
    "B": 2, "K": 2, "R": 2,
    "C": 3, "G": 3, "L": 3, "S": 3,
    "D": 4, "M": 4, "T": 4,
    "E": 5, "H": 5, "N": 5, "X": 5,
    "U": 6, "V": 6, "W": 6,
    "O": 7, "Z": 7,
    "F": 8, "P": 8,
}

NUMBER_PROFILES = {
    1: {
        "planet": "Sun",
        "archetype": "The Pioneer & Leader",
        "nature": "independent, ambitious, original, and naturally inclined to lead",
        "strengths": ["Self-confidence", "Original thinking", "Decisive leadership", "Strong willpower"],
        "challenges": ["Stubbornness", "Impatience with slow pace", "Sensitivity to criticism"],
        "first_impression": "comes across as confident, focused, and naturally authoritative",
        "health_focus": "heart, eyesight, blood pressure, and balancing overwork with rest",
        "gemstone": "Ruby (Manik)",
        "avoid_numbers": [6, 8],
        "career": "executive leadership, entrepreneurship, administration, politics, or independent consulting",
        "relationships": "loyal and protective; thrives when balancing confidence with attentive listening",
        "lucky_numbers": [1, 2, 3, 9],
        "lucky_days": ["Sunday", "Monday"],
        "lucky_colors": ["Gold", "Orange", "Warm Yellow"],
        "year_theme": "fresh starts, bold initiatives, self-reliance, and stepping into leadership",
    },
    2: {
        "planet": "Moon",
        "archetype": "The Diplomat & Peacemaker",
        "nature": "empathetic, intuitive, cooperative, and emotionally perceptive",
        "strengths": ["Deep empathy", "Creative imagination", "Diplomatic tact", "Loyal support"],
        "challenges": ["Over-sensitivity", "Self-doubt", "Mood fluctuations"],
        "first_impression": "comes across as gentle, approachable, and genuinely caring",
        "health_focus": "digestion, sleep quality, hydration, and emotional stress",
        "gemstone": "Pearl (Moti)",
        "avoid_numbers": [4, 8, 9],
        "career": "counseling, healthcare, diplomacy, arts, hospitality, design, or HR",
        "relationships": "devoted, gentle, and harmony-seeking; flourishes with emotional reassurance",
        "lucky_numbers": [1, 2, 5, 7],
        "lucky_days": ["Monday", "Friday"],
        "lucky_colors": ["White", "Silver", "Cream"],
        "year_theme": "partnerships, emotional balance, patience, and quiet behind-the-scenes progress",
    },
    3: {
        "planet": "Jupiter",
        "archetype": "The Teacher & Creator",
        "nature": "optimistic, expressive, wise, and creatively inspiring",
        "strengths": ["Articulate communication", "Optimism", "Strategic wisdom", "Generosity"],
        "challenges": ["Scattered focus", "Over-promising", "Restlessness"],
        "first_impression": "comes across as upbeat, articulate, and inspiring",
        "health_focus": "liver, throat, weight balance, and maintaining steady routines",
        "gemstone": "Yellow Sapphire (Pukhraj)",
        "avoid_numbers": [5, 6],
        "career": "teaching, writing, law, finance, media, advisory, or creative direction",
        "relationships": "warm, joyful, and communicative; values shared ideals and humor",
        "lucky_numbers": [1, 3, 6, 9],
        "lucky_days": ["Thursday", "Tuesday"],
        "lucky_colors": ["Yellow", "Saffron", "Purple"],
        "year_theme": "creative expression, social expansion, learning, and joyful recognition",
    },
    4: {
        "planet": "Rahu",
        "archetype": "The Builder & Innovator",
        "nature": "practical, unconventional, persistent, and detail-focused",
        "strengths": ["Original problem-solving", "Persistence", "Systemic thinking", "Reliability"],
        "challenges": ["Rigidity", "Over-thinking", "Sudden restlessness"],
        "first_impression": "comes across as sharp, practical, and refreshingly original",
        "health_focus": "nervous system, grounding erratic sleep, and managing mental tension",
        "gemstone": "Hessonite (Gomed)",
        "avoid_numbers": [2, 9],
        "career": "engineering, technology, architecture, research, systems, or project management",
        "relationships": "steady and fiercely loyal once trust is built; benefits from flexibility",
        "lucky_numbers": [1, 5, 6, 8],
        "lucky_days": ["Saturday", "Wednesday"],
        "lucky_colors": ["Electric Blue", "Grey", "Khaki"],
        "year_theme": "building solid foundations, disciplined habits, and steady breakthroughs",
    },
    5: {
        "planet": "Mercury",
        "archetype": "The Communicator & Explorer",
        "nature": "versatile, quick-witted, adaptable, and curious",
        "strengths": ["Quick learning", "Networking", "Adaptability", "Commercial acumen"],
        "challenges": ["Impatience", "Inconsistency", "Mental fatigue"],
        "first_impression": "comes across as lively, witty, and effortlessly adaptable",
        "health_focus": "nerves, respiration, shoulders, and avoiding burnout",
        "gemstone": "Emerald (Panna)",
        "avoid_numbers": [2, 9],
        "career": "business, marketing, software, travel, trading, media, or sales",
        "relationships": "lively and freedom-loving; thrives with mental stimulation and variety",
        "lucky_numbers": [1, 5, 6],
        "lucky_days": ["Wednesday", "Friday"],
        "lucky_colors": ["Emerald Green", "Light Grey", "White"],
        "year_theme": "change, travel, networking, new skills, and seizing agile opportunities",
    },
    6: {
        "planet": "Venus",
        "archetype": "The Nurturer & Aesthete",
        "nature": "harmonious, artistic, responsible, and drawn to beauty and comfort",
        "strengths": ["Aesthetic sense", "Warmth & care", "Diplomacy", "Financial grace"],
        "challenges": ["People-pleasing", "Over-indulgence", "Taking on others' burdens"],
        "first_impression": "comes across as warm, polished, and naturally charming",
        "health_focus": "throat, sugar balance, kidneys, and moderated lifestyle habits",
        "gemstone": "Diamond / White Sapphire",
        "avoid_numbers": [1, 3],
        "career": "design, luxury, finance, hospitality, healing, education, or family enterprise",
        "relationships": "affectionate, romantic, and family-oriented; seeks warmth and stability",
        "lucky_numbers": [3, 6, 9],
        "lucky_days": ["Friday", "Wednesday"],
        "lucky_colors": ["Pastel Blue", "Pink", "White"],
        "year_theme": "home, family harmony, love, artistic pursuits, and financial comfort",
    },
    7: {
        "planet": "Ketu",
        "archetype": "The Seeker & Analyst",
        "nature": "introspective, analytical, spiritual, and truth-seeking",
        "strengths": ["Deep insight", "Research mastery", "Intuition", "Calm independence"],
        "challenges": ["Over-isolation", "Skepticism", "Difficulty opening up"],
        "first_impression": "comes across as thoughtful, composed, and perceptive",
        "health_focus": "sleep hygiene, anxiety management, and grounding practices",
        "gemstone": "Cat's Eye (Lehsunia)",
        "avoid_numbers": [1, 9],
        "career": "research, data science, spirituality, medicine, investigation, or writing",
        "relationships": "deep and selective; needs quiet personal space alongside genuine trust",
        "lucky_numbers": [2, 6, 7],
        "lucky_days": ["Monday", "Thursday"],
        "lucky_colors": ["Sea Green", "Light Yellow", "White"],
        "year_theme": "inner reflection, specialized study, spiritual clarity, and thoughtful planning",
    },
    8: {
        "planet": "Saturn",
        "archetype": "The Strategist & Achiever",
        "nature": "ambitious, disciplined, resilient, and built for large-scale results",
        "strengths": ["Endurance", "Executive judgment", "Fairness", "Long-term vision"],
        "challenges": ["Workaholism", "Guarded emotions", "Being overly strict"],
        "first_impression": "comes across as serious, capable, and quietly formidable",
        "health_focus": "joints, knees, bones, digestion, and regular stress release",
        "gemstone": "Blue Sapphire (Neelam)",
        "avoid_numbers": [1, 2, 9],
        "career": "corporate leadership, finance, real estate, law, manufacturing, or administration",
        "relationships": "committed and protective; expresses love through reliability and support",
        "lucky_numbers": [4, 5, 6, 8],
        "lucky_days": ["Saturday", "Friday"],
        "lucky_colors": ["Navy Blue", "Dark Grey", "Black"],
        "year_theme": "karma, career authority, financial organization, and reaping past efforts",
    },
    9: {
        "planet": "Mars",
        "archetype": "The Humanitarian & Warrior",
        "nature": "courageous, generous, idealistic, and action-oriented",
        "strengths": ["Fearless initiative", "Generosity", "Inspiring energy", "Resilience"],
        "challenges": ["Quick temper", "Impulsiveness", "Taking on too many battles"],
        "first_impression": "comes across as energetic, brave, and warm-hearted",
        "health_focus": "blood pressure, inflammation, physical recovery, and anger management",
        "gemstone": "Red Coral (Moonga)",
        "avoid_numbers": [2, 4, 5],
        "career": "leadership, defense, medicine, social impact, sports, or entrepreneurship",
        "relationships": "passionate and big-hearted; thrives with mutual respect and shared purpose",
        "lucky_numbers": [1, 3, 6, 9],
        "lucky_days": ["Tuesday", "Thursday"],
        "lucky_colors": ["Crimson", "Coral Red", "Pink"],
        "year_theme": "completion of cycles, generosity, letting go of the old, and preparing for renewal",
    },
}


def _reduce_number(n: int, keep_master: bool = False) -> int:
    while n > 9:
        if keep_master and n in (11, 22, 33):
            return n
        n = sum(int(d) for d in str(n))
    return n


def calculate_numerology(name: str, dob: str) -> dict:
    """Compute Mulank, Bhagyank, Namank (Chaldean), Personal Year, and predictions."""
    year, month, day = map(int, dob.strip().split("-"))

    mulank = _reduce_number(day)
    dob_digits_sum = sum(int(c) for c in f"{year:04d}{month:02d}{day:02d}")
    bhagyank_display = _reduce_number(dob_digits_sum, keep_master=True)
    bhagyank_root = _reduce_number(bhagyank_display, keep_master=False)

    # Chaldean Name Number
    clean_letters = [ch for ch in name.upper() if ch in CHALDEAN_MAP]
    name_sum = sum(CHALDEAN_MAP[ch] for ch in clean_letters)
    namank = _reduce_number(name_sum) if name_sum > 0 else mulank

    # Personal Year (current calendar year)
    current_year = datetime.now(timezone.utc).year
    py_sum = sum(int(c) for c in f"{current_year:04d}{month:02d}{day:02d}")
    personal_year = _reduce_number(py_sum)

    m_prof = NUMBER_PROFILES[mulank]
    b_prof = NUMBER_PROFILES[bhagyank_root]
    n_prof = NUMBER_PROFILES[namank]
    py_prof = NUMBER_PROFILES[personal_year]

    name_harmonizes = namank in m_prof["lucky_numbers"] or namank in b_prof["lucky_numbers"]

    return {
        "numbers": {
            "mulank": mulank,
            "mulank_planet": m_prof["planet"],
            "bhagyank": bhagyank_display,
            "bhagyank_root": bhagyank_root,
            "bhagyank_planet": b_prof["planet"],
            "namank": namank,
            "namank_planet": n_prof["planet"],
            "name_harmonizes": name_harmonizes,
            "personal_year": personal_year,
            "current_year": current_year,
        },
        "lucky": {
            "numbers": sorted(set(m_prof["lucky_numbers"])),
            "avoid_numbers": m_prof["avoid_numbers"],
            "days": m_prof["lucky_days"],
            "colors": m_prof["lucky_colors"],
            "gemstone": m_prof["gemstone"],
        },
        "character": {
            "headline": f"Number {mulank} ({m_prof['archetype']})",
            "plain_summary": (
                f"In everyday life, this person is {m_prof['nature']}. "
                f"To others, they {n_prof['first_impression']}, while their broader life path pushes them toward {b_prof['career']}."
            ),
            "astro_summary": (
                f"Governed by {m_prof['planet']} (Mulank {mulank}), they are {m_prof['nature']}. "
                f"Chaldean Namank {namank} ({n_prof['planet']}) shapes their outer impression ({n_prof['first_impression']}), "
                f"while Bhagyank {bhagyank_display} ({b_prof['planet']}) directs destiny."
            ),
            "strengths": m_prof["strengths"],
            "challenges": m_prof["challenges"],
            "recommended_careers": m_prof["career"],
            "health_focus": m_prof["health_focus"],
            "basis": f"Mulank {mulank} (day {day}), Bhagyank {bhagyank_display} (full DOB {dob}), and Chaldean Namank {namank} ('{name}').",
        },
        "predictions": {
            "core_nature": {
                "title": f"Birth Number {mulank} — {m_prof['archetype']}",
                "plain": f"Your day-of-birth number ({mulank}) makes you {m_prof['nature']}.",
                "astro": f"Mulank {mulank} is ruled by {m_prof['planet']}, making you {m_prof['nature']}.",
                "basis": f"Day of birth ({day}) reduced to single digit {mulank}.",
            },
            "life_path": {
                "title": f"Life Path {bhagyank_display} — {b_prof['archetype']}",
                "plain": f"Your overall life direction ({bhagyank_display}) leads you toward {b_prof['career']}.",
                "astro": f"Bhagyank {bhagyank_display} (ruled by {b_prof['planet']}) shapes long-term destiny in {b_prof['career']}.",
                "basis": f"Full birth date ({dob}) digits summed and reduced to {bhagyank_display}.",
            },
            "relationships": {
                "title": "Relationships & Compatibility",
                "plain": f"In close bonds, you are {m_prof['relationships']}. You gel best with numbers {', '.join(map(str, m_prof['lucky_numbers']))}.",
                "astro": f"Under {m_prof['planet']} (Mulank {mulank}), you are {m_prof['relationships']}. Harmonious numbers: {', '.join(map(str, m_prof['lucky_numbers']))}.",
                "basis": f"Mulank {mulank} ({m_prof['planet']}) and Bhagyank {bhagyank_display} ({b_prof['planet']}) compatibility table.",
            },
            "name_vibration": {
                "title": f"Name Number {namank} ({'Harmonious' if name_harmonizes else 'Neutral / Adjustable'})",
                "plain": (
                    f"Your name '{name}' vibrates at number {namank}, which "
                    + (
                        "naturally supports your birth and life-path numbers."
                        if name_harmonizes
                        else "carries a distinct energy from your birth number—consistent effort keeps it balanced."
                    )
                ),
                "astro": (
                    f"Chaldean Namank {namank} ({n_prof['planet']}) "
                    + (
                        f"harmonizes with Mulank {mulank} ({m_prof['planet']}) and Bhagyank {bhagyank_display}."
                        if name_harmonizes
                        else f"brings {n_prof['planet']} energy alongside Mulank {mulank} ({m_prof['planet']})."
                    )
                ),
                "basis": f"Chaldean letter-value sum of '{name}' ({name_sum}) reduced to {namank}.",
            },
            "personal_year_forecast": {
                "title": f"{current_year} Forecast — Personal Year {personal_year}",
                "plain": f"{current_year} is a Personal Year {personal_year} for you—focusing on {py_prof['year_theme']}.",
                "astro": f"Personal Year {personal_year} (ruled by {py_prof['planet']}) emphasizes {py_prof['year_theme']}.",
                "basis": f"Birth day ({day}) + birth month ({month}) + {current_year} reduced to {personal_year}.",
            },
        },
    }
