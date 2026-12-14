"""Prewritten interpretation text. No per-report generation.

Wording for the sample chart is the Mabonx prototype library. Every other
number, type, authority, and profile has a fixed paragraph in the same voice.
"""

from __future__ import annotations

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
ELEMENT = ["Fire", "Earth", "Air", "Water"]
SIGN_FILL = {
    "Aries": "#A33B4C", "Taurus": "#5E8A4A", "Gemini": "#E6C229", "Cancer": "#6FA0C8",
    "Leo": "#E15A45", "Virgo": "#E8A06A", "Libra": "#D98BB5", "Scorpio": "#1B1B1B",
    "Sagittarius": "#6C5CE7", "Capricorn": "#C5D0C2", "Aquarius": "#3E92C4", "Pisces": "#7E9A72",
}
SIGN_INK = {"Gemini": "#3A2A00", "Virgo": "#3A2A00", "Capricorn": "#1F140F", "Libra": "#3A2A00"}
EL_COLOR = {"Fire": "#C8553D", "Earth": "#6E8B5A", "Air": "#D9A441", "Water": "#4C7FA8"}
PLANET_GLYPH = {
    "Sun": "☉", "Moon": "☽", "Rising": "AC", "Mercury": "☿", "Venus": "♀", "Mars": "♂",
    "Jupiter": "♃", "Saturn": "♄", "Uranus": "♅", "Neptune": "♆", "Pluto": "♇",
    "North Node": "☊", "Chiron": "⚷", "Lilith": "⚸",
}
PLANET_CORE = {
    "Sun": "your core identity, vitality and the purpose you grow into",
    "Moon": "your emotional needs, instincts and what makes you feel safe",
    "Rising": "the way you meet the world and the first impression you give",
    "Mercury": "how you think, learn and put things into words",
    "Venus": "how you love, what you value and what you find beautiful",
    "Mars": "your drive, desire and the way you go after what you want",
    "Jupiter": "where you grow, find optimism and look for meaning",
    "Saturn": "where you build discipline, face limits and earn mastery",
    "Uranus": "where you break patterns and need freedom and originality",
    "Neptune": "where you dream, idealize and sense what is beneath the surface",
    "Pluto": "where you go through deep transformation and reclaim your power",
    "North Node": "the direction your growth keeps pulling you toward",
    "Chiron": "the tender spot that becomes your gift once you understand it",
    "Lilith": "your raw, unfiltered side and what you refuse to water down",
}
SIGN_STYLE = [
    "boldly, directly and with a pioneer’s spark",
    "steadily, sensually and with patient persistence",
    "curiously, quickly and through conversation",
    "protectively, intuitively and with deep feeling",
    "warmly, proudly and with creative flair",
    "carefully, analytically and in service of improvement",
    "diplomatically, gracefully and in search of balance",
    "intensely, privately and with a drive to reach the truth",
    "freely, optimistically and in search of meaning",
    "seriously, strategically and with long term discipline",
    "independently, inventively and with an eye on the future",
    "gently, imaginatively and by absorbing the mood around you",
]
HOUSE_AREA = [
    "your identity, body and the way you start things",
    "money, possessions and self worth",
    "communication, learning and your everyday surroundings",
    "home, family and your emotional roots",
    "creativity, play, romance and self expression",
    "daily work, routines and health",
    "committed partnerships and one to one relationships",
    "shared resources, intimacy, trust and transformation",
    "beliefs, higher learning, travel and the search for meaning",
    "career, reputation and public direction",
    "friends, groups and future hopes",
    "solitude, the subconscious and what happens behind the scenes",
]
HOUSE_NAME = [
    "Self", "Resources", "Communication", "Roots", "Creativity", "Work and health",
    "Partnership", "Depth and sharing", "Meaning", "Career", "Community", "The hidden",
]

