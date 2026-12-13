"""Deterministic verification of the model's answer against the evidence ledger.

Runs before anything is shown to the user. Figures may appear only as [[F#]] handles that a tool produced
in this session. The check is an allow-list: digits may appear only inside whole dates, times, short
durations, known IDs and names from the client's own data; any other digit is a typed figure. Problems are
sent back to the model to fix.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.answer import Answer
from app.evidence import EVIDENCE_RE, FACT_RE, Fact, Ledger

MONTHS = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|"
          r"Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
DAY = r"(?:3[01]|[12]\d|0?[1-9])(?:st|nd|rd|th)?"
YEAR = r"(?:19|20)\d{2}"
MM, DD = r"(?:0[1-9]|1[0-2])", r"(?:0[1-9]|[12]\d|3[01])"
TO = r"\s?(?:-|–|—|and|to|&)\s?"
# Whole tokens in which digits are not figures.
ALLOWED_PATTERNS = [
    rf"\b{YEAR}-{MM}-{DD}(?:[T ](?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?Z?)?"
    rf"(?:\s?(?:\.\.|to|–|-)\s?(?:{YEAR}-)?{MM}-{DD})?\b",  # ISO dates and ranges (2026-11-30..12-06)
    rf"\b{YEAR}-{MM}\b(?!-\d)",  # year-month, 2026-11
    r"\b(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?:\s?(?:UTC|EST|EDT|PST|PDT|CET|GMT|[AP]M))?\b",  # times
    r"\b24/7\b",
    rf"\b{MONTHS}\.?\s{DAY}(?:{TO}(?:{MONTHS}\.?\s)?{DAY})?(?:,?\s{YEAR})?\b",  # Dec 1, Dec 1-6, Nov 30 to Dec 6
    rf"\b{DAY}(?:(?:,\s?|{TO}){DAY}(?:\s{MONTHS})?)*\s(?:of\s)?{MONTHS}\b(?:,?\s{YEAR})?",  # 1 Dec, 16, 18 and 20 Nov
    rf"\b{MONTHS}\s{YEAR}\b(?!-\d)",  # December 2026
    r"\b[Ww]eeks?\s(?:[1-4]\d|5[0-3]|[1-9])(?:" + TO + r"(?:[1-4]\d|5[0-3]|[1-9]))?\b",  # weeks 48 and 49
    r"\b(?:[1-9]|[12]\d|3[01])\s?-?\s?(?:days?)\b|\b(?:[1-9]|[1-4]\d|5[0-2])\s?-?\s?weeks?\b"
    r"|\b(?:[1-9]|[1-3]\d|4[0-8])\s?-?\s?hours?\b|\b(?:[1-9]|1[0-2])\s?-?\s?months?\b",  # durations: 14-day, 8 weeks
    r"\b\d{1,2}\s(?:of|out of)\s(?:the\s)?\d{1,2}\s(?:days|weeks)\b",  # "5 of the 7 days"
    r"\b(?:top|first|last|bottom)\s(?:[1-9]|[1-4]\d|50)\b",  # "top 10 keywords"
    r"(?:(?<=/)|(?<=/ )|(?<=, )|(?<=and )|(?<=[A-Za-z]))-?0\d{3,}\b",  # ID fragments: "chg-0005/-0006"
    r"\[\[F\d+\]\]",  # fact handles (checked separately)
    r"\[(?:E|W)\d+\]",  # citations (checked separately)
]
ALLOWED_RE = re.compile("|".join(f"(?:{p})" for p in ALLOWED_PATTERNS), re.IGNORECASE)
ROW_ID_RE = re.compile(r"\b[a-z][a-z0-9]*(?:-[a-z]+)+-\d{3,}\b", re.IGNORECASE)  # acme-chg-0010
YEAR_WORDS = r"(?:in|of|during|since|year|FY|until|by|through|mid|early|late|not|or|vs|than|Q[1-4]|H[12]|Friday|Monday|Christmas|holidays?|season)"
FIGURE_RE = re.compile(r"(?<![\w.])(?:[$€£]\s?)?[-+−]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:\s?%|\s?pp\b|x\b)?")
SUPERSCRIPT_RE = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉½⅓⅔¼¾⅛]+")
QUANT_WORDS_RE = re.compile(r"\b(doubled|halved|tripled|quadrupled|twice as|half as)\b", re.IGNORECASE)
# Figures written as words. Small counts ("two campaigns", "seven days") are allowed; amounts,
# percentages, fractions, ratios and multiples written in words are figures without a tool behind them.
_SMALL = r"(?:zero|one|two|three|four|five|six|seven|eight|nine|ten)"
NUMBER_WORDS_RE = re.compile(
    r"\b(?:per\s?cent|percent(?:age points?)?"
    r"|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen"
    r"|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|dozens?"
    rf"|(?:a|{_SMALL})[\s-]+(?:halves|thirds?(?![\s-]part)|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)"
    r"|(?:a|one|by|in)\s+half|half\s+of|half\s+(?:the|this)\s+(?:rise|increase|drop|decline|fall|change|gap|loss)"
    rf"|{_SMALL}\s+(?:in|out of)\s+{_SMALL}|{_SMALL}\s+(?:of|in|out of)\s+every\s+{_SMALL}"
    rf"|{_SMALL}\s+(?:times|dollars?|euros?|pounds?|cents?|points?)"
    r"|double(?![\s-]?(?:count|digit))|triple|quadruple|(?:two|three|four|five|six|seven|eight|nine|ten)fold)\b",
    re.IGNORECASE,
)
# A metric noun right after a handle must match the figure it cites: "[[F13]] conversions".
COUNT_NOUNS = {"conversions": ("conversion", "key_event"), "clicks": ("click",), "impressions": ("impression",),
               "sessions": ("session",), "key events": ("key_event", "key event")}
HANDLE_NOUN_RE = re.compile(r"\[\[(F\d+)\]\]\s+(?:(?:more|fewer|extra|additional|lost|daily|weekly|total|paid|"
                            r"organic|reported|net|Ads|GA4|Search)\s+)?"
                            r"(conversions|clicks|impressions|sessions|key events)\b", re.IGNORECASE)
TIME_HALVES_RE = re.compile(r"\b(?:first|second|latter|later|earlier)\s+half\b", re.IGNORECASE)
BARE_HANDLE_RE = re.compile(r"(?<!\[\[)\bF\d+\b(?!\]\])")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CHANGE_ID_RE = re.compile(r"\b[\w]+-chg-\d+\b")
# "from [[F1]] to [[F2]]" (a few words allowed in between, e.g. "from [[F1]] last week to [[F2]]").
FROM_TO_RE = re.compile(r"\bfrom\s+\[\[(F\d+)\]\](?:\s+[^\s\[\]]+){0,4}?\s+to\s+\[\[(F\d+)\]\]", re.IGNORECASE)
DELTA_LABEL_RE = re.compile(
    r"(?:·\s*(?:%\s*)?change(?:\s*\(pp\))?$|change A→B|contribution|share of|effect on|minus|remainder|"
    r"factor total|WoW|% change|\bgap\b)", re.IGNORECASE)
GA4_TOOLS = {"ads_ga4_crosscheck", "ga4_source_medium_metrics", "ga4_landing_page_metrics"}
MUST_ACKNOWLEDGE = {"TRACKING_CHANGE_IN_WINDOW", "ADS_GA4_DIVERGENCE", "WITHIN_NORMAL_RANGE"}


UP_WORDS = {"rose", "increased", "grew", "climbed", "jumped", "up"}
DIRECTION_RE = re.compile(r"\b(rose|increased|grew|climbed|jumped|up|fell|decreased|dropped|declined|down)\s+(?:by\s+)?"
                          r"\[\[(F\d+)\]\]", re.IGNORECASE)


@dataclass
class VerificationReport:
    problems: list[str] = field(default_factory=list)
    facts_used: list[str] = field(default_factory=list)
    evidence_cited: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems


def is_delta(fact: Fact) -> bool:
    """A change, % change, contribution, share or difference, as opposed to a level for one period."""
    return bool(DELTA_LABEL_RE.search(fact.label))


def known_phrases(ledger: Ledger, extra: set[str] | None = None, *, web: bool = False) -> list[str]:
    """Names and IDs from the client's data that contain digits (e.g. 'Brand RSA #3', '/pricing-v2',
    'TARGET_CPA (target 30.00)', a customer ID). They may be quoted whole; their digits are not figures.
    Strings from the agent's own SQL never count, and web text counts only in the public-context section."""
    kinds = {"data", "web"} if web else {"data"}
    strings = ledger.verbatim_strings(kinds=kinds, exclude_tools={"run_sql"}) | (extra or set())
    # Keep phrases whose digits are not already allowed on their own (dates are handled as dates).
    phrases = {s.strip() for s in strings
               if re.search(r"\d", ALLOWED_RE.sub(" ", ROW_ID_RE.sub(" ", s or ""))) and not FIGURE_RE.fullmatch(s.strip())}
    # "Headline 2" or "RSA #3" may also be quoted on their own from a longer recorded value.
    phrases |= {m for p in list(phrases) for m in re.findall(r"[A-Za-z]{3,}\s#?\d+(?:\.\d+)?\b", p)}
    return sorted(phrases, key=len, reverse=True)


