#!/usr/bin/env python3
"""Word- and phrase-level checks (library for analyze.py; run analyze.py, not this module).

Pattern numbers refer to references/prose.md. A hit is a candidate, not a verdict.
"""
import re

# (kind, prose.md pattern, blocking, case-sensitive, regexes)
CHECKS = [
    ("AI-PHRASE", 3, False, False, [r"\bdelve\w*", r"\bcrucial\w*", r"\bpivotal\b", r"\bintricat\w+", r"\brealm\b",
        r"\blandscape\b", r"\btapestry\b", r"\bseamless\w*", r"\bleverag\w+", r"\bunderscor\w+", r"\bshowcas\w+",
        r"\bnotably\b", r"\bplays? an? (key|vital|crucial|pivotal|important) role\b", r"\ba wide (range|array|variety) of\b",
        r"\bcutting[- ]edge\b", r"\bpowerful\b", r"\belegant\w*", r"\bunlock\w*", r"\bempower\w*", r"\bgame[- ]chang\w+",
        r"\bholistic\b", r"\bparadigm\b", r"\bnuanced\b"]),
    ("EVALUATION", 1, False, False, [r"\b(remarkabl[ye]|strikingly?|surprisingly|importantly|interestingly|naturally,|"
        r"of course|indeed,|in fact,|simply put|in short|in other words|put differently|that is to say|it turns out|"
        r"as it happens|the key (point|fact|step|ingredient|insight)|key insight|no accident|not a coincidence|"
        r"by no means|far from)\b"]),
    ("SIGNPOST", 2, False, False, [r"\bin this (section|chapter|post|article|guide|document|paper) we will\b",
        r"\blet us now turn\b", r"\bit is worth noting\b", r"\bit is important to note\b", r"\bit should be noted\b",
        r"\bneedless to say\b", r"\bas we will see\b", r"\bit goes without saying\b",
        r"\b(we (now )?(turn to|state|note|recall|emphasi[sz]e|stress|highlight|summari[sz]e)|as (we )?(noted|mentioned|"
        r"discussed|shown) (above|earlier|before)|here we|in what follows|below we)\b"]),
    ("VERDICT", 4, False, False, [r"\b(sufficient|necessary|correct|exact|true|right|safe|clean|valid) but (loose|crude|"
        r"weak|rough|slow|expensive|incomplete|limited)\b", r"\b(honest(ly)?|clean(ly)? (split|separation|answer|number|"
        r"result|picture)|sharp(ly)? (answer|statement|picture)|tidy|neat(ly)?|beautiful(ly)?|robust(ly)?|subtle|"
        r"delicate|nontrivial|non-trivial|rich structure)\b"]),
    ("HEDGE", 16, False, False, [r"\b(may|might|could) (perhaps|possibly|potentially|conceivably)\b",
        r"\bpotentially could\b", r"\bit (might|could) be argued\b",
        r"\b(in many cases|under certain conditions|depending on (?:the (?:specific )?)?context|"
        r"while (?:there are exceptions|exceptions exist)|(generally|broadly) speaking|to some extent|in some sense|"
        r"it is (?:worth (?:remembering|keeping in mind)|important to (?:remember|keep in mind)) that)\b"]),
    ("NEG-FRAME", 5, False, False, [r"\bnot (just |merely |only |simply )?[^.,;:]{2,45},? but (rather )?\b",
        r"\bnot (just|merely|only) [^.]{1,60}, it is\b",
        r", not (a|an|the|by|from|in|on|at|its|their|as|through|for|with|to|what|how|one)\b[^.;]{0,40}[.;]",
        r"\brather than (merely|simply|just)\b", r"\b(does|do) (little|nothing) more than\b|\bnothing (more|else) than\b"]),
    ("PERIPHRASIS", 6, False, False, [r"\bnever\b.{0,40}\b(anything|anyone)\b.{0,20}\b(except|but)\b",
        r"\bnothing\b.{0,30}\bexcept\b", r"\bhas yet to\b", r"\b(that|this|the) silence\b",
        r"\b(data|results?|numbers|silence|nature)\b (tells?|speaks?|whispers?|hides?)\b"]),
    ("METAPHOR", 6, False, False, [r"\b(earns? (its|their) (place|keep)|pays? (off|for itself)|turns? on (the|a|whether|how)|"
        r"has no standing|carr(y|ies) the (weight|burden|argument|story|day)|lives? (in|on|inside) (the|a|one)|"
        r"does the (job|work|heavy lifting)|buys?\b|at stake|the price (of|is)|hands? (it|them|over) (to|back)|"
        r"takes over\b|steps in\b|kicks in\b|comes? into play|enters? the picture|sets? the stage|paves? the way|"
        r"opens? the door|holds? the key|tells? the (story|whole)|the (whole|full) story|the story\b|the bottom line|"
        r"the upshot|the catch\b|the trick\b|the punchline)"]),
    ("TEASER", 8, False, True, [r"(?:^|[.]\s+)(?:Two|Three|Four|Five|Six|Several) (?:\w+ ){0,3}(?:matter|follow|stand out|"
        r"remain|are needed|differ|deserve|are worth|come from|are left)\b",
        r"\b(?:The|the) (?:answer|reason|point|catch|upshot|difference|result|lesson|moral|surprise)(?: is)?:"]),
    ("VAGUE", 9, False, False, [r"\bsignificantly\b", r"\bsubstantially\b", r"\ba large number of\b", r"\bquite\b",
        r"\b(somewhat|rather|fairly|relatively) (small|large|close|similar|different|important)\b"]),
    ("INTENSIFIER", 9, False, False, [r"\b(very|extremely|highly|truly|really|vastly|hugely) \w+"]),
    ("WORDY", 10, False, False, [r"\beach and every\b", r"\bfirst and foremost\b", r"\bin order to\b",
        r"\bdue to the fact that\b", r"\bat this point in time\b", r"\bthe fact that\b", r"\bin terms of\b",
        r"\bit is (clear|evident) that\b"]),
    ("PROCESS", 14, False, False, [r"\b(the|a|our) reader (needs|must|should|can|will|may|has)\b|\bwhat a reader\b|"
        r"\bthe one (fact|number|thing) (a|the|that)\b", r"\bread (one|two) at a time\b|\btaken one at a time\b"]),
    ("CLEFT", 24, False, True, [r"(?:^|[.;]\s+)What (?:\w+[ -]){1,7}(?:is|are|was|were)\b(?! (?:the |a )?(?:same|ratio|rate|"
        r"energy|value|number|probability|fraction|scale)\b)"]),
    ("EMPHATIC", 24, False, False, [r"\b(at all|on its own|by itself|in itself|in its own right)\."]),
    ("DOUBLE-NEG", 24, False, False, [r"\bnot (un\w+|in\w+able|without)\b|\bno (\w+ ){0,2}without\b"]),
    ("COUNT-FRAME", 11, False, False, [r"\b(?:one|two|three|four|five|six|seven|several|a few) (?:[\w-]+ ){0,2}(?:facts?|results?|"
        r"effects?|rules|lessons?|consequences?|tiers|takeaways?|observations?|insights?|principles|points|ideas?|things)\b",
        r"(?:^|[.]\s+)(?:Two|Three|Four|Five|Six|Seven|Several|A few) (?:[\w-]+ ){0,3}(?:govern|reverse|shape|drive|determine|"
        r"decide|emerge|explain|matter|follow|stand out)\b"]),
    ("INTENSIFIER2", 9, False, False, [r"\b(?:far|much|vastly|dramatically) (?:safer|better|worse|stronger|weaker|higher|lower|"
        r"larger|smaller|more|less|faster|slower)\b", r"\bidentically\b", r"\bexact\b(?!\s+(?:same|value|solution|answer|form|expression|result|match|copy|order)\b)",
        r"\bexactly\b(?!\s+(?:\d|M\b|one|two|three|four|five|six|seven|eight|nine|ten|the same|once|twice|half|zero))", r"\bstrictly dominat\w*",
        r"\bnaive(?:ly)?\b", r"\bsharp(?:ly)?\b", r"\binstinctive(?:ly)?\b", r"\bdramatic(?:ally)?\b", r"\bstriking(?:ly)?\b"]),
    ("METAPHOR2", 7, False, False, [r"\btraps?\b", r"\bknee\b", r"\bgolden rules?\b", r"\bsweet spot\b", r"\bmagic\b"]),
    ("CITE-CONTENT", 15, False, False, [r"\b(?:source|see|as (?:defined|shown|given|described) in)\s*:?\s*(?:REF|\[\d)"]),
    ("PATH", 14, False, False, [r"(?<![\w/])(?:[\w.-]+/)+[\w.-]+\.(?:py|rs|md|tex|json|txt|toml|yaml|yml|sh|csv)\b"]),
    ("RUG", 0, True, False, [r"\bit can (easily )?be shown\b", r"\bstraightforward algebra\b", r"\bstandard manipulations?\b",
        r"\bone can show\b", r"\bit is easy to (see|show|verify)\b", r"\btrivially\b", r"\bobviously\b", r"\bclearly,"]),
]
COMPILED = [(k, n, b, [re.compile(r, 0 if cs else re.I) for r in rx]) for k, n, b, cs, rx in CHECKS]
GESTURE = (r"(?i)^(what|where|why|how|when)\b|\band (its|their) \w+$|^(putting|beyond|towards?|some|more on|"
    r"a (closer )?look)\b|\b(subtleties|story|landscape|journey|big picture)\b")
