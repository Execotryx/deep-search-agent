"""Conservative English study-location mentions. Never infer a country from a city."""

import math
import re
from itertools import pairwise

# An extraction vocabulary, not an exhaustive registry or a geocoder.
_NAMES = """Afghanistan|Albania|Algeria|Andorra|Angola|Antigua and Barbuda|Argentina|Armenia|Australia|Austria|Azerbaijan
Bahamas|Bahrain|Bangladesh|Barbados|Belarus|Belgium|Belize|Benin|Bhutan|Bolivia|Bosnia and Herzegovina|Botswana|Brazil|Brunei|Bulgaria|Burkina Faso|Burundi
Cambodia|Cameroon|Canada|Cabo Verde|Central African Republic|Chad|Chile|China|Colombia|Comoros|Costa Rica|Croatia|Cuba|Cyprus|Czechia
Democratic Republic of the Congo|Denmark|Djibouti|Dominica|Dominican Republic
Ecuador|Egypt|El Salvador|Equatorial Guinea|Eritrea|Estonia|Eswatini|Ethiopia
Fiji|Finland|France|Gabon|Gambia|Germany|Ghana|Greece|Grenada|Guatemala|Guinea|Guinea-Bissau|Guyana
Haiti|Honduras|Hungary|Iceland|India|Indonesia|Iran|Iraq|Ireland|Israel|Italy|Ivory Coast
Jamaica|Japan|Jordan|Kazakhstan|Kenya|Kiribati|Kuwait|Kyrgyzstan
Laos|Latvia|Lebanon|Lesotho|Liberia|Libya|Liechtenstein|Lithuania|Luxembourg
Madagascar|Malawi|Malaysia|Maldives|Mali|Malta|Marshall Islands|Mauritania|Mauritius|Mexico|Micronesia|Moldova|Monaco|Mongolia|Montenegro|Morocco|Mozambique|Myanmar
Namibia|Nauru|Nepal|Netherlands|New Zealand|Nicaragua|Niger|Nigeria|North Korea|North Macedonia|Norway|Oman
Pakistan|Palau|Panama|Papua New Guinea|Paraguay|Peru|Philippines|Poland|Portugal|Qatar
Republic of the Congo|Romania|Russia|Rwanda|Saint Kitts and Nevis|Saint Lucia|Saint Vincent and the Grenadines|Samoa|San Marino|Saudi Arabia|Senegal|Serbia|Seychelles|Sierra Leone|Singapore|Slovakia|Slovenia|Solomon Islands|Somalia|South Africa|South Korea|South Sudan|Spain|Sri Lanka|Sudan|Suriname|Sweden|Switzerland|Syria
Tajikistan|Tanzania|Thailand|Timor-Leste|Togo|Tonga|Trinidad and Tobago|Tunisia|Turkey|Turkmenistan|Tuvalu
Uganda|Ukraine|United Arab Emirates|United Kingdom|United States|Uruguay|Uzbekistan|Vanuatu|Vatican City|Venezuela|Vietnam|Yemen|Zambia|Zimbabwe"""
ALIASES = {
    "US": "United States",
    "USA": "United States",
    "U.S.": "United States",
    "U.S.A.": "United States",
    "United States of America": "United States",
    "UK": "United Kingdom",
    "U.K.": "United Kingdom",
    "UAE": "United Arab Emirates",
    "Republic of Korea": "South Korea",
    "Republic of Ireland": "Ireland",
    "Czech Republic": "Czechia",
    "Türkiye": "Turkey",
    "Viet Nam": "Vietnam",
    "Russian Federation": "Russia",
    "Côte d'Ivoire": "Ivory Coast",
    "Cape Verde": "Cabo Verde",
    "São Tomé and Príncipe": "Sao Tome and Principe",
}
_names = _NAMES.replace("\n", "|").split("|") + list(ALIASES)
COUNTRY = re.compile(
    r"(?<!\w)(?:"
    + "|".join(map(re.escape, sorted(_names, key=len, reverse=True)))
    + r")(?!\w)"
)
REVIEW = re.compile(
    r"\b(?:systematic review|literature review|scoping review|meta-analysis|we reviewed|"
    r"we argue that|this commentary)\b",
    re.IGNORECASE,
)
_REGION = (
    r"(?:north|south|east|west|central|coastal|rural|urban|tropical|mainland|"
    r"northeast|southeast|northwest|southwest|[NS][EW])(?:ern)?"
)
LOCATION = re.compile(
    r"(?:\b(?:in|on|across|within|throughout|from|of|near)|[,;(]|"
    r"\b(?:study area|study site|area of (?:empirical )?analysis) (?:is|was))\s*(?:the\s+)?"
    r"(?:(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+)?"
    rf"(?:{_REGION}(?: and {_REGION})?\s+)?$",
    re.IGNORECASE,
)
STUDY = re.compile(
    r"\b(?:we|survey\w*|sites?|samples?|sampled|studied|collected|conducted|"
    r"experiment|case study|this study|carried out|assessed|measured|selected|monitored|"
    r"investigat(?:ed|es)|examined|analy[sz]ed|located|quantified|reported)\b",
    re.IGNORECASE,
)