BIG3 = {
    "Sun": "Your Sun in Gemini sits in the 8th house. Gemini asks you to stay curious, talk things through and connect ideas other people keep separate. In the 8th house that curiosity heads for the deep end: psychology, shared money, secrets and why people really do what they do. You lose interest in small talk fast and light up when a conversation turns honest. Your growth edge is committing to one thread instead of scattering your energy across ten.",
    "Moon": "Your Moon in Pisces in the 5th house means you feel through the whole atmosphere and absorb the mood of a room before anyone speaks. The 5th house turns that sensitivity into play, romance and creative expression. You recharge through making things, music, daydreaming and easy affection, and you need quiet time to wash off other people’s emotions. Comfort for you is soft, imaginative and unhurried.",
    "Rising": "With Scorpio rising you come across as composed, magnetic and a little hard to read. People sense depth before you say a word. You observe first, decide who has earned your trust, then commit completely. Pluto, the modern ruler of your chart, sits in your 1st house too, which doubles the intensity. Mars, the traditional ruler, sits in Aries in the 6th house, so protective energy often turns into excellent work.",
}
JANE_IN_SHORT = "Earth and Water lead (4 each), with most planets in Cardinal signs: you initiate, but you feel your way in. A Saturn, Uranus and Neptune stellium in Capricorn sits in your 3rd house of communication."