def known_ids(ledger: Ledger) -> set[str]:
    """Row and change-event IDs that tools actually returned in this session."""
    ids = {i for ev in ledger.evidence.values() for v in ev.source_ids.values() for i in v}
    return ids | {m for ev in ledger.evidence.values() for s in ev.strings for m in ROW_ID_RE.findall(s)}


def _blank(text: str, pattern: re.Pattern | str, keep=None) -> str:
    """Replace matches with spaces of the same length, so positions still point into the original text."""
    def rep(m: re.Match) -> str:
        return m.group(0) if keep and keep(m) else " " * len(m.group(0))
    return re.sub(pattern, rep, text)


def figure_spans(text: str, phrases: list[str] | set[str] | None = None, years: set[str] | None = None,
                 ids: set[str] | None = None) -> list[tuple[str, int]]:
    """(token, position) for every figure in `text` that has no tool behind it: digits that are not inside a
    handle, a date, a time, a comparison window, a known ID or a known phrase from the client's data."""
    text = re.sub(r"\b(?:USD|EUR|GBP|CAD|AUD|INR)(?=\d)", lambda m: " " * len(m.group(0)), text)  # "USD17.79"
    text = _blank(text, ALLOWED_RE)  # dates and times first, so a phrase can never split a date
    for p in sorted(phrases or (), key=len, reverse=True):
        text = text.replace(p, " " * len(p))
    text = _blank(text, ROW_ID_RE, keep=lambda m: m.group(0) not in (ids or set()))
    for y in years or ():  # a year of the data period, written as a year ("in 2026"), not "$2026" or "2026 clicks"
        text = re.sub(rf"(\b{YEAR_WORDS}\s){y}(?![\d%-]|[.,]\d)", lambda m: m.group(1) + "    ", text, flags=re.I)
    labels = {p for ph in (phrases or ()) for p in re.findall(r"#\d+", ph)}
    text = _blank(text, r"#\d+", keep=lambda m: m.group(0) not in labels)
    found = [(m.group(0), m.start()) for m in SUPERSCRIPT_RE.finditer(text)]
    for m in FIGURE_RE.finditer(text):
        token = re.match(r"[A-Za-z0-9]*", text[m.start():].lstrip("$€£ -+−")).group(0)
        if re.search(r"[A-Za-z]\d", token) and not re.fullmatch(r"\d+e\d+", token, re.I):  # hex ID "7f3a9c"
            continue
        if re.fullmatch(r"0\d{3,}", m.group(0)) and any(i.endswith("-" + m.group(0)) for i in ids or ()):
            continue  # "(0012)" as short for acme-chg-0012
        found.append((m.group(0).strip(), m.start()))
    return sorted(found, key=lambda t: t[1])