def country(name):
    return ALIASES.get(name, name)


def terms(text):
    words = set(re.findall(r"[a-z]{4,}", text.lower())) - {
        "countries",
        "country",
        "studies",
    }
    return {word.removesuffix("s") for word in words} - {
        "from",
        "with",
        "during",
        "primary",
        "research",
        "abstract",
        "explicitly",
        "name",
        "different",
        "study",
        "location",
        "only",
        "report",
        "their",
    }


# Scope is checked against each inspected abstract, never against its title.
_SPLIT = re.compile(
    r"\b(?:and|on|of|during|among|between|in|under|across|at|near|for|within|"
    r"using|with|via|through|from|by|based on|measured with)\b|[?,;:]",
    re.IGNORECASE,
)
_FILLER = frozenset(
    [
        "can",
        "the",
        "are",
        "two",
        "use",
        "both",
        "their",
        "identify",
        "explicitly",
        "name",
        "named",
        "different",
        "countries",
        "country",
        "study",
        "studies",
        "location",
        "locations",
        "primary",
        "research",
        "report",
        "reports",
        "abstract",
        "abstracts",
        "only",
        "measured",
        "based",
        "data",
        "records",
        "methods",
        "method",
        "analysis",
        "effects",
        "effect",
        "impact",
        "impacts",
        "trends",
        "patterns",
        "relationship",
        "association",
        "influence",
    ]
)


def _stem(word):
    """Small inflection set. Keep short terms and never match arbitrary prefixes."""
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif not word.endswith(("ss", "is", "us")):
        word = word.removesuffix("s")
    if len(word) > 5 and word.endswith(("ing", "ed")):
        word = word[:-3] if word.endswith("ing") else word[:-2]
        if word[-1] == word[-2] and word[-1] in "bdfgmnprt":
            word = word[:-1]
    # Productive English noun and adjective endings. Never strip an
    # arbitrary suffix just because a prefix appears in a document.
    if len(word) > 7 and word.endswith("al"):
        word = word[:-2]
    if len(word) > 8 and word.endswith("ison"):
        word = word[:-4]
    if len(word) > 7 and word.endswith("uction"):
        word = word[:-4]
    elif len(word) > 7 and word.endswith("tion"):
        word = word.removesuffix("ion")
    if len(word) > 8 and word.endswith(("ic", "y")):
        word = word.removesuffix("ic").removesuffix("y")
    return word.removesuffix("e") if len(word) > 4 else word


def _tokens(text):
    return [
        _stem(w)
        for w in re.findall(r"[^\W\d_]{3,}", text.casefold())
        if w not in _FILLER
    ]


def _clauses(question):
    """Keep the preposition so that a restricted population retains its modifier."""
    start, marker = 0, ""
    for boundary in _SPLIT.finditer(question):
        if words := _tokens(question[start : boundary.start()]):
            yield marker, words
        start, marker = boundary.end(), boundary[0].casefold()
    if words := _tokens(question[start:]):
        yield marker, words


def facets(question):
    """Split coordinated subjects and constraints while preserving their noun heads."""
    return [words for _, words in _clauses(question)]


