"""Vedic astrology constants: signs, nakshatras, planets, and Ashtakoota tables."""

SIGNS = [
    {"id": 0, "name": "Aries", "sanskrit": "Mesha", "lord": "Mars", "element": "Fire", "quality": "Movable", "symbol": "♈"},
    {"id": 1, "name": "Taurus", "sanskrit": "Vrishabha", "lord": "Venus", "element": "Earth", "quality": "Fixed", "symbol": "♉"},
    {"id": 2, "name": "Gemini", "sanskrit": "Mithuna", "lord": "Mercury", "element": "Air", "quality": "Dual", "symbol": "♊"},
    {"id": 3, "name": "Cancer", "sanskrit": "Karka", "lord": "Moon", "element": "Water", "quality": "Movable", "symbol": "♋"},
    {"id": 4, "name": "Leo", "sanskrit": "Simha", "lord": "Sun", "element": "Fire", "quality": "Fixed", "symbol": "♌"},
    {"id": 5, "name": "Virgo", "sanskrit": "Kanya", "lord": "Mercury", "element": "Earth", "quality": "Dual", "symbol": "♍"},
    {"id": 6, "name": "Libra", "sanskrit": "Tula", "lord": "Venus", "element": "Air", "quality": "Movable", "symbol": "♎"},
    {"id": 7, "name": "Scorpio", "sanskrit": "Vrishchika", "lord": "Mars", "element": "Water", "quality": "Fixed", "symbol": "♏"},
    {"id": 8, "name": "Sagittarius", "sanskrit": "Dhanu", "lord": "Jupiter", "element": "Fire", "quality": "Dual", "symbol": "♐"},
    {"id": 9, "name": "Capricorn", "sanskrit": "Makara", "lord": "Saturn", "element": "Earth", "quality": "Movable", "symbol": "♑"},
    {"id": 10, "name": "Aquarius", "sanskrit": "Kumbha", "lord": "Saturn", "element": "Air", "quality": "Fixed", "symbol": "♒"},
    {"id": 11, "name": "Pisces", "sanskrit": "Meena", "lord": "Jupiter", "element": "Water", "quality": "Dual", "symbol": "♓"},
]