def free_numerals(text: str, phrases: list[str] | set[str] | None = None, years: set[str] | None = None,
                  ids: set[str] | None = None) -> list[str]:
    return [t for t, _ in figure_spans(text, phrases, years, ids)]


def _in_context(text: str, token: str, pos: int) -> str:
    """'37%' (in "...CPA rose 37% from...") so the model can see exactly which text was rejected."""
    snippet = text[max(0, pos - 25): pos + len(token) + 15].replace("\n", " ")
    return f"{token!r} (in \"…{snippet}…\")"


def number_words(text: str) -> list[str]:
    return [m.group(0) for m in NUMBER_WORDS_RE.finditer(TIME_HALVES_RE.sub(" ", text))]


def data_years(ledger: Ledger) -> set[str]:
    """Years of the data period and the years either side (e.g. "not 2025"), written as years."""
    years = {int(y) for ev in ledger.evidence.values() for y in re.findall(rf"\b({YEAR})-\d{{2}}-\d{{2}}", ev.filters)}
    return {str(y + d) for y in years for d in (-1, 0, 1)}


def _overlaps(ledger: Ledger) -> dict[str, list[tuple[str, str]]]:
    """change_event_id -> [(overlapping event id, its category)] from OVERLAPPING_CHANGES flags."""
    out: dict[str, list[tuple[str, str]]] = {}
    for ev in ledger.evidence.values():
        for fl in ev.flags:
            if fl["code"] == "OVERLAPPING_CHANGES" and fl.get("subject"):
                bucket = out.setdefault(fl["subject"], [])
                bucket += [(o, c) for o, c in fl.get("overlaps", []) if (o, c) not in bucket]
    return out


