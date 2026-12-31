"""Bind a reported study country to primary evidence about the requested subject."""

import re
from dataclasses import dataclass, replace
from itertools import pairwise

from .attribution import (
    Site,
    clauses,
    incidental,
    labels,
    linked,
    location_text,
    names_at_site,
)
from .locations import (
    COUNTRY,
    _stem,
    _tokens,
    applicable,
    country,
    covers_subject,
    facets,
    locations,
    primary_report,
)

# Keep abbreviations such as U.S. and decimal values inside the sentence.
_BOUNDARY = re.compile(
    r"(?<!\b[A-Z]\.)(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\b(?:St|Mt|Ft|Dr)\.)(?<=[.!?])\s+|\n+"
)
_ACTION = re.compile(
    r"\b(?:we|our (?:study|data|results|findings)|this (?:study|research|paper|work)|"
    r"objective[s]?|aim(?:s|ed)?|methods?|results?|findings?|data (?:were|from)|"
    r"case study|fieldwork|survey\w*|interview\w*|participant\w*|experiment\w*|"
    r"(?:measur|investigat|evaluat|estimat|examin|analy[sz]|use|observ|sampl|"
    r"compar|determin|quantifi|map|assess|collect|record|test|monitor|recruit|"
    r"conduct|model|stud|select|detect|report|demonstrat|reveal|predict|associat|indicat|confirm)(?:e|es|ed|d|ied|ped|led|ing|s)?)\b",
    re.IGNORECASE,
)
_NEGATIVE = re.compile(
    r"\b(?:did not|do not|does not|not (?:directly )?(?:[a-z]+ed|assess|measure|"
    r"study|investigate)|neither|never|no (?:data|measurement\w*|sample\w*)|"
    r"(?:other|previous) (?:studies|study|work)|prior research|future research|remains? unclear|"
    r"little is known|lack of (?:data|evidence)|will (?:assess|measure|investigate))\b",
    re.IGNORECASE,
)
# A change occurring alongside the outcome is not necessarily that outcome.
_CONTEXT = re.compile(
    r"\b(?:coincid(?:ing|ed) with|against (?:a|the) backdrop of|in response to|"
    r"in the context of|motivated by|as background|we recommend|should be|"
    r"(?:and|but) (?:does|did|do) not|"
    r"(?:adjust(?:ed|ing)?|control(?:led|ling)?) for|stratif(?:ied|ying) by|"
    r"independent(?:ly)? of|(?:covariate|confounder)s?|"
    r"we propose that|initiatives? (?:to|that)|(?:samples?|specimens?) (?:taken|collected) under)\b",
    re.IGNORECASE,
)