def covers_subject(text, question, *, for_ranking=False):
    """Keep broad matches for ranking. Require compact constraints for release."""
    clauses = list(_clauses(question))
    if not clauses:
        return False
    # The name of an initiative by itself does not establish the work undertaken.
    body = re.sub(
        r"\b(?:[A-Z][a-z]+\s+){2,}(?:Campaign|Experiment|Project|Initiative)\b",
        "",
        text,
    )
    tokens = _tokens(body)
    present = set(tokens)
    present.update(
        _stem(a + b) for a, b in re.findall(r"\b(\w+)-(\w+)\b", body.casefold())
    )
    pairs = set(pairwise(tokens)) if any(len(p) >= 3 for _, p in clauses) else set()
    for i, (marker, part) in enumerate(clauses):
        hits = set(part) & present
        # A population, setting or method is constrained by its modifier.
        # A coordinated outcome can share the subject of the preceding clause.
        constrained = i == 0 or (not for_ranking and marker != "and")
        if constrained and len(part) == 2 and not present.issuperset(part):
            return False
        if len(part) >= 3:
            # Endpoint matches alone cannot justify an omitted interior modifier.
            if (
                not for_ranking
                and part[0] in hits
                and part[-1] in hits
                and not hits.issuperset(part[1:-1])
            ):
                return False
            if len(hits) < 2 or (
                part[-1] not in hits and pairs.isdisjoint(pairwise(part))
            ):
                return False
        elif part[-1] not in hits:
            return False
    # A single shared word must not settle a multiword question.
    topic = {w for _, part in clauses for w in part}
    return len(topic & present) >= min(2, len(topic))


def applicable(text, question):
    """Require evidence for named methods, places and sampled materials."""
    # A technology by itself does not identify its operating environment.
    for setting in re.findall(
        r"\b(?:onshore|offshore|rooftop|indoor|outdoor)\b", question, re.IGNORECASE
    ):
        if setting.casefold() not in text.casefold().replace("-", ""):
            return False
    method = re.search(
        r"\b(?:based on|measured with|using) ([^?.]+)", question, re.IGNORECASE
    )
    if method:
        method_terms = terms(method[1])
        required = method_terms - _GENERIC - {"model"} or method_terms
        # A long method description needs corroboration beyond one word.
        minimum = min(len(required), 2 if len(method_terms) > 2 else 1)
        if len(required & terms(text)) < minimum:
            return False
    for place in re.findall(
        r"\b(?:at|in|within|near|across) (?:the )?([A-Z][a-z]+(?: [A-Z][a-z]+)*)\b",
        question,
    ):
        if not re.search(r"\b" + re.escape(place) + r"\b", text, re.IGNORECASE):
            return False
    # The material collected can differ from the place or process it came from.
    requested = terms(question.partition(" in ")[2])
    for m in re.finditer(
        r"\bin (\w+)(?: samples?)? (?:collected|obtained|taken|extracted) from ([^.]+)",
        text,
        re.IGNORECASE,
    ):
        if requested.intersection(terms(m[2])) and not requested.intersection(
            terms(m[1])
        ):
            return False
    return True


_NAMED_SOURCE = re.compile(
    r"\s+(?:[A-Z][\w-]*\s+){0,5}(?:Study|Survey|Registry|Project|Dataset|Cohort|Database|Panel|"
    r"Agency|Bureau|Ministry|Office|Council|Association|Authority|Board|Commission|Institute|Foundation|University|Center|Centre)\b"
)
_SECONDARY = re.compile(
    r"\b(?:narrative|integrative|umbrella|rapid|systematic|scoping) review\b|"
    r"\b(?:in this review|this review (?:summari[sz]es|examines|synthesi[sz]es|discusses))\b|"
    r"\bliterature (?:analysis|synthesis)\b|"
    r"^(?:a |an |the )?(?:brief )?(?:history|overview|review) of\b",
    re.IGNORECASE,
)


def primary_report(title, text):
    """Screen identifiable secondary reports without requiring a fixed methods vocabulary."""
    return not (
        REVIEW.search(title)
        or _REVIEW_TITLE.search(title)
        or re.search(
            r"(?:^|[.:\-]\s*)(?:a |an )?(?:\w+ )?review\.?$", title, re.IGNORECASE
        )
        or _SECONDARY.search(text)
    )


_DIRECTION = re.compile(
    rf"\b(?:(?:upper|lower)\s+)?(?:{_REGION}[-‑ ])?{_REGION}[-‑ ]$",
    re.IGNORECASE,
)