def _check_from_to(name: str, text: str, ledger: Ledger, rep: VerificationReport) -> None:
    for a, b in FROM_TO_RE.findall(text):
        fa, fb = ledger.facts.get(a), ledger.facts.get(b)
        if fa is None or fb is None:
            continue
        wrong = [f for f in (fa, fb) if is_delta(f)]
        if wrong:
            rep.problems.append(
                f"{name}: 'from [[{a}]] to [[{b}]]' must use the two period values, but "
                + ", ".join(f"[[{f.id}]] is '{f.label}'" for f in wrong)
                + ". Use the A and B value handles, then give the change separately.")
        elif fa.unit != fb.unit:
            rep.problems.append(f"{name}: 'from [[{a}]] to [[{b}]]' mixes units ({fa.unit} vs {fb.unit}).")
        else:
            (stem_a, per_a), (stem_b, per_b) = _period_of(fa.label), _period_of(fb.label)
            if per_a and per_b and stem_a != stem_b:
                rep.problems.append(f"{name}: 'from [[{a}]] to [[{b}]]' compares different figures ('{stem_a}' vs "
                                    f"'{stem_b}'); use the A and B values of the same metric.")
            elif per_a == "B" and per_b == "A":
                rep.problems.append(f"{name}: 'from [[{a}]] to [[{b}]]' runs from period B back to period A; write "
                                    "it from A (earlier) to B (later).")


def _period_of(label: str) -> tuple[str, str | None]:
    """('Search - Generic · cost_per_conversion', 'A') from '... · A' or '... · total · A 2026-11-23..'."""
    m = re.search(r"\s·\s(?:total\s·\s)?(A|B)(?:\s[\d.-]+)?$", label)
    return (label[:m.start()], m.group(1)) if m else (label, None)


MONTH_NUM = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov",
                                         "dec"], start=1)}


def _check_dates_near_handles(name: str, text: str, ledger: Ledger, rep: VerificationReport) -> None:
    """'[[F615]] on 29 November' must cite the 29 November figure when the handle is for one day."""
    for m in re.finditer(r"\[\[(F\d+)\]\]\s+(?:on|for)\s+(?:\w+day\s+)?(\d{1,2})\s+([A-Za-z]{3})|"
                         r"\[\[(F\d+)\]\]\s+(?:on|for)\s+(?:\w+day\s+)?([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})\b", text):
        fid = m.group(1) or m.group(4)
        day, mon = (m.group(2), m.group(3)) if m.group(1) else (m.group(6), m.group(5))
        f = ledger.facts.get(fid)
        dates = re.findall(r"\b\d{4}-(\d{2})-(\d{2})\b", f.label) if f else []
        if f and len(dates) == 1 and mon[:3].lower() in MONTH_NUM:
            if (int(dates[0][0]), int(dates[0][1])) != (MONTH_NUM[mon[:3].lower()], int(day)):
                rep.problems.append(f"{name}: [[{fid}]] is '{f.label}', not {day} {mon}; cite that day's handle.")