_START = re.compile(
    r"\b(?:objectives?|aims?|purpose|methods?|results?|we\s+\w+|"
    r"(?:our|this|the present) (?:research|study|paper|work|analysis)|"
    r"data (?:were|was)|(?:was|were) (?:conducted|assessed|sampled|collected|measured|recruited|"
    r"investigated|mapped|recorded|estimated|monitored|surveyed|enrolled|selected|studied|deployed|determined|analy[sz]ed))\b",
    re.IGNORECASE,
)
_RESULT = re.compile(
    r"\b(?:number|proportion|fraction|percentage|amount) of|\b\d+(?:[.,]\d+)?\s*(?:%|[a-z]+)|\b(?:increas|decreas|differ|declin|chang|ris(?:e|ing)|rose|fell|gained|reduc|exceed|higher|lower)\w*",
    re.IGNORECASE,
)
_SAMPLE = re.compile(
    r"\b(?:sampl\w*|collect\w*|recruit\w*|enrol\w*|survey\w*|sites?|conducted|fieldwork|deployed|"
    r"participants?|cohorts?|experiment(?:s|al)?|respondents?|carried out|(?:data|records|observations|specimens) from|study area|"
    r"study region|study population|(?:observational|field|case|cross-sectional|longitudinal)"
    r" study|study (?:investigated|assessed|examined|analy[sz]ed))\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Support:
    site: re.Match
    location: tuple[int, int]
    subject: tuple[tuple[int, int], ...]
    wording: str = ""

    def conditions(self):
        def span(bounds):
            return f"{bounds[0] + 1}–{bounds[1]}"

        return (
            f"Study country. Site evidence at abstract characters {span(self.location)}. "
            f"Subject evidence at abstract characters {', '.join(map(span, self.subject))}."
            f"{self.wording}"
        )


def _sentences(text):
    start = 0
    for sep in _BOUNDARY.finditer(text):
        if start < sep.start():
            yield start, sep.start()
        start = sep.end()
    if start < len(text):
        yield start, len(text)


def _words(text):
    words = set(_tokens(text))
    for compound in re.findall(r"\b\w+(?:-\w+)+\b", text):
        words.update(_tokens(compound.replace("-", "")))
    return words


# Expand only initials which the article itself defines. Keep definition
# offsets separate from the sentence where the short form is measured.
_SHORT = re.compile(r"\(([A-Z]{2,8})s?\)")
_QUANTITIES = {
    "distance": r"km|kilomet(?:er|re)s?|miles?|met(?:er|re)s?",
    "duration": r"seconds?|minutes?|hours?|mins?|hrs?",
    "temperature": r"°\s*[CF]|degrees?\s+(?:Celsius|Fahrenheit)",
    "weight": r"kg|kilograms?|pounds?|lbs?",
}
_AMOUNT = {
    term: re.compile(rf"\d\s*(?:{unit})\b(?!\s*(?:/|per\b|[-⁻]1))", re.IGNORECASE)
    for term, unit in _QUANTITIES.items()
}


def _definitions(text):
    definitions = {}
    for match in _SHORT.finditer(text):
        short = match[1]
        words = list(_WORD.finditer(text, max(0, match.start() - 140), match.start()))[
            -len(short) :
        ]
        if "".join(w[0][0].upper() for w in words) != short:
            continue
        start, end = words[0].start(), match.end()
        phrase = text[start : match.start()].strip()
        if re.search(r"[^\w\s-]", phrase):
            continue
        if (
            short in definitions
            and definitions[short][0].casefold() != phrase.casefold()
        ):
            definitions[short] = ("", (0, 0))
        else:
            definitions[short] = (phrase, (start, end))
    return {k: v for k, v in definitions.items() if v[0]}


_WORD = re.compile(r"[^\W\d_]+")
_INITIALS = re.compile(r"\b([A-Z]{2,8})s?\b")
_GEO = re.compile(
    r"\b(?:in|within|across|from|throughout|near)\s+(?:the\s+)?$", re.IGNORECASE
)
_HEADING = re.compile(r"^(?:OBJECTIVES?|PURPOSE|AIMS?|BACKGROUND|INTRODUCTION)\b[: ]*")
_SITE = re.compile(
    r"^(?:SETTING|STUDY SETTING|STUDY SITE|STUDY POPULATION)\b|\b(?:living|residing|residents?) (?:in|of)\b",
    re.IGNORECASE,
)
_CONTINUATION = re.compile(
    r",\s+(?=(?:showing|indicating|demonstrating|revealing) that\b)", re.IGNORECASE
)


def _affirmative(sentence):
    body = _CONTEXT.split(sentence, 1)[0]
    if _NEGATIVE.search(body):
        # A negative result may be followed by a separate positive finding.
        clauses = _CONTINUATION.split(body, 1)
        if len(clauses) < 2 or _NEGATIVE.search(clauses[1]):
            return ""
        return clauses[1]
    return body


def _requested_sites(question):
    requested = set()
    end = 0
    for match in COUNTRY.finditer(question):
        prefix = question[end : match.start()]
        if _GEO.search(prefix) or (
            requested and re.fullmatch(r"\s*,?\s*(?:and|or)?\s*", prefix)
        ):
            requested.add(country(match[0]))
            end = match.end()
    return requested


_SPELLING = re.compile(r"\b([A-Za-z]{3,})our(?=hood|s?\b|al\b)", re.IGNORECASE)
_METHOD = re.compile(r"\b(?:using|measured with|based on|via)\b", re.IGNORECASE)


def _expanded(original, offset, content, topic, definitions, compounds, units, result):
    """Keep source offsets on original text even when matching a spelling variant."""
    positions = set()

    def expand(token):
        definition = definitions.get(token[1])
        if definition and definition[1][1] <= offset + token.start():
            phrase, position = definition
            if _words(phrase) & topic:
                positions.add(position)
                return token[0] + " " + phrase
        return token[0]

    # The definition belongs to the mention's own clause. Appending it at
    # the end would move the modifier across a coordinated observation.
    if definitions:
        content = _SPELLING.sub(r"\1or", _INITIALS.sub(expand, original))
    hits = _words(content)
    extra = []
    extra.extend(phrase for token, phrase in compounds.items() if token in hits)
    hits &= topic
    if units and hits and result:
        # A unit must share a clause with a subject word, not just the site.
        for clause in re.split(r"[;,]\s+", content):
            for term, rx in units:
                if rx.search(clause) and _words(clause) & topic:
                    extra.append(term)
    if extra:
        content += " " + " ".join(extra)
        hits |= _words(" ".join(extra)) & topic
    return content, hits, positions


_SEPARATE = re.compile(
    r";|,\s+(?=(?:we|[a-z]+ing)\b)|\b(?:and|but|whereas|while|although|versus|rather than)\b",
    re.IGNORECASE,
)


def _focused(i, hits, parts, passages, eligible, direct, method):
    focus = set(parts[0])
    if not hits & focus or not method <= hits or (method and not focus <= hits):
        return False
    if len(focus) > 1 and (len(parts) == 1 or focus <= hits):
        # Two coordinated modifiers can share a following noun. A first
        # modifier with its own noun cannot migrate to the other outcome.
        if len(focus) == 2 and " and " in passages[i].lower():
            for a, b in re.findall(
                r"\b(\w+) and \w+(?: \([A-Za-z&]{2,8}\))? (\w+)\b", passages[i].lower()
            ):
                if [_stem(a), _stem(b)] == parts[0]:
                    return True
        return any(
            parts[0][-1] in words and len(words & focus) >= 2
            for chunk in _SEPARATE.split(passages[i])
            if (words := _words(chunk))
        )
    if len(hits) >= 2 or (len(parts) == 1 and len(focus) == 1):
        return True
    return (
        i - 1 in eligible
        and bool(direct[i - 1] - focus)
        and re.match(r"(?:They|These|Those|Their)\b", passages[i])
        and _RESULT.search(passages[i])
    )


def study_support(text, question, *, word=""):
    """Resolve site and subject together before filtering to a requested country."""
    if (
        not COUNTRY.search(text)
        or not primary_report("", text)
        or not applicable(text, question)
    ):
        return {}
    allowed = _requested_sites(question)
    question = COUNTRY.sub(lambda m: "" if country(m[0]) in allowed else m[0], question)
    question = _SPELLING.sub(r"\1or", re.sub(r"\b(?:around|along)\b", "at", question))
    parts = facets(question)
    if not parts:
        return {}
    topic = set().union(*parts)
    method = set()
    if marker := _METHOD.search(question):
        constraints = facets(question[marker.end() :])
        if constraints:
            method.update(constraints[0])
    bounds = [
        span for start, end in _sentences(text) for span in clauses(text, start, end)
    ]
    first = _START.search(text) or _ACTION.search(text)
    definitions = _definitions(text) if "(" in text else {}
    units = [(term, rx) for term, rx in _AMOUNT.items() if _stem(term) in topic]
    compounds = {
        a + b: a + " " + b
        for part in parts
        for a, b in pairwise(part)
        if len(a) >= 3 and len(b) >= 3
    }
    direct = {}
    passages = {}
    sites = []
    groups = set()
    actions = set()
    mentions = set()
    expansions = {}
    wording = set()
    for i, (start, end) in enumerate(bounds):
        sentence = text[start:end]
        body = _affirmative(sentence)
        if not body:
            continue
        refs = labels(body)
        groups.update(refs)
        original = _HEADING.sub("", body).lstrip()
        content = _SPELLING.sub(r"\1or", original)
        sample = bool(_SAMPLE.search(content) or _SITE.search(content))
        action = _ACTION.search(content)
        result = action or _RESULT.search(content)
        active = sample or (
            first and end > first.start() and not (_HEADING.match(body) and not action)
        )
        place_body = location_text(sentence, body)
        if COUNTRY.search(place_body):
            mentions.add(i)
        elif not active:
            continue
        content, hits, expansions[i] = _expanded(
            original,
            start + sentence.index(original),
            content,
            topic,
            definitions,
            compounds,
            units,
            result,
        )
        setting = re.search(r"\b(?:located|situated)\b", content, re.IGNORECASE)
        if active and hits and (action or not setting):
            direct[i] = hits
            passages[i] = content
            if result:
                actions.add(i)
                if (
                    word
                    and _stem(word) in hits
                    and re.search(rf"\b{word}\b", original, re.IGNORECASE)
                ):
                    wording.add(i)
        if i not in mentions:
            continue
        for local in locations(place_body, for_evidence=True).values():
            if incidental(place_body, local.start()):
                continue
            names = refs | names_at_site(place_body, local.start())
            measured = i in direct and bool(result or sample)
            if not (sample or measured or names):
                continue
            match = COUNTRY.match(
                text, start + sentence.index(place_body) + local.start()
            )
            if match:
                sites.append(
                    Site(
                        match,
                        i,
                        frozenset(names),
                        sample,
                        measured,
                        bool(re.match(r"^(?:STUDY )?SETTING\b", body)),
                    )
                )
    if not sites or not direct or not topic <= set().union(*direct.values()):
        return {}
    proofs = {}
    strength = {}

    def best(indices, connected):
        return max(indices, key=lambda j: (j in connected, len(direct[j]), -j))

    for site, eligible, connected in linked(sites, groups, passages, mentions, actions):
        if allowed and country(site.name) not in allowed:
            continue
        if word and not eligible & wording:
            continue
        if not topic <= set().union(*(direct[i] for i in eligible)):
            continue
        if not covers_subject(
            " ".join(passages[i] for i in sorted(eligible)), question
        ):
            continue
        anchors = [
            i
            for i in sorted(eligible)
            if _focused(i, direct[i], parts, passages, eligible, direct, method)
        ]
        if not anchors:
            continue

        # Keep the connecting line, the outcome and any wording evidence in the proof.
        cited = {best(anchors, connected)}
        if connected and not cited & connected:
            cited.add(best(connected, connected))
        if word and not cited & wording:
            cited.add(best(eligible & wording, connected))
        remaining = topic - set().union(*(direct[i] for i in cited))
        while remaining:
            i = max(eligible, key=lambda i: (len(direct[i] & remaining), -i))
            cited.add(i)
            remaining -= direct[i]
        score = (site.direct, site.sample, -len(cited))
        if site.name not in proofs or score > strength[site.name]:
            subject = {bounds[i] for i in cited}
            for i in cited:
                subject.update(expansions[i])
            proofs[site.name] = Support(
                site.match, bounds[site.index], tuple(sorted(subject))
            )
            strength[site.name] = score
    return proofs


def comparison_support(texts, question, suggest=None):
    """Resolve at most one missing term across the pair, without exposing texts to the rewriter."""
    evidence = [study_support(text, question) for text in texts]
    if suggest is None or len(evidence) != 2 or sum(map(bool, evidence)) != 1:
        return evidence
    side = 0 if not evidence[0] else 1
    text = texts[side]
    if (
        not COUNTRY.search(text)
        or not applicable(text, question)
        or not primary_report("", text)
    ):
        return evidence
    topic = set().union(*facets(question))
    missing = topic - _words(text)
    if len(topic) < 3 or len(missing) != 1:
        return evidence
    # Never replace a named place, abbreviation or a term present only in
    # excluded passages. Retain the original method and setting constraints.
    gap = missing.pop()
    tokens = [
        m for m in re.finditer(r"\b[A-Za-z]+\b", question) if _stem(m[0].lower()) == gap
    ]
    if len(tokens) != 1 or not tokens[0][0].islower():
        return evidence
    token = tokens[0]
    original = token[0]
    for candidate in suggest(original, question)[:4]:
        word = candidate.lower()
        if (
            not re.fullmatch(r"[a-z]{3,30}", word)
            or word == "none"
            or not facets(word)
            or COUNTRY.fullmatch(word.title())
            or _stem(word) in topic
            or not re.search(rf"\b{word}\b", text, re.IGNORECASE)
        ):
            continue
        revised = question[: token.start()] + word + question[token.end() :]
        alternate = study_support(text, revised, word=word)
        if not alternate:
            continue
        # Only one reverse request. The caller replays the same suggestion
        # table during verification rather than performing inference again.
        inverse = suggest(word, revised)[:4]
        if any(_stem(v.lower()) == gap for v in inverse):
            note = f" Model wording check. {original} matched {word}."
            evidence[side] = {k: replace(v, wording=note) for k, v in alternate.items()}
        break
    return evidence
