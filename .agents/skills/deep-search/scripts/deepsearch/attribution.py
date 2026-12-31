"""Resolve observation scope within one abstract. Never infer geography from a name."""

import re
from dataclasses import dataclass

from .locations import COUNTRY, country

# Split independent actions and attributed outcomes without splitting a list of
# study locations. All returned bounds refer to the unmodified source.
_JOIN = re.compile(r";\s+|,?\s+(?:and|but|whereas|while)\s+", re.IGNORECASE)
_NEXT_ACTION = re.compile(
    r"(?:we\s+)?(?:measured|recorded|assessed|evaluated|surveyed|observed|monitored|sampled|interviewed|estimated|recruited)\b",
    re.IGNORECASE,
)
_MEANS = re.compile(r"\b(?:using|with|by|via)\b", re.IGNORECASE)
_LABEL = re.compile(
    r"\b([A-Z][a-zA-Z0-9-]+) (?:cohort|group|sample|arm)\b|\b(?:cohort|group|arm) ([A-Z0-9]+)\b"
)
_RECRUIT = re.compile(r"\b(?:enrolled|recruited|interviewed) ([A-Z][a-z]+)\b")
_PLACE = re.compile(
    r"\b([A-Z][\w-]+(?: [A-Z][\w-]+){0,3})(?: locality| region)?"
    r"(?:,? (?:is |was )?(?:located |situated |lies )?(?:in|within) "
    r"(?:(?:the|[\w-]+ern|central|coastal|urban|rural) )?|[,()] *| \()$"
)
_ALL = re.compile(
    r"\b(both|all) (?:of (?:the )?)?(cohorts|groups|samples|arms|sites|countries)\b",
    re.IGNORECASE,
)
_UNCLEAR = re.compile(
    r"\b(?:one (?:of the )?(?:group|cohort|site)|former|latter|(?:a|the) (?:subgroup|subset))\b",
    re.IGNORECASE,
)
_CONTEXT_SITE = re.compile(
    r"\b(?:recommendations?|recommend(?:ed|ing)?|proposals?|native to|"
    r"(?:endemic|restricted|confined) to|(?:found|occurring|distributed) only|"
    r"(?:scale|questionnaire|instrument|index|tool) (?:originally )?(?:developed|validated|designed)|"
    r"(?:its|their) (?:natural )?range)\b|,\s+the (?:only|sole|most|largest|smallest)\b",
    re.IGNORECASE,
)
_POPULATION = re.compile(
    r"\b(?:faced|experienced|reported) by (?:[\w-]+ ){0,2}(?:people|participants|residents|respondents|households|families|students|patients|workers) (?:living )?in $",
    re.IGNORECASE,
)


def clauses(text, start, end):
    sentence = text[start:end]
    if not _JOIN.search(sentence):
        yield start, end
        return
    countries = COUNTRY.search(sentence)
    pos = 0
    for sep in _JOIN.finditer(sentence):
        right = sentence[sep.end() :]
        left = sentence[pos : sep.start()]
        separate_sites = (
            countries
            and COUNTRY.search(left)
            and COUNTRY.search(right)
            and not COUNTRY.match(right.removeprefix("in ").removeprefix("the "))
        )
        if (
            separate_sites
            or (_NEXT_ACTION.match(right) and (_ALL.search(left) or labels(left)))
            or (_MEANS.search(left) and _MEANS.search(right) and " and " in sep[0])
        ):
            yield start + pos, start + sep.start()
            pos = sep.end()
    yield start + pos, end


def labels(body):
    names = {m[1] or m[2] for m in _LABEL.finditer(body)}
    names.update(_RECRUIT.findall(body))
    return names - {"The", "One", "Both", "This", "Our", "Control"}


def names_at_site(body, offset):
    # A distinctive named locality can be defined before the study objective.
    match = _PLACE.search(body[:offset])
    if not match or COUNTRY.search(match[1]) or match[1].isupper():
        return set()
    name = match[1].removeprefix("The ")
    if " " not in name and not body[:offset].endswith(("(", "locality (")):
        return set()
    return {name}


def location_text(sentence, body):
    # A contextual clause is not outcome evidence. It can still explicitly
    # locate the population that experienced the event.
    if sentence[len(body) :].lower().startswith("in response to") and any(
        _POPULATION.search(sentence[: m.start()]) for m in COUNTRY.finditer(sentence)
    ):
        return sentence
    return body


@dataclass(frozen=True)
class Site:
    match: re.Match
    index: int
    refs: frozenset
    sample: bool
    direct: bool
    setting: bool

    @property
    def name(self):
        return self.match[0]


def incidental(text, offset):
    return bool(_CONTEXT_SITE.search(text[:offset]))


def linked(sites, groups, passages, mentions, actions):
    """Scope observations before choosing a proof or restricting countries."""
    countries = {country(site.name) for site in sites}
    owners = {}
    at = {}
    for site in sites:
        name = country(site.name)
        at.setdefault(site.index, set()).add(name)
        for ref in site.refs:
            owners.setdefault(ref, set()).add(name)
    references = {}
    all_refs = set(owners) | groups
    for i, line in passages.items():
        references[i] = {
            name
            for name in all_refs
            if re.search(r"\b" + re.escape(name) + r"\b", line)
        }

    for site in sites:
        name = country(site.name)
        connected = set()
        eligible = set()
        # A structured setting lists the population of the whole study.
        # In free text a shared measure must name the sites itself.
        common = at[site.index] == countries and len(groups) <= 1
        single = common and (len(countries) == 1 or site.setting)
        for i, line in passages.items():
            if i == site.index and site.direct:
                connected.add(i)
                eligible.add(i)
                continue
            if i in mentions:
                if len(groups) <= 1 and at.get(i) == {name}:
                    eligible.add(i)
                continue
            if _UNCLEAR.search(line):
                continue
            refs = references[i]
            shared = _ALL.search(line)
            if refs:
                identified = bool(refs & site.refs) and all(
                    owners.get(r) == {name} for r in refs
                )
            elif shared:
                by_country = shared[2].lower() in {"sites", "countries"}
                members = countries if by_country else groups
                identified = (
                    len(members) >= 2
                    and (shared[1].lower() == "all" or len(members) == 2)
                    and (
                        by_country
                        or (
                            site.refs & groups
                            and all(len(owners.get(r, ())) == 1 for r in groups)
                        )
                    )
                )
            else:
                if single or (common and site.direct):
                    eligible.add(i)
                continue
            if identified and i in actions:
                connected.add(i)
                eligible.add(i)
        if connected or (site.sample and single and eligible):
            yield site, eligible, connected