NAKSHATRAS = [
    {"id": 0, "name": "Ashwini", "lord": "Ketu", "deity": "Ashwini Kumaras", "gan": "Deva", "yoni": "Horse", "yoni_gender": "M", "nadi": "Adi", "syllables": ["Chu", "Che", "Cho", "La"]},
    {"id": 1, "name": "Bharani", "lord": "Venus", "deity": "Yama", "gan": "Manushya", "yoni": "Elephant", "yoni_gender": "M", "nadi": "Madhya", "syllables": ["Lee", "Lu", "Le", "Lo"]},
    {"id": 2, "name": "Krittika", "lord": "Sun", "deity": "Agni", "gan": "Rakshasa", "yoni": "Sheep", "yoni_gender": "F", "nadi": "Antya", "syllables": ["A", "Ee", "U", "E"]},
    {"id": 3, "name": "Rohini", "lord": "Moon", "deity": "Brahma", "gan": "Manushya", "yoni": "Serpent", "yoni_gender": "M", "nadi": "Antya", "syllables": ["O", "Va", "Vi", "Vu"]},
    {"id": 4, "name": "Mrigashira", "lord": "Mars", "deity": "Soma", "gan": "Deva", "yoni": "Serpent", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Ve", "Vo", "Ka", "Ki"]},
    {"id": 5, "name": "Ardra", "lord": "Rahu", "deity": "Rudra", "gan": "Manushya", "yoni": "Dog", "yoni_gender": "F", "nadi": "Adi", "syllables": ["Ku", "Gha", "Ng", "Chha"]},
    {"id": 6, "name": "Punarvasu", "lord": "Jupiter", "deity": "Aditi", "gan": "Deva", "yoni": "Cat", "yoni_gender": "F", "nadi": "Adi", "syllables": ["Ke", "Ko", "Ha", "Hi"]},
    {"id": 7, "name": "Pushya", "lord": "Saturn", "deity": "Brihaspati", "gan": "Deva", "yoni": "Sheep", "yoni_gender": "M", "nadi": "Madhya", "syllables": ["Hu", "He", "Ho", "Da"]},
    {"id": 8, "name": "Ashlesha", "lord": "Mercury", "deity": "Sarpa", "gan": "Rakshasa", "yoni": "Cat", "yoni_gender": "M", "nadi": "Antya", "syllables": ["Di", "Du", "De", "Do"]},
    {"id": 9, "name": "Magha", "lord": "Ketu", "deity": "Pitris", "gan": "Rakshasa", "yoni": "Rat", "yoni_gender": "M", "nadi": "Antya", "syllables": ["Ma", "Mi", "Mu", "Me"]},
    {"id": 10, "name": "Purva Phalguni", "lord": "Venus", "deity": "Bhaga", "gan": "Manushya", "yoni": "Rat", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Mo", "Ta", "Ti", "Tu"]},
    {"id": 11, "name": "Uttara Phalguni", "lord": "Sun", "deity": "Aryaman", "gan": "Manushya", "yoni": "Cow", "yoni_gender": "M", "nadi": "Adi", "syllables": ["Te", "To", "Pa", "Pi"]},
    {"id": 12, "name": "Hasta", "lord": "Moon", "deity": "Savitr", "gan": "Deva", "yoni": "Buffalo", "yoni_gender": "F", "nadi": "Adi", "syllables": ["Pu", "Sha", "Na", "Tha"]},
    {"id": 13, "name": "Chitra", "lord": "Mars", "deity": "Vishwakarma", "gan": "Rakshasa", "yoni": "Tiger", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Pe", "Po", "Ra", "Ri"]},
    {"id": 14, "name": "Swati", "lord": "Rahu", "deity": "Vayu", "gan": "Deva", "yoni": "Buffalo", "yoni_gender": "M", "nadi": "Antya", "syllables": ["Ru", "Re", "Ro", "Ta"]},
    {"id": 15, "name": "Vishakha", "lord": "Jupiter", "deity": "Indragni", "gan": "Rakshasa", "yoni": "Tiger", "yoni_gender": "M", "nadi": "Antya", "syllables": ["Ti", "Tu", "Te", "To"]},
    {"id": 16, "name": "Anuradha", "lord": "Saturn", "deity": "Mitra", "gan": "Deva", "yoni": "Deer", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Na", "Ni", "Nu", "Ne"]},
    {"id": 17, "name": "Jyeshtha", "lord": "Mercury", "deity": "Indra", "gan": "Rakshasa", "yoni": "Deer", "yoni_gender": "M", "nadi": "Adi", "syllables": ["No", "Ya", "Yi", "Yu"]},
    {"id": 18, "name": "Mula", "lord": "Ketu", "deity": "Nirriti", "gan": "Rakshasa", "yoni": "Dog", "yoni_gender": "M", "nadi": "Adi", "syllables": ["Ye", "Yo", "Bha", "Bhi"]},
    {"id": 19, "name": "Purva Ashadha", "lord": "Venus", "deity": "Apas", "gan": "Manushya", "yoni": "Monkey", "yoni_gender": "M", "nadi": "Madhya", "syllables": ["Bhu", "Dha", "Pha", "Dha"]},
    {"id": 20, "name": "Uttara Ashadha", "lord": "Sun", "deity": "Vishwadevas", "gan": "Manushya", "yoni": "Mongoose", "yoni_gender": "M", "nadi": "Antya", "syllables": ["Bhe", "Bho", "Ja", "Ji"]},
    {"id": 21, "name": "Shravana", "lord": "Moon", "deity": "Vishnu", "gan": "Deva", "yoni": "Monkey", "yoni_gender": "F", "nadi": "Antya", "syllables": ["Ju", "Je", "Jo", "Gha"]},
    {"id": 22, "name": "Dhanishta", "lord": "Mars", "deity": "Vasus", "gan": "Rakshasa", "yoni": "Lion", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Ga", "Gi", "Gu", "Ge"]},
    {"id": 23, "name": "Shatabhisha", "lord": "Rahu", "deity": "Varuna", "gan": "Rakshasa", "yoni": "Horse", "yoni_gender": "F", "nadi": "Adi", "syllables": ["Go", "Sa", "Si", "Su"]},
    {"id": 24, "name": "Purva Bhadrapada", "lord": "Jupiter", "deity": "Aja Ekapada", "gan": "Manushya", "yoni": "Lion", "yoni_gender": "M", "nadi": "Adi", "syllables": ["Se", "So", "Da", "Di"]},
    {"id": 25, "name": "Uttara Bhadrapada", "lord": "Saturn", "deity": "Ahir Budhnya", "gan": "Manushya", "yoni": "Cow", "yoni_gender": "F", "nadi": "Madhya", "syllables": ["Du", "Tha", "Jha", "Da"]},
    {"id": 26, "name": "Revati", "lord": "Mercury", "deity": "Pushan", "gan": "Deva", "yoni": "Elephant", "yoni_gender": "F", "nadi": "Antya", "syllables": ["De", "Do", "Cha", "Chi"]},
]

# Vimshottari Dasha sequence and years (total = 120 years)
DASHA_SEQUENCE = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]

DASHA_YEARS = dict(DASHA_SEQUENCE)

PLANET_META = {
    "Sun": {"abbr": "Su", "sanskrit": "Surya", "exalted": 0, "debilitated": 6, "own": [4], "nature": "Malefic", "combust_deg": 0},
    "Moon": {"abbr": "Mo", "sanskrit": "Chandra", "exalted": 1, "debilitated": 7, "own": [3], "nature": "Benefic", "combust_deg": 12},
    "Mars": {"abbr": "Ma", "sanskrit": "Mangal", "exalted": 9, "debilitated": 3, "own": [0, 7], "nature": "Malefic", "combust_deg": 17},
    "Mercury": {"abbr": "Me", "sanskrit": "Budha", "exalted": 5, "debilitated": 11, "own": [2, 5], "nature": "Benefic", "combust_deg": 14},
    "Jupiter": {"abbr": "Ju", "sanskrit": "Guru", "exalted": 3, "debilitated": 9, "own": [8, 11], "nature": "Benefic", "combust_deg": 11},
    "Venus": {"abbr": "Ve", "sanskrit": "Shukra", "exalted": 11, "debilitated": 5, "own": [1, 6], "nature": "Benefic", "combust_deg": 10},
    "Saturn": {"abbr": "Sa", "sanskrit": "Shani", "exalted": 6, "debilitated": 0, "own": [9, 10], "nature": "Malefic", "combust_deg": 15},
    "Rahu": {"abbr": "Ra", "sanskrit": "Rahu", "exalted": 1, "debilitated": 7, "own": [10], "nature": "Malefic", "combust_deg": 0},
    "Ketu": {"abbr": "Ke", "sanskrit": "Ketu", "exalted": 7, "debilitated": 1, "own": [7], "nature": "Malefic", "combust_deg": 0},
}

PLANET_FRIENDS = {
    "Sun": {"friends": ["Moon", "Mars", "Jupiter"], "neutral": ["Mercury"], "enemies": ["Venus", "Saturn", "Rahu", "Ketu"]},
    "Moon": {"friends": ["Sun", "Mercury"], "neutral": ["Mars", "Jupiter", "Venus", "Saturn"], "enemies": ["Rahu", "Ketu"]},
    "Mars": {"friends": ["Sun", "Moon", "Jupiter"], "neutral": ["Venus", "Saturn"], "enemies": ["Mercury", "Rahu", "Ketu"]},
    "Mercury": {"friends": ["Sun", "Venus"], "neutral": ["Mars", "Jupiter", "Saturn"], "enemies": ["Moon"]},
    "Jupiter": {"friends": ["Sun", "Moon", "Mars"], "neutral": ["Saturn"], "enemies": ["Mercury", "Venus"]},
    "Venus": {"friends": ["Mercury", "Saturn"], "neutral": ["Mars", "Jupiter"], "enemies": ["Sun", "Moon"]},
    "Saturn": {"friends": ["Mercury", "Venus"], "neutral": ["Jupiter"], "enemies": ["Sun", "Moon", "Mars"]},
    "Rahu": {"friends": ["Mercury", "Venus", "Saturn"], "neutral": ["Jupiter"], "enemies": ["Sun", "Moon", "Mars"]},
    "Ketu": {"friends": ["Mars", "Venus", "Saturn"], "neutral": ["Mercury", "Jupiter"], "enemies": ["Sun", "Moon"]},
}

TITHIS = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya",
]

PANCHANG_YOGAS = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
    "Sukarma", "Dhriti", "Shula", "Ganda", "Vriddhi", "Dhruva",
    "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyan",
    "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla",
    "Brahma", "Indra", "Vaidhriti",
]

KARANAS = [
    "Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti",
]

# Varna of Moon signs (0=Aries .. 11=Pisces)
# Brahmin: Cancer(3), Scorpio(7), Pisces(11)
# Kshatriya: Aries(0), Leo(4), Sagittarius(8)
# Vaishya: Taurus(1), Virgo(5), Capricorn(9)
# Shudra: Gemini(2), Libra(6), Aquarius(10)
SIGN_VARNA = {
    3: "Brahmin", 7: "Brahmin", 11: "Brahmin",
    0: "Kshatriya", 4: "Kshatriya", 8: "Kshatriya",
    1: "Vaishya", 5: "Vaishya", 9: "Vaishya",
    2: "Shudra", 6: "Shudra", 10: "Shudra",
}

VARNA_RANK = {"Brahmin": 4, "Kshatriya": 3, "Vaishya": 2, "Shudra": 1}

SIGN_VASHYA = {
    0: "Chatushpada", 1: "Chatushpada", 2: "Manava", 3: "Jalachara",
    4: "Vanachara", 5: "Manava", 6: "Manava", 7: "Keeta",
    8: "Manava", 9: "Jalachara", 10: "Manava", 11: "Jalachara",
}

SIGN_REMEDIES = {
    "Mars": {
        "gemstone": "Red Coral (Moonga)",
        "day": "Tuesday",
        "color": "Red / Saffron",
        "mantra": "Om Ang Angarakaya Namah",
        "mantra_devanagari": "ॐ अं अंगारकाय नमः",
        "mantra_phonetic": "Ohm • Ung • Un-gaa-ra-kaa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Mangala (Mars), source of courage, energy, and protection.",
    },
    "Venus": {
        "gemstone": "Diamond / White Sapphire",
        "day": "Friday",
        "color": "White / Cream",
        "mantra": "Om Shum Shukraya Namah",
        "mantra_devanagari": "ॐ शुं शुक्राय नमः",
        "mantra_phonetic": "Ohm • Shum • Shuk-raa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Shukra (Venus), bestower of harmony, grace, and prosperity.",
    },
    "Mercury": {
        "gemstone": "Emerald (Panna)",
        "day": "Wednesday",
        "color": "Green",
        "mantra": "Om Bum Budhaya Namah",
        "mantra_devanagari": "ॐ बुं बुधाय नमः",
        "mantra_phonetic": "Ohm • Bum • Bu-dhaa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Budha (Mercury), giver of wisdom, clarity, and eloquence.",
    },
    "Moon": {
        "gemstone": "Pearl (Moti)",
        "day": "Monday",
        "color": "White / Silver",
        "mantra": "Om Som Somaya Namah",
        "mantra_devanagari": "ॐ सों सोमाय नमः",
        "mantra_phonetic": "Ohm • Sohm • So-maa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Chandra (Moon), bringer of emotional peace and intuition.",
    },
    "Sun": {
        "gemstone": "Ruby (Manik)",
        "day": "Sunday",
        "color": "Gold / Orange",
        "mantra": "Om Hram Hrim Hraum Sah Suryaya Namah",
        "mantra_devanagari": "ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः",
        "mantra_phonetic": "Ohm • Hraam • Hreem • Hraum • Sah • Soor-yaa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Surya (Sun), source of vitality, leadership, and inner light.",
    },
    "Jupiter": {
        "gemstone": "Yellow Sapphire (Pukhraj)",
        "day": "Thursday",
        "color": "Yellow",
        "mantra": "Om Brim Brihaspataye Namah",
        "mantra_devanagari": "ॐ बृं बृहस्पतये नमः",
        "mantra_phonetic": "Ohm • Brim • Bri-has-pa-ta-ye • Na-ma-ha",
        "mantra_meaning": "Salutations to Brihaspati (Jupiter), teacher of wisdom, fortune, and dharma.",
    },
    "Saturn": {
        "gemstone": "Blue Sapphire (Neelam)",
        "day": "Saturday",
        "color": "Navy Blue / Black",
        "mantra": "Om Sham Shanaishcharaya Namah",
        "mantra_devanagari": "ॐ शं शनैश्चराय नमः",
        "mantra_phonetic": "Ohm • Sham • Sha-nai-shcha-raa-ya • Na-ma-ha",
        "mantra_meaning": "Salutations to Shani (Saturn), grantor of discipline, patience, and steady rewards.",
    },
    "Rahu": {
        "gemstone": "Hessonite (Gomed)",
        "day": "Saturday",
        "color": "Smoky Grey / Electric Blue",
        "mantra": "Om Bhram Bhreem Bhraum Sah Rahave Namah",
        "mantra_devanagari": "ॐ भ्रां भ्रीं भ्रौं सः राहवे नमः",
        "mantra_phonetic": "Ohm • Bhraam • Bhreem • Bhraum • Sah • Raa-ha-ve • Na-ma-ha",
        "mantra_meaning": "Salutations to Rahu, transforming restless ambition into clarity and strategic vision.",
    },
    "Ketu": {
        "gemstone": "Cat's Eye (Lehsunia)",
        "day": "Tuesday",
        "color": "Earthy Brown / Saffron",
        "mantra": "Om Stram Streem Straum Sah Ketave Namah",
        "mantra_devanagari": "ॐ स्त्रां स्त्रीं स्त्रौं सः केतवे नमः",
        "mantra_phonetic": "Ohm • Straam • Streem • Straum • Sah • Ke-ta-ve • Na-ma-ha",
        "mantra_meaning": "Salutations to Ketu, awakener of spiritual insight, detachment, and inner wisdom.",
    },
}