def verify_answer(answer: Answer, ledger: Ledger, turn_evidence_ids: set[str] | None = None,
                  extra_phrases: set[str] | None = None) -> VerificationReport:
    rep = VerificationReport()
    client_phrases = known_phrases(ledger, extra_phrases)
    web_phrases = known_phrases(ledger, extra_phrases, web=True)
    years = data_years(ledger)
    ids = known_ids(ledger)
    facts_used: list[str] = []
    cited: list[str] = []
    for name, text in answer.text_fields():
        if not text:
            continue
        for fid in FACT_RE.findall(text):
            if fid not in ledger.facts:
                rep.problems.append(f"{name}: unknown fact handle [[{fid}]] — use only handles returned by tools "
                                    "in this conversation.")
            elif fid not in facts_used:
                facts_used.append(fid)
        for eid in EVIDENCE_RE.findall(text):
            if eid not in ledger.evidence:
                rep.problems.append(f"{name}: unknown evidence ID [{eid}].")
            elif eid not in cited:
                cited.append(eid)
        if BARE_HANDLE_RE.search(FACT_RE.sub(" ", text)):
            rep.problems.append(f"{name}: write fact handles with double brackets, e.g. [[F12]].")
        if re.search(r"\]\]\s?(?:%|pp\b|percent|k\b|m\b|bn\b|x\b|times\b)", text):
            rep.problems.append(f"{name}: do not add a unit or multiplier after a handle ('[[F#]]%', '[[F#]] times'); "
                                "code prints the value as the tool computed it.")
        for word, fid in DIRECTION_RE.findall(text):
            f = ledger.facts.get(fid)
            up = word.lower() in UP_WORDS
            if f and f.display[:1] in "+-" and (f.display.startswith("+") != up):
                rep.problems.append(f"{name}: '{word} [[{fid}]]' contradicts the figure's sign ({f.display}).")
        public = name.startswith("public_context")
        nums = figure_spans(text, web_phrases if public else client_phrases, years, ids)
        if public:  # may quote numbers that appear as whole tokens in the web results this item cites
            item = answer.public_context[int(re.search(r"\[(\d+)\]", name).group(1))]
            cited_web = [ledger.evidence[w] for w in item.evidence_ids if w in ledger.evidence]
            web_text = _blank(" ".join(x for ev in cited_web for x in ev.strings), ALLOWED_RE)  # not times or dates
            web_tokens = {m.group(0).strip() for m in FIGURE_RE.finditer(web_text)}
            nums = [(n, p) for n, p in nums if n not in web_tokens]
        if nums:
            rep.problems.append(
                f"{name}: figures typed without a tool behind them: {', '.join(_in_context(text, n, p) for n, p in nums[:6])}. "
                "Replace each with the [[F#]] handle of a tool result (change values have handles too), or call "
                "a tool to compute it. Write small counts and durations in words.")
        words = number_words(text)
        if words:
            rep.problems.append(
                f"{name}: figures written in words ({', '.join(repr(w) for w in words[:4])}) have no tool behind "
                "them; use [[F#]] handles for amounts, percentages, ratios and proportions.")
        q = QUANT_WORDS_RE.findall(text)
        if q:
            rep.problems.append(f"{name}: '{q[0]}' is a quantitative claim; state it with [[F#]] handles instead.")
        _check_from_to(name, text, ledger, rep)
        _check_dates_near_handles(name, text, ledger, rep)
        for fid, noun in HANDLE_NOUN_RE.findall(text):
            f = ledger.facts.get(fid)
            want = COUNT_NOUNS[noun.lower()]
            if f and (f.unit in ("currency", "percent", "pp") or not any(w in f.label.lower() for w in want)):
                rep.problems.append(f"{name}: [[{fid}]] is '{f.label}' ({f.display}), not a number of {noun.lower()}; "
                                    "cite the handle for that figure.")

    for i, c in enumerate(answer.causes):
        if not c.evidence_ids:
            rep.problems.append(f"causes[{i}] ({c.cause!r}): label '{c.label}' needs evidence_ids.")
        for eid in c.evidence_ids:
            ev = ledger.evidence.get(eid)
            if ev is None:
                rep.problems.append(f"causes[{i}]: unknown evidence ID {eid}.")
            elif ev.kind == "web":
                rep.problems.append(f"causes[{i}]: public web evidence {eid} cannot support a cause about the "
                                    "client's data; put it in public_context.")
            elif eid not in cited:
                cited.append(eid)

    _check_labels(answer, ledger, rep)

    for i, p in enumerate(answer.public_context):
        for eid in p.evidence_ids:
            ev = ledger.evidence.get(eid)
            if ev is None or ev.kind != "web":
                rep.problems.append(f"public_context[{i}]: cite only W# IDs from search_public_context.")
    for name, text in answer.text_fields():
        if name.startswith("public_context"):
            continue
        for eid in EVIDENCE_RE.findall(text):
            if eid.startswith("W"):
                rep.problems.append(f"{name}: web evidence [{eid}] belongs in public_context only.")

    for eid in answer.contribution_tables:
        ev = ledger.evidence.get(eid)
        if ev is None or not ev.tables:
            rep.problems.append(f"contribution_tables: {eid} is not an evidence record with a table.")

    if EMAIL_RE.search(answer.client_message):
        rep.problems.append("client_message: remove email addresses.")

    # Data-quality flags raised by tools in this turn must be acknowledged, and a tracking change in the
    # window means a 'supported' cause must also be checked against GA4.
    turn_ids = turn_evidence_ids if turn_evidence_ids is not None else set(ledger.evidence)
    ack_text = " ".join(t for n, t in answer.text_fields())
    ack_ids = set(EVIDENCE_RE.findall(ack_text)) | {e for c in answer.causes for e in c.evidence_ids}
    tracking_in_window = False
    for eid in turn_ids:
        ev = ledger.evidence.get(eid)
        if ev is None:
            continue
        for fl in ev.flags:
            if fl["code"] == "TRACKING_CHANGE_IN_WINDOW":
                tracking_in_window = True
            if fl["code"] in MUST_ACKNOWLEDGE and eid not in ack_ids:
                ids = fl.get("events") or []
                if not ids or not any(i in ack_text for i in ids):
                    rep.problems.append(
                        f"Tool flag {fl['code']} in [{eid}] is not addressed: mention it (citing [{eid}]) in "
                        "gaps_and_assumptions or in a cause.")
    if tracking_in_window:
        for i, c in enumerate(answer.causes):
            if c.label == "supported" and not any(
                ledger.evidence.get(e) and ledger.evidence[e].tool in GA4_TOOLS for e in c.evidence_ids
            ):
                rep.problems.append(
                    f"causes[{i}] ({c.cause!r}) is labelled supported, but conversion tracking changed inside the "
                    "comparison window, so Ads conversions alone cannot support it. Cite GA4 evidence (e.g. "
                    "ads_ga4_crosscheck) that independently supports it, or relabel it cannot_be_determined.")
    rep.facts_used = facts_used
    rep.evidence_cited = cited
    return rep