HEADING = re.compile(r"\\(?:part|chapter|section|subsection|subsubsection)\*?\{([^}]*)\}|^#{1,6}[ \t]+(.+)$"
                     r"|\\begin\{(?:theorem|lemma|corollary|proposition|definition)\}\[([^\]]*)\]"
                     r"|\\begin\{\w*box\}\{([^}]*)\}", re.M)

def strip_line(ln, tex):
    if tex:
        ln = re.sub(r"(?<!\\)%.*", "", ln)
        ln = re.sub(r"\\\[.*?\\\]|\\\(.*?\\\)", " M ", ln)
        ln = re.sub(r"\\(?:c|C)ref(?:range)?\*?\{[^}]*\}(?:\{[^}]*\})?|\\(?:eq)?ref\{[^}]*\}|\\label\{[^}]*\}|"
                    r"\\cites?(?:\[[^\]]*\])*\{[^}]*\}", " REF ", ln)
        ln = re.sub(r"\\SI\{[^}]*\}\{[^}]*\}|\\num\{[^}]*\}", " NUM ", ln)
        ln = re.sub(r"\\(?:emph|textit|textbf|mathrm|text)\{([^}]*)\}", r"\1", ln)
    else:
        ln = re.sub(r"`[^`]*`", " C ", ln)
        ln = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", ln)
    return re.sub(r"\$[^$]*\$", " M ", ln)