HD_TYPE = {
    "Manifestor": {
        "strategy": "To inform", "signature": "Peace", "notself": "Anger",
        "short": "You are built to initiate. Your energy does not run on a steady sacral motor, so it arrives in bursts when something moves you and then rests. You are meant to start things on your own authority and then tell the people your actions will affect.",
        "experiment": "Before your next big move, send one short message to the people it affects, then do it. Notice how much less friction you feel.",
    },
    "Generator": {
        "strategy": "To respond", "signature": "Satisfaction", "notself": "Frustration",
        "short": "You are built to respond. Your sacral energy is a steady motor that lights up when something is right and goes quiet when it is not. Wait for life to bring you something to answer, then trust the gut sound before you commit.",
        "experiment": "For one decision this week, say the option out loud and wait for the gut response before you explain it. Follow the first yes or no.",
    },
    "Manifesting Generator": {
        "strategy": "To respond, then inform", "signature": "Satisfaction", "notself": "Frustration",
        "short": "You are a Generator with a manifesting spark. Respond first, then move, and tell the people your pace will affect. Your energy is powerful when the gut has said yes and frustrating when you push a start from the mind.",
        "experiment": "Wait for a real cue, answer from the gut, then send one sentence about what you are about to do before you skip ahead.",
    },
    "Projector": {
        "strategy": "Wait for the invitation", "signature": "Success", "notself": "Bitterness",
        "short": "You are here to guide energy, not to run on a sacral motor of your own. Recognition and an honest invitation open the door. When you are seen for what you are good at, your insight lands.",
        "experiment": "This week, wait to be asked before you offer a fix. Notice whose invitation feels clean, and let one unasked opinion stay unsaid.",
    },
    "Reflector": {
        "strategy": "Wait a lunar cycle", "signature": "Surprise", "notself": "Disappointment",
        "short": "You sample the room you are in. With no defined centers, clarity comes from watching a question across a full lunar cycle, about 28 days, in more than one place.",
        "experiment": "Write the decision down and revisit it in a different room every few days for a month. Keep the answer that still feels like you at the end.",
    },
}
HD_AUTH = {
    "Emotional": "You make your best decisions over time. Your emotions move in a wave, high and low, and clarity sits somewhere on the far side of it. Do not decide at the peak of excitement or the bottom of a mood. Sleep on it, feel it out for a few days, and wait until the answer stays steady.",
    "Sacral": "You decide in the moment, from the gut. A sound, a lean, a yes or a no arrives before the mind builds a case. Offer yourself a real option out loud and trust the first response. The explanation that shows up afterward is not the decision.",
    "Splenic": "You decide in the now. Splenic awareness speaks once, quietly, about health, safety, and timing, and it does not repeat itself to convince you. Practice trusting the first hit about what to keep and what to leave.",
    "Ego": "You decide from willpower and from what you actually have the heart to promise. If you have to talk yourself into wanting it, it is not a yes. Make fewer promises, and keep the ones your will is truly behind.",
    "Self-projected": "You decide by hearing yourself. Talk the options through with someone who can listen without fixing them, and notice which direction sounds like you. The words that feel like home are the decision.",
    "Mental / environmental": "You decide by sounding it out in the right place, with the right people, and noticing where you stay consistent. The room you are in is part of the answer. Do not force a conclusion alone in a place that feels off.",
    "Lunar": "You decide over a lunar cycle. Sample the question for about 28 days, in different places and with different people, and watch what stays true when the Moon has gone all the way around.",
}
HD_PROFILE = {
    "1/3": "Line 1 studies until the foundation feels solid, and line 3 learns by trying things and bumping into what does not work. You need both a private dive into the facts and permission to experiment without calling the misses failures.",
    "1/4": "Line 1 wants a secure base of knowledge, and line 4 shares it through a close network. Go deep first, then let the right people hear what you found. Opportunity tends to arrive through friendship, not a cold room.",
    "2/4": "Line 2 has a natural ease that shows up when you are left alone, and line 4 needs a trusted circle to call it out. Protect your alone time, and let invitations come from people who already know you.",
    "2/5": "Line 2 gives you a natural talent that works best when you are left alone to enjoy it, with others calling it out of you. Line 5 means people project big expectations onto you and look to you to fix things. The balance is to stay selective about which requests deserve your energy and to protect your private time.",
    "3/5": "Line 3 learns by lived trial, and line 5 draws projections from people who want a solution. Your experiments are useful when you choose them, and costly when you feel cast as the rescuer. Keep the tests, and be picky about the role.",
    "3/6": "Line 3 spends the early chapters trying things on, and line 6 watches from a little above the fray, especially later in life. The bumps are research. Over time you become a witness who can name what actually holds.",
    "4/6": "Line 4 is fed by friendship and a stable network, and line 6 grows into a role-model view after a more experimental first act. Invest in your people, and let the longer view arrive without forcing it.",
    "4/1": "This is a fixed, bridging profile. Line 4 stays close to a network, and line 1 needs the foundation under it to be real. You influence people you already know, and you do it best when you have studied the ground you stand on.",
    "5/1": "Line 5 carries other people’s projections, and line 1 needs the practical base that makes those expectations survivable. Let people see you, and only step into the fixer role when you actually know the material.",
    "5/2": "Line 5 is asked to solve things for others, and line 2 needs retreat in order to stay gifted. Be selective about which projections you accept, and disappear into your own time before you answer the next call.",
    "6/2": "Line 6 watches the long arc, and line 2 needs solitude for the natural gift to stay alive. You are not here to be on call. You are here to see clearly, then share it when you are actually ready.",
    "6/3": "Line 6 holds the longer view, and line 3 keeps life experimental. Even the wise chapter includes trial and adjustment. Treat the mess as information, and let your perspective be earned rather than performed.",
}
HD_CENTERS = {
    "head": ("Head", "Inspiration and mental pressure",
             "Defined: your questions and inspirations have a consistent pressure of their own.",
             "Open: you pick up other people’s questions. Not every question is yours to answer."),
    "ajna": ("Ajna", "Conceptualizing and certainty",
             "Defined: you have a reliable way of thinking things through.",
             "Open: you can see many points of view. Do not feel pressure to be certain on schedule."),
    "throat": ("Throat", "Expression and manifestation",
               "Defined: you have a consistent voice and a reliable way of speaking up.",
               "Open: your voice changes with the room. Wait for the right moment, and don’t force a performance."),
    "g": ("G Center", "Identity, love and direction",
          "Defined: a steady sense of who you are and where you are heading.",
          "Open: identity and direction are fluid. The right place and the right people help you find them."),
    "heart": ("Heart", "Willpower and self worth",
              "Defined: you have a consistent will, and promises you make from it tend to hold.",
              "Open: you do not have to prove yourself. Beware of promises made to win approval."),
    "sacral": ("Sacral", "Life force and response",
               "Defined: you have sustainable energy for the work your gut says yes to.",
               "Open: your energy is borrowed. Rest before you are exhausted."),
    "solarplexus": ("Solar Plexus", "Emotion and sensitivity",
                    "Defined: your emotional wave is your own, and it is your decision making guide.",
                    "Open: you amplify the feelings around you. Give a mood a day before you treat it as yours."),
    "spleen": ("Spleen", "Intuition, health and survival",
               "Defined: you have a steady instinct for what is healthy and timely.",
               "Open: you take in other people’s fears. Hold on to what is truly yours."),
    "root": ("Root", "Pressure and drive",
             "Defined: you carry a consistent drive that can push work forward.",
             "Open: you absorb pressure from your surroundings. Slow down when you feel rushed."),
}
CROSS_TXT = "A Right Angle cross points to a personal path: you are here to live your own process more than to carry a group theme. Your Sun and Earth gates, 12 and 11, ask you to be careful and selective with ideas, while the Design gates 36 and 6 mean you learn through emotional experience and honest friction. Together: protect your inner world, share what you have tested, and let experience refine your voice."
ANGLE_BLURB = {
    "Right Angle": "a personal path, lived through your own process more than a group role",
    "Juxtaposition": "a fixed, bridging theme that stays steady while life moves around it",
    "Left Angle": "a transpersonal path that meets other people and is shaped by those meetings",
}
GATE_NAME = {
    1: "Self expression", 2: "Direction", 3: "Ordering", 4: "Answers", 5: "Rhythm", 6: "Friction",
    7: "Leading", 8: "Contribution", 9: "Focus", 10: "Behavior", 11: "Ideas", 12: "Caution",
    13: "Listening", 14: "Resources", 15: "Extremes", 16: "Skill", 17: "Opinion", 18: "Correction",
    19: "Wanting", 20: "Now", 21: "Control", 22: "Grace", 23: "Insight", 24: "Return",
    25: "Innocence", 26: "Persuasion", 27: "Caring", 28: "Purpose", 29: "Commitment", 30: "Desire",
    31: "Influence", 32: "Continuity", 33: "Retreat", 34: "Power", 35: "Progress", 36: "Experience",
    37: "Community", 38: "Tenacity", 39: "Provocation", 40: "Rest", 41: "Imagination", 42: "Completion",
    43: "Breakthrough", 44: "Pattern sense", 45: "Leadership", 46: "Embodiment", 47: "Reflection",
    48: "Depth", 49: "Principles", 50: "Values", 51: "Shock", 52: "Stillness", 53: "Beginnings",
    54: "Ambition", 55: "Spirit", 56: "Story", 57: "Intuition", 58: "Vitality", 59: "Closeness",
    60: "Limits", 61: "Mystery", 62: "Detail", 63: "Doubt", 64: "Imagery",
}