def _check_labels(answer: Answer, ledger: Ledger, rep: VerificationReport) -> None:
    """Label rules that code can check.

    - ruled_out is not allowed for a change that overlaps a conversion-tracking change: Ads data cannot
      separate the two. (Other overlaps are always shown by the OVERLAPPING_CHANGES flag.)
    - A supported cause's contribution must come from attribute_causes run for that change, whose table
      adds the causes and the unexplained remainder up to the total change.
    """
    overlaps = _overlaps(ledger)
    category = {o: cat for pairs in overlaps.values() for o, cat in pairs}
    for i, c in enumerate(answer.causes):
        text = f"{c.cause} {c.evidence} {c.contribution}"
        if c.label in ("ruled_out", "supported"):
            for cid in dict.fromkeys(CHANGE_ID_RE.findall(c.cause) or CHANGE_ID_RE.findall(text)):
                # A tracking change and a change in the same window cannot be told apart in Ads data, in
                # either direction: neither can be supported or ruled out.
                tangled = [o for o, cat in overlaps.get(cid, [])
                           if cat == "tracking" or category.get(cid) == "tracking"]
                if tangled:
                    rep.problems.append(
                        f"causes[{i}]: {cid} cannot be {c.label}: it overlaps {', '.join(tangled)} and one of them is "
                        "a conversion-tracking change, so the data cannot separate them. Label it "
                        "cannot_be_determined and give its share as a range.")
        if c.label == "supported" and re.search(r"season|demand|competit|market|holiday|algorithm", c.cause, re.I) \
                and not any(ledger.evidence.get(e) and ledger.evidence[e].tool in GA4_TOOLS for e in c.evidence_ids):
            rep.problems.append(f"causes[{i}] ({c.cause!r}): seasonality, demand or competition needs independent "
                                "evidence (e.g. GA4 organic search) to be supported; otherwise cannot_be_determined.")
    if not any(ev.tool == "decompose_metric_change" and ev.data.get("kind") == "ratio"
               for ev in ledger.evidence.values()):
        return
    attributions = {ev.id: set(ev.data.get("change_event_ids", [])) for ev in ledger.evidence.values()
                    if ev.tool == "attribute_causes"}
    used_attr = {ledger.facts[f].evidence_id for _, t in answer.text_fields() for f in FACT_RE.findall(t)
                 if f in ledger.facts and ledger.facts[f].evidence_id in attributions}
    if len(used_attr) > 1:
        rep.problems.append(
            f"The answer cites {len(used_attr)} by-cause tables ({', '.join(sorted(used_attr))}). Cite one: call "
            "attribute_causes once with every change you label supported or cannot_be_determined, so the shares "
            "are not double-counted and add up to the total.")
    for i, c in enumerate(answer.causes):
        if c.label != "ruled_out":
            continue
        for cid in set(CHANGE_ID_RE.findall(c.cause)):
            if any(cid in attributions[e] for e in used_attr):
                rep.problems.append(
                    f"causes[{i}]: {cid} is ruled_out but still has a share in the by-cause table you cite. Call "
                    "attribute_causes again with only the changes you label supported or cannot_be_determined, "
                    "so its share counts as not explained, and cite the new table.")
    for i, c in enumerate(answer.causes):
        if c.label != "supported":
            continue
        ids = set(CHANGE_ID_RE.findall(c.cause)) or set(CHANGE_ID_RE.findall(c.evidence))
        cited = [ledger.facts[f] for f in FACT_RE.findall(c.contribution) if f in ledger.facts]
        if not ids:  # a driver that is not a change event (e.g. lost impression share): cite the decomposition
            if not any(ledger.evidence[f.evidence_id].tool in ("decompose_metric_change", "attribute_causes")
                       for f in cited if f.evidence_id in ledger.evidence):
                rep.problems.append(
                    f"causes[{i}] ({c.cause!r}) is supported: give its contribution with handles from the "
                    "decomposition (e.g. a campaign's click-volume effect) or from attribute_causes.")
            continue
        from_attr = [f for f in cited if f.evidence_id in attributions
                     and (not ids or ids & attributions[f.evidence_id])]
        if not from_attr:
            rep.problems.append(
                f"causes[{i}] ({c.cause!r}) is supported, but its contribution does not cite attribute_causes "
                f"run for {', '.join(sorted(ids)) or 'this cause'}. Call attribute_causes with the candidate "
                "change events, then cite its handles in `contribution`.")
        elif ids and not any(f.label.split(" ")[0] in ids for f in from_attr):
            rep.problems.append(
                f"causes[{i}] ({c.cause!r}) is supported, but the only part of the change attributed to it is "
                "shared with another change and cannot be split. Label it cannot_be_determined, or cite its own "
                "row of the by-cause table.")