def lineno(raw, pos):
    return raw.count("\n", 0, pos) + 1


def line_hits(lines, tex, banned):
    """Per-line pattern checks on masked lines (same numbering as the source). Returns (line, kind, rule, text, blocking)."""
    hits = []
    for i, ln in lines:
        for p in banned:
            if re.search(p, ln):
                hits.append((i, "BANNED", p, ln.strip(), True))
        p = strip_line(ln, tex)
        for kind, num, blk, rxs in COMPILED:
            seen = set()
            for m in (m for r in rxs for m in r.finditer(p)):
                if any(a <= m.start() < b for a, b in seen):
                    continue
                seen.add(m.span())
                hits.append((i, kind, f"p{num}: {m.group(0).strip()}" if num else m.group(0).strip(),
                             p[max(0, m.start() - 50):m.end() + 50].strip(), blk))
    return hits


def heading_hits(masked):
    hits, titles = [], []
    for m in HEADING.finditer(masked):
        t = next(g for g in m.groups() if g is not None).strip()
        ln = lineno(masked, m.start())
        titles.append((ln, t, m.group(0).startswith("\\section") or m.group(0).startswith("\\sub") or m.group(0).startswith("#")))
        if ":" in t or "?" in t or len(t.split()) > 6:
            hits.append((ln, "TITLE", "p13: not a short noun phrase", t, False))
        if re.search(GESTURE, t):
            hits.append((ln, "TITLE-GESTURE", "p13: gestures instead of naming content", t, False))
    for m in re.finditer(r"\\epigraph|(?:\\(?:part|chapter|section)\*?\{[^}]*\}|^#{1,6} .*)\s*\n\s*(?:\\begin\{quot|>)", masked, re.M):
        hits.append((lineno(masked, m.start()), "EPIGRAPH", "p13: epigraph or opening quotation", m.group(0), False))
    return hits, titles


def eq_punct_hits(raw):
    hits = []
    for m in re.finditer(r"(?s)\\begin\{(equation|align|gather|multline)\*?\}(.*?)\\end\{\1\*?\}", raw):
        eq = re.sub(r"\\label\{[^}]*\}|\\nonumber|\\notag|(?<!\\)%.*", "", m.group(2)).rstrip()
        if eq and eq[-1] not in ",.;:":
            hits.append((lineno(raw, m.start()), "EQ-PUNCT", "style: display equation not punctuated", eq[-60:], False))
    return hits


def dash_hits(paras, tex, maxdash=1.0):
    hits = []
    for line, p in paras:
        dashes = p.count("—") + (p.count("---") if tex else 0)
        if len(p.split()) > 20 and dashes > maxdash:
            hits.append((line, "DASH", f"p19: >{maxdash:g} em dashes in paragraph", p[:80], False))
    return hits