NUM = {
    1: ("Initiative", "independence, leadership, a fresh start and the courage to go first"),
    2: ("Partnership", "cooperation, patience, sensitivity and diplomacy"),
    3: ("Expression", "creativity, communication, joy and social ease"),
    4: ("Structure", "discipline, reliability, practical building and patient work"),
    5: ("Freedom", "change, adventure, adaptability and learning through experience"),
    6: ("Care", "responsibility, family, beauty, healing and harmony"),
    7: ("Insight", "analysis, solitude, spirituality and the search for truth"),
    8: ("Power", "ambition, authority, money skills and results in the material world"),
    9: ("Compassion", "completion, generosity, big picture thinking and letting go"),
    11: ("Illumination", "a master number: heightened intuition, inspiration and sensitivity"),
    22: ("Master builder", "a master number: large scale practical vision"),
    33: ("Master teacher", "a master number: devoted, healing service"),
}
NUM_LONG = {
    "lifepath": {4: "Life Path 4 is the Builder. Your path is about constructing something solid and lasting, one dependable step at a time. You have a natural eye for what works, a strong sense of fairness and the patience that most people lack. Because your path total passes through 13, a karmic debt number (13/4), the lesson is about honest effort: avoiding shortcuts, finishing what you start and building slowly. The reward is a life with real foundations."},
    "expression": {8: "Expression 8 is the number of authority and results. Your full birth name carries leadership, organizational talent and a feel for money and influence. You are meant to manage resources, people or projects. The challenge is balance: power works best when it serves something beyond status."},
    "soul": {5: "Soul Urge 5 is the quiet motivation behind your choices: freedom, variety and experience. Underneath the practical surface you want room to move, new places, new ideas and the feeling that nothing has you boxed in."},
    "personality": {3: "Personality 3 is how others see you: warm, witty and expressive. People find you easy to talk to, even if your inner world is more private than it looks."},
    "birthday": {6: "Birthday 6 is a talent number: you are a natural at caring for people and making a place feel beautiful and safe. People bring you their problems."},
    "attitude": {3: "Attitude 3 (month plus day) describes your first reaction to events: with humor, words and a bit of charm."},
    "maturity": {3: "Maturity 3 (Life Path plus Expression) shows who you are growing into after about age 35: more creative, more expressive and lighter."},
    "balance": {1: "Balance 1 (from your initials) is your tool for tough moments: stop, take the lead and make one clear decision instead of waiting to be rescued."},
}
HIDDEN_5 = "The digit 5 appears five times in your name, far more than any other. This is a hidden passion for change, travel and freedom that quietly pulls on your choices."
LESSON_TXT = {
    2: "No 2 in your name: practice patience, receiving help and working as a team.",
    8: "No 8 in your name: practice confidence with money, boundaries and follow through.",
}
DEBT_TXT = {
    13: "Karmic Debt 13/4: a theme of hard work and avoiding shortcuts. In a symbolic reading it asks you to commit to steady effort and to resist the pull toward distraction. It is a growth theme, not a prediction.",
    14: "Karmic Debt 14/5: a theme of freedom used with care. In a symbolic reading it asks you to let change move you without abandoning what you have already promised. It is a growth theme, not a prediction.",
    16: "Karmic Debt 16/7: a theme of pride and humility in the search for insight. In a symbolic reading it asks you to let what you know stay useful to other people, not only impressive. It is a growth theme, not a prediction.",
    19: "Karmic Debt 19/1: a theme of standing on your own without refusing help. In a symbolic reading it asks you to lead without isolating yourself. It is a growth theme, not a prediction.",
}
PY_TXT = {
    1: "A new cycle begins. Plant seeds, start the project, make the decision you have been circling.",
    2: "A patient year of partnership, listening and small steady progress. Let things ripen.",
    3: "A creative, social year. Express yourself, share your work and enjoy people.",
    4: "A foundation year. Build systems, handle paperwork, strengthen health and finances. Not glamorous, deeply productive.",
    5: "A year of change and movement. Travel, new experiences and surprising openings. Stay flexible.",
    6: "A year of home, family, love and responsibility. Relationships deepen and commitments are made.",
    7: "A year of reflection. Study, rest, research and spiritual or inner work. Less pushing, more listening.",
    8: "A year of results, money and authority. Step into leadership and be rewarded for effort.",
    9: "A year of completion. Release what is finished and prepare for a new nine year cycle.",
}