def locations(text, question="", *, for_evidence=False):
    """Prefer actual study sentences to repeated background mentions of the same country."""
    # A questionnaire can be designed using a review without itself being a review.
    genre = (
        re.sub(
            r"\bbased on (?:a |the )?literature review\b", "", text, flags=re.IGNORECASE
        )
        if question
        else text
    )
    if REVIEW.search(genre) or (question and not applicable(text, question)):
        return {}
    topic = terms(question)
    methods = re.search(
        r"\b(?:materials? and methods|methods|(?:in )?this (?:study|paper|work)|we (?:used|assessed|investigated))\b",
        text,
        re.IGNORECASE,
    )
    best = {}
    for m in COUNTRY.finditer(text):
        before, after = (
            text[max(0, m.start() - 90) : m.start()],
            text[m.end() : m.end() + 48],
        )
        if for_evidence and (
            _NAMED_SOURCE.match(text, m.end())
            or re.search(
                r"\b(?:born|birthplace|native|originally|originat\w*|outside)\s+(?:in |of |from )?(?:the )?$",
                before,
                re.IGNORECASE,
            )
            or re.search(
                r"\b(?:organization|organisation|society|association|foundation|council) of (?:the )?$",
                before,
                re.IGNORECASE,
            )
            or (after.startswith(("-", "–", "‑")) and COUNTRY.match(after, 1))
            or re.match(
                r"['’]s (?:\w+ ){0,3}(?:targets?|standards?|policies|guidelines?)\b",
                after,
                re.IGNORECASE,
            )
        ):
            continue
        if (question or for_evidence) and re.match(
            r"\s+(?:City|County|Province)\b", after
        ):
            continue
        if for_evidence:
            # A country embedded in a longer place or institution name
            # does not locate the observation. Keep separate section headings.
            if re.match(r"\s+[A-Z][a-z]+\b", after):
                continue
            if not LOCATION.search(before) and (direction := _DIRECTION.search(before)):
                before = before[: direction.start()]
            before = re.sub(
                r"\bover\s+(?:the\s+)?$", "in ", before, flags=re.IGNORECASE
            )
        # A list can end in a bare country after a previously located country.
        listed = for_evidence and any(
            re.fullmatch(r"\s*,?\s+and (?:the )?", text[prior.end() : m.start()])
            for _, prior in best.values()
        )
        if (
            not listed
            and not LOCATION.search(before)
            and not (
                for_evidence
                and re.fullmatch(r"(?:STUDY )?(?:SETTING|SITE)[: ]+", before)
            )
        ):
            continue
        if re.search(
            r"\b(?:standard|regulations?|guidelines?|university|institute|bank|government|"
            r"gulf|bay|basin|sea|republic|states?) of (?:the )?$",
            before,
            re.IGNORECASE,
        ):
            continue
        if re.match(
            r"\s+(?:Sea|Plain|Ocean|River|Basin|Lake|University|Agency|Geological Survey|"
            r"Biobank|Department|(?:\w+ ){0,2}Commission|regulations|standards)\b",
            after,
        ):
            continue
        left = text.rfind(". ", 0, m.start())
        right = text.find(". ", m.end())
        sentence = text[
            left + 2 if left >= 0 else 0 : right if right >= 0 else len(text)
        ]
        if re.search(
            r"\b(?:previous studies|other studies|according to|compared with|distributed from|"
            r"set by|recommended by|issued by|guidelines?|(?<![-‑])regulations?)\b",
            sentence,
            re.IGNORECASE,
        ):
            continue
        strength = bool(STUDY.search(sentence))
        if question and not strength:
            # Findings may identify the actual site without a methods verb.
            strength = bool(
                re.search(
                    r"\b(?:results?|findings?|analysis|analyses)\s+(?:also\s+)?"
                    r"(?:show|reveal|demonstrate|indicate)\w*\b",
                    sentence,
                    re.IGNORECASE,
                )
            )
        if question and not strength:
            if methods and m.start() < methods.start():
                continue
            if not topic.intersection(terms(sentence)):
                continue
        # Prefer site descriptions and methods over introductory national statistics.
        score = (
            strength,
            before.rstrip().endswith((",", "(")),
            bool(topic & terms(sentence)),
        )
        key = country(m[0])
        if key not in best or score > best[key][0]:
            best[key] = (score, m)
    return {match[0]: match for _, match in best.values()}