def ordinal(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _generic(kind: str, n: int) -> str:
    title, meaning = NUM[n]
    master = " It is a master number, so it is kept whole rather than reduced." if n in (11, 22, 33) else ""
    if kind == "lifepath":
        return f"Life Path {n} is {title}. Your path is about {meaning}.{master}"
    if kind == "expression":
        return f"Expression {n} is {title}. Your full birth name carries {meaning}.{master}"
    if kind == "soul":
        return f"Soul Urge {n} is the quiet motivation under your choices: {meaning}.{master}"
    if kind == "personality":
        return f"Personality {n} is how other people meet you at first: through {meaning}.{master}"
    if kind == "birthday":
        return f"Birthday {n} is a talent you brought in on the day you were born: {meaning}.{master}"
    if kind == "attitude":
        return f"Attitude {n} is your first reaction to events: {meaning}.{master}"
    if kind == "maturity":
        return f"Maturity {n} describes who you grow into, especially after about age 35: more of {meaning}.{master}"
    if kind == "balance":
        return f"Balance {n}, from your initials, is the tool you reach for in a hard moment: {meaning}.{master}"
    return f"{title}: {meaning}."


def number_text(kind: str, n: int, num: dict, day: int) -> str:
    special = NUM_LONG.get(kind, {}).get(n)
    if kind == "lifepath" and n == 4 and num["lp_parts"][3] == 13:
        return special
    if kind == "expression" and n == 8:
        return special
    if kind == "soul" and n == 5:
        text = special
        if 11 in num["su_parts"]:
            text += " One name’s vowels also sum to 11, a master part that adds a layer of intuition."
        return text
    if kind == "personality" and n == 3:
        return special
    if kind == "birthday" and n == 6 and day in (6, 15, 24):
        if day == 15:
            return "Birthday 6 (born on the 15th) is a talent number: you are a natural at caring for people and making a place feel beautiful and safe. People bring you their problems."
        return special
    if kind == "attitude" and n == 3:
        return special
    if kind == "maturity" and n == 3 and num["lifepath"] == 4 and num["expression"] == 8:
        return special + " The strictness of 4 and the power of 8 soften into a voice you enjoy using."
    if kind == "balance" and n == 1:
        return special
    return _generic(kind, n)


def placement_text(planet: str, sign: str, house: int | None, positions: dict) -> str:
    if planet == "Rising" and house is None:
        return "Rising needs an exact birth time. Without it we do not assign an ascendant or a house, and we do not guess one from noon."
    idx = SIGNS.index(sign)
    if house and planet in ("Sun", "Moon") and (sign, house) == {"Sun": ("Gemini", 8), "Moon": ("Pisces", 5)}[planet]:
        sentences = BIG3[planet].split(". ")
        return ". ".join(sentences[:3]) + "."
    if planet == "Rising" and sign == "Scorpio" and house == 1:
        pluto = positions.get("Pluto") or {}
        mars = positions.get("Mars") or {}
        sentences = BIG3["Rising"].split(". ")
        count = 3 if pluto.get("house") == 1 and pluto.get("sign") == "Scorpio" and mars.get("sign") == "Aries" and mars.get("house") == 6 else 2
        return ". ".join(sentences[:count]) + "."
    core = PLANET_CORE[planet]
    style = SIGN_STYLE[idx]
    if not house:
        extra = ""
        if planet == "Moon":
            extra = " Without a birth time the Moon’s degree, and sometimes its sign, can shift, so treat the sign as a sketch if you were born near a sign change."
        return f"Your {planet} is {core}. In {sign} it works {style}.{extra} The house needs a birth time."
    text = f"Your {planet} is {core}. In {sign} it works {style}. In the {ordinal(house)} house it is focused on {HOUSE_AREA[house - 1]}."
    item = positions.get(planet) or {}
    if item.get("retro"):
        text += " It is retrograde, so this theme turns inward and works on its own timeline."
    return text


def in_short(chart: dict) -> str:
    el = chart["elements"]
    st = chart["stellium"]["signs"]
    houses = chart["stellium"]["houses"]
    if (
        el == {"Fire": 1, "Earth": 4, "Air": 2, "Water": 4}
        and st.get("Capricorn") == ["Saturn", "Uranus", "Neptune"]
        and houses.get(3) == ["Saturn", "Uranus", "Neptune"]
    ):
        return JANE_IN_SHORT
    ranked = sorted(el, key=el.get, reverse=True)
    lead = f"{ranked[0]} and {ranked[1]} lead ({el[ranked[0]]} and {el[ranked[1]]})" if el[ranked[1]] else f"{ranked[0]} leads ({el[ranked[0]]})"
    mods = chart["modalities"]
    top_m = max(mods, key=mods.get)
    bits = [f"{lead}. {top_m} is the strongest modality, so that is the pace you use most often."]
    if st:
        for sign, names in st.items():
            where = ""
            for house, hnames in houses.items():
                if hnames == names:
                    where = f" in the {ordinal(house)} house"
            bits.append(f"{', '.join(names)} share {sign}{where}.")
    if not chart["time_known"]:
        bits.append("Rising is left out of this count because the birth time is unknown.")
    return " ".join(bits)


def cross_text(hd: dict) -> str:
    cross = hd.get("cross")
    if not cross:
        return "The incarnation cross changes depending on the exact time, so it needs a birth time. We do not pick one."
    p, d = cross["p"], cross["d"]
    if p == [12, 11] and d == [36, 6] and hd.get("angle") == "Right Angle":
        return CROSS_TXT
    angle = hd.get("angle") or "This"
    gate_list = ", ".join(f"{g} ({GATE_NAME[g]})" for g in (p + d))
    return (
        f"A {angle} cross ({p[0]}/{p[1]} | {d[0]}/{d[1]}) is {ANGLE_BLURB.get(angle, 'a life theme to reflect on')}. "
        f"Personality Sun and Earth, then Design Sun and Earth: {gate_list}."
    )


def debt_text(debts: list) -> str:
    if not debts:
        return "No karmic debt number (13, 14, 16, or 19) showed up in the core totals. That is not a missing piece. It simply means those particular themes are not in this arithmetic."
    return " ".join(DEBT_TXT[n] for _, n in debts if n in DEBT_TXT)