# Common research prose makes poor feedback, especially in long titles.
_GENERIC = terms(
    "also after among analysis based been between case data effect found have method more "
    "other over result than that then there these they this those through using were "
    "when which year"
)
_REVIEW_TITLE = re.compile(r"\breview (?:of|on)\b", re.IGNORECASE)
_TITLE_WORD = re.compile(f"(?P<site>{COUNTRY.pattern})|[A-Za-z]+")


def _proximity(words, sites, topic):
    """Sum reciprocal distance to a new country, once per distinct topic term."""
    closest = {}
    indexes = range(len(words))
    # Two linear sweeps avoid comparing every word with every country mention.
    for order in (indexes, reversed(indexes)):
        last = None
        for i in order:
            if i in sites:
                last = i
            elif last is not None and words[i] in topic:
                closest[words[i]] = min(
                    closest.get(words[i], len(words)), abs(i - last)
                )
    return math.fsum(1 / d for d in closest.values())


def initial_choice(titles, question):
    """Check subject preservation before ranking possible replacements."""
    lead = next(iter(titles))
    parts = facets(question)
    if not parts:
        return lead
    topic = set().union(*parts)
    matches = {n: set(_tokens(title)) & topic for n, title in titles.items()}
    usable = [
        n for n, title in titles.items() if matches[n] and primary_report(title, "")
    ]
    preserve = lead in usable
    if preserve:
        if locations(titles[lead], for_evidence=True):
            return lead
        required = matches[lead] | {parts[0][-1]}.union(*parts[1:])
        usable = [n for n in usable if n != lead and required <= matches[n]]
    named = [n for n in usable if locations(titles[n], for_evidence=True)]
    if not named and (preserve or not usable):
        return lead

    def key(n):
        return (
            -sum(p[-1] in matches[n] for p in parts),
            -len(matches[n]),
        )

    return min(named or usable, key=key)


def location_ranker(first, question, *, supported=None):
    """Use only the inspected report and public titles, never unopened text."""
    if supported is None:
        supported = locations(first, question, for_evidence=True)
    known = {country(name) for name in supported}
    clauses = list(_clauses(question))
    parts = [part for _, part in clauses]
    required = set().union(*parts)
    topic = terms(question) - _GENERIC
    context = (
        terms(first) - topic - _GENERIC
        if known and covers_subject(first, question, for_ranking=True)
        else set()
    )
    # Compare the same surface relation on both sides. Dropping "in" or
    # "among" can turn a different noun phrase into an exact match.
    phrase = " ".join(
        w
        for i, (marker, part) in enumerate(clauses)
        for w in ([marker, *part] if i else part)
    )

    def rank(title):
        words, named, sites = [], set(), set()
        credible = (
            {m.start() for m in locations(title, for_evidence=True).values()}
            if COUNTRY.search(title)
            else set()
        )
        incidental = set()
        for match in _TITLE_WORD.finditer(title):
            if match.lastgroup == "site":
                if match.start() not in credible:
                    incidental.add(country(match[0]))
                    words.append("")
                    continue
                label = country(match[0])
                named.add(label)
                if label not in known:
                    sites.add(len(words))
                # Multiword names and aliases each occupy one position.
                words.append("")
            else:
                words.append(match[0].lower().removesuffix("s"))
        distinct = set(words)
        ordered = [
            _stem(w)
            for w in re.findall(r"[^\W\d_]+", title.casefold())
            if w not in _FILLER
        ]
        match_terms = set(ordered)
        heads = sum(part[-1] in match_terms for part in parts)
        overlap = len(distinct & topic)
        single = len(named | incidental) == 1 and bool(sites)
        # A complete topic phrase can outweigh a country on a tangential title.
        exact = len(required) > 1 and f" {phrase} " in f" {' '.join(ordered)} "
        return (
            not primary_report(title, ""),
            not (overlap or heads),
            bool(named and not sites),
            not exact,
            not single,
            not required <= match_terms,
            # One nearby keyword is weaker than corroborating topic terms.
            single and len(topic) > 1 and overlap < 2,
            -_proximity(words, sites, topic) if single and overlap else 0,
            -heads,
            -overlap,
            -len(distinct & context) if overlap and not named else 0,
        )

    return rank
