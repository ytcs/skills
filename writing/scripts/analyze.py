#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "spacy>=3.8,<3.9",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""The writing skill's one analyzer: every programmatically checkable rule, in one call.

usage: analyze.py FILE [FILE ...] [--base REV | --old OLDFILE] [--content-change] [--banned TERMS.txt] [--report PATH]
       analyze.py --selftest

A git-tracked FILE is compared with HEAD (or --base REV); --old compares one FILE with OLDFILE; an untracked FILE is new
writing. Comparing adds the content guard (a stop blocks unless --content-change declares that content was meant to
change), the candidate hits the edit introduced, and the share of prose words changed.

Runs the phrase lint, heading, equation and float checks, the spaCy sentence checks (binding, locality, colon
reveals, punchlines, echoes) and, for edits, the content guard, the hits the edit introduced and how much text it
changed. Every rule in SKILL.md, references/prose.md and references/style.md has a registry row: CHECKED (deterministic),
PARTIAL (the tool finds candidates; the rule still needs a read) or MANUAL (no tool check; read for it).

Stdout: blocking and introduced hits, counts by kind, the MANUAL rules, an ATTEST line and the report path. The report
file holds every hit and the coverage table. Exit 0: every check ran, nothing blocking. Exit 1: blocking hit (banned
term, unsupported-step phrase, undeclared content change). Exit 2: INCOMPLETE, a check could not run; not a pass.
"""
import argparse
import difflib
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
VERSION = "1.0"


def ensure_spacy():
    """Re-exec under `uv run --script` (pinned spaCy and model) when this interpreter lacks them."""
    try:
        import spacy  # noqa: F401
        import en_core_web_sm  # noqa: F401
        return None
    except ImportError as e:
        if os.environ.get("WRITING_ANALYZE_REEXEC"):
            return f"spaCy/en_core_web_sm unavailable even under uv: {e}"
        uv = shutil.which("uv")
        if not uv:
            return "spaCy/en_core_web_sm missing and uv not installed (install uv, or pip install the pinned deps)"
        os.environ["WRITING_ANALYZE_REEXEC"] = "1"
        os.execv(uv, [uv, "run", "--quiet", "--script", str(Path(__file__).resolve()), *sys.argv[1:]])


# --------------------------------------------------------------------------------------------------------------
# Rule registry. Every hit kind maps to a rule here; an unmapped kind makes the run INCOMPLETE.
# status: CHECKED (the tool decides), PARTIAL (the tool finds candidates; read for the rest), MANUAL (read for it).
RULES = [
    ("S1", "SKILL", "reader, common ground and purpose named", "MANUAL", []),
    ("S2", "SKILL", "every sentence carries content; uniform pacing", "PARTIAL", ["LONG-SENT", "PUNCHLINE"]),
    ("S3", "SKILL", "one-pass parse, Given before New, short subjects", "PARTIAL", ["HEAVY", "SVDIST", "GARDEN"]),
    ("S4", "SKILL", "remove the patterns of references/prose.md", "PARTIAL", []),
    ("S5", "SKILL", "register of the field and venue", "MANUAL", []),
    ("S6", "SKILL", "arrangement: nothing used before it is defined", "PARTIAL", ["FORWARD-REF", "ACRONYM"]),
    ("S7", "SKILL", "concise; titles short noun phrases", "PARTIAL", ["TITLE", "TITLE-GESTURE", "EPIGRAPH"]),
    ("S8", "SKILL", "standalone: no process, internal labels or paths", "PARTIAL", ["BANNED", "PROCESS", "PATH"]),
    ("S9", "SKILL", "citations attribute, never carry the argument", "PARTIAL", ["CITE-CONTENT"]),
    ("S10", "SKILL", "venue conventions", "MANUAL", []),
    ("S11", "SKILL", "calibrated claims; scope factored; assert then bound", "PARTIAL", ["HEDGE", "SVDIST"]),
    ("S12", "SKILL", "every equation and number derived or cited", "PARTIAL", ["RUG"]),
    ("p1", "prose", "low-content gestures, aphoristic one-liners", "PARTIAL", ["EVALUATION", "PUNCHLINE", "ELLIPSIS"]),
    ("p2", "prose", "self-narration", "PARTIAL", ["SIGNPOST"]),
    ("p3", "prose", "inflated vocabulary", "PARTIAL", ["AI-PHRASE"]),
    ("p4", "prose", "praise, verdicts, anthropomorphism", "PARTIAL", ["VERDICT"]),
    ("p5", "prose", "negation framing", "PARTIAL", ["NEG-FRAME", "MIRROR"]),
    ("p6", "prose", "periphrasis and metaphor verbs", "PARTIAL", ["PERIPHRASIS", "METAPHOR"]),
    ("p7", "prose", "invented metaphor vocabulary", "PARTIAL", ["METAPHOR2"]),
    ("p8", "prose", "teasers and colon reveals", "PARTIAL", ["TEASER", "COLON-REVEAL"]),
    ("p9", "prose", "vague quantifiers and intensifiers", "PARTIAL", ["VAGUE", "INTENSIFIER", "INTENSIFIER2"]),
    ("p10", "prose", "wordiness and nominalisation", "PARTIAL", ["WORDY"]),
    ("p11", "prose", "abstract category frames, count-teasers", "PARTIAL", ["COUNT-FRAME", "ORDINAL", "COUNT-MISMATCH"]),
    ("p12", "prose", "restatement", "PARTIAL", ["ECHO", "ELLIPSIS", "MIRROR"]),
    ("p13", "prose", "gesturing titles", "PARTIAL", ["TITLE", "TITLE-GESTURE", "EPIGRAPH"]),
    ("p14", "prose", "process artifacts", "PARTIAL", ["PROCESS", "PATH", "BANNED"]),
    ("p15", "prose", "citations as content", "PARTIAL", ["CITE-CONTENT"]),
    ("p16", "prose", "stacked hedges, defensive caveats", "PARTIAL", ["HEDGE"]),
    ("p17", "prose", "inline caveat wedges, unfactored scope", "PARTIAL", ["SVDIST", "HEAVY"]),
    ("p18", "prose", "reflexive triads", "PARTIAL", ["TRIAD"]),
    ("p19", "prose", "dash overuse", "CHECKED", ["DASH"]),
    ("p20", "prose", "uniform rhythm, surprisal spikes", "PARTIAL", ["MONOTONY", "LONG-SENT", "PUNCHLINE"]),
    ("p21", "prose", "bullets instead of argument", "PARTIAL", ["BULLET-ARG"]),
    ("p22", "prose", "unanchored referents", "PARTIAL", ["PROP", "PRON", "PTR"]),
    ("p23", "prose", "unannotated master equations", "MANUAL", []),
    ("p24", "prose", "clefts, emphatics, double negatives", "PARTIAL", ["CLEFT", "EMPHATIC", "DOUBLE-NEG"]),
    ("p25", "prose", "trailing participles, noun stacks", "PARTIAL", ["PARTICIPLE", "NSTACK"]),
    ("p26", "prose", "binding, dependency distance, parse depth", "PARTIAL",
     ["PRON", "PROP", "PTR", "DANGLING", "KIND", "REL", "CHAIN", "GARDEN", "HEAVY", "PPCHAIN", "APPOS", "MDD", "DEPTH"]),
    ("p27", "prose", "presupposition without context", "MANUAL", []),
    ("p28", "prose", "moves that answer no open question", "MANUAL", []),
    ("st-emph", "style", "bold only for names and run-in heads", "PARTIAL", ["EMPH-NUM", "EMPH-WORD"]),
    ("st-spell", "style", "one spelling convention", "PARTIAL", ["SPELLING-MIX"]),
    ("st-person", "style", "one person (we / you) for the venue", "MANUAL", []),
    ("st-numwords", "style", "words for one to nine outside technical counts", "MANUAL", []),
    ("st-abbr", "style", "abbreviations defined at first use", "PARTIAL", ["ACRONYM"]),
    ("st-lists", "style", "lists only for enumerable items", "PARTIAL", ["BULLET-ARG"]),
    ("st-eqref", "style", "numbered equations are referred to", "CHECKED", ["EQ-UNREF"]),
    ("st-eqpunct", "style", "equations punctuated as sentences", "CHECKED", ["EQ-PUNCT"]),
    ("st-symbols", "style", "every symbol defined at first use", "MANUAL", []),
    ("st-units", "style", "unit system stated; thin space before units", "MANUAL", []),
    ("st-floats", "style", "every figure and table cited in the text", "CHECKED", ["FLOAT-UNREF"]),
    ("st-captions", "style", "captions stand alone", "MANUAL", []),
    ("st-cite", "style", "one citation style; specific locations", "MANUAL", []),
    ("st-labels", "style", "labels and links, no hard-coded numbers", "CHECKED", ["HARDREF"]),
    ("st-abbrform", "style", "one abbreviation form (Fig./Figure, Sect./Section)", "CHECKED", ["ABBR-MIX"]),
    ("st-headcase", "style", "one heading case convention", "CHECKED", ["HEADING-CASE"]),
    ("st-build", "style", "build: boxes and floats on the page", "MANUAL", []),
    ("E1", "edit", "language edit leaves content unchanged", "CHECKED", ["GUARD-STOP"]),
    ("E2", "edit", "candidate hits the edit introduced (fix or justify each); share of prose changed", "PARTIAL", ["INTRODUCED"]),
    ("R1", "review", "cold-reader review (references/reader-review.md)", "MANUAL", []),
]
KIND_RULES = {}
for rid, _, _, _, kinds in RULES:
    for k in kinds:
        KIND_RULES.setdefault(k, []).append(rid)
BLOCKING = {"BANNED", "RUG", "GUARD-STOP"}

# --------------------------------------------------------------------------------------------------------------
# Source model: masked text keeps line numbers, drops preamble, comments, pictures, tables and code.
PICTURE_ENVS = r"tikzpicture|axis|tabular\*?|tabularx|longtable|verbatim|lstlisting|minted|comment"
DISPLAY_ENVS = r"equation|align|gather|multline|eqnarray|displaymath"


def blank(m, fill=""):
    return fill + "\n" * m.group(0).count("\n")


def mask(raw, tex):
    if not tex:
        t = re.sub(r"(?s)<!--.*?-->", blank, raw)
        t = re.sub(r"(?ms)^```.*?^```", blank, t)
        return re.sub(r"(?m)^\|.*$", "", t)
    lines = raw.split("\n")
    b = next((i for i, ln in enumerate(lines) if "\\begin{document}" in ln), -1)
    e = next((i for i, ln in enumerate(lines) if "\\end{document}" in ln), len(lines))
    lines = ["" if i <= b or i >= e else re.sub(r"(?<!\\)%.*", "", ln) for i, ln in enumerate(lines)]
    t = "\n".join(lines)
    t = re.sub(r"(?s)\\begin\{(%s)\}.*?\\end\{\1\}" % PICTURE_ENVS, blank, t)
    t = re.sub(r"(?s)\\begin\{(%s)\*?\}.*?\\end\{\1\*?\}" % DISPLAY_ENVS, lambda m: blank(m, " $Xeq$ "), t)
    t = re.sub(r"(?s)\\\[.*?\\\]", lambda m: blank(m, " $Xeq$ "), t)
    return t


def brace_arg(s, i):
    """s[i] == '{': return (content, end index) of the balanced group."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    return s[i + 1:], len(s)


NODE = re.compile(r"\bnode\b(?:\[[^\]]*\])?(?:\s*\([^)]*\))?(?:\s*at\s*\([^)]*\))?\s*\{"
                  r"|\b(?:title|[xy]label)=\{|\\addlegendentry\{")


def picture_labels(raw):
    """Text drawn inside TikZ/pgfplots pictures: node text, titles, axis labels, legend entries."""
    out = []
    for m in re.finditer(r"(?s)\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", raw):
        body = re.sub(r"(?<!\\)%.*", "", m.group(0))
        for n in NODE.finditer(body):
            txt, _ = brace_arg(body, n.end() - 1)
            plain = re.sub(r"\\\\", " ", txt)
            if len(re.findall(r"[A-Za-z]{3,}", re.sub(r"\\[A-Za-z]+", " ", plain))) >= 2:
                out.append((raw.count("\n", 0, m.start()) + body.count("\n", 0, n.start()) + 1, re.sub(r"\s+", " ", plain).strip()))
    return out


def paragraphs(masked, tex):
    """(line, cleaned text) per paragraph; list items and box/env boundaries start new paragraphs."""
    import binding
    src = masked
    paras, buf, start = [], [], 1
    brk = re.compile(r"^\s*(\\item\b|\\begin\{|\\end\{|\\(sub)*section|\\caption)" if tex else r"^\s*([-*+] |\d+[.)] )")
    for i, ln in enumerate(src.split("\n") + [""], 1):
        if ln.strip() == "" or brk.match(ln):
            if buf:
                paras.append((start, "\n".join(buf)))
            buf, start = [], i
            if ln.strip() == "":
                continue
        if not buf:
            start = i
        buf.append(ln)
    out = []
    for line, p in paras:
        c = binding.clean(p) if tex else re.sub(r"\s+", " ", binding.md_pre(p)).strip()
        if len(c.split()) >= 3 and re.search(r"[a-z]{3,}", c):
            out.append((line, c))
    return out


# --------------------------------------------------------------------------------------------------------------
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
COUNT_LEAD = r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:[\w-]+\s+){0,2}[\w-]+s\s*(?:\([^)]*\))?\s*$"
AUX_END = {"can", "could", "will", "would", "shall", "should", "may", "might", "must", "do", "does", "did", "is", "are",
           "was", "were", "has", "have", "had", "so", "too", "either", "not"}
ACR_OK = {"UI", "URL", "API", "PDF", "CPU", "GPU", "HTML", "CSS", "JSON", "USA", "UK", "EU", "AI", "OK", "ID", "IO",
          "PhD", "TV", "FAQ", "HTTP", "HTTPS", "SQL", "XML", "CSV", "RAM", "OS", "NB", "II", "III", "IV", "VI", "VII"}
SPELL = [("ise", r"\b(\w+)is(e|es|ed|ing|ation)\b", r"\b(\w+)iz(e|es|ed|ing|ation)\b"),
         ("our", r"\b(colou?r|behaviou?r|favou?r|labou?r|neighbou?r|honou?r)\w*", None),
         ("re", r"\b(centre|metre|fibre)s?\b", r"\b(center|meter|fiber)s?\b"),
         ("yse", r"\banalys(e|es|ed|ing)\b", r"\banalyz(e|es|ed|ing)\b"),
         ("ll", r"\b(modell|label?l|travell|cancell)(ed|ing)\b", r"\b(model|label|travel|cancel)(ed|ing)\b")]
ISE_STOP = {"wise", "rise", "raise", "praise", "precise", "concise", "promise", "premise", "expertise", "exercise",
            "advertise", "advise", "compromise", "surprise", "enterprise", "otherwise", "likewise", "noise", "poise",
            "franchise", "televise", "revise", "supervise", "improvise", "devise", "comprise", "despise", "chastise",
            "arise", "disguise", "cruise", "bruise", "paradise", "merchandise", "treatise", "excise", "incise", "size",
            "prize", "seize", "baptize"}


def locate(cl, line, txt):
    """Source line of a sentence: first line at or after its paragraph start that holds its opening words."""
    probe = " ".join(txt.split()[:3])
    for i in range(line, min(line + 80, len(cl) + 1)):
        if probe and probe in cl.get(i, ""):
            return i
    return line


def sentence_hits(paras, nlp, cl):
    """spaCy sentence checks: binding/locality flags plus colon reveals, punchlines, echoes, mirrors, triads."""
    import binding
    hits, lens, sents = [], [], []
    for pline, p in paras:
        doc = nlp(p)
        prev = None
        for s in doc.sents:
            fl, n = binding.flags(s, prev)
            txt = s.text.strip()
            line = locate(cl, pline, txt)
            for f in fl:
                kind = f.split("[")[0]
                hits.append((line, kind, f"binding: {f}", txt, False))
            words = [t for t in s if not t.is_punct]
            nw = len(words)
            lens.append((line, nw, txt))
            if nw > 45:
                hits.append((line, "LONG-SENT", "S2: >45 words", txt, False))
            if prev is not None:
                pw = len([t for t in prev if not t.is_punct])
                if nw <= 6 and pw >= 18:
                    hits.append((line, "PUNCHLINE", "p1/p20: short sentence after a long one", txt, False))
                ca = {t.lemma_.lower() for t in prev if t.pos_ in ("NOUN", "PROPN", "VERB", "ADJ") and not t.is_stop
                      and t.text not in binding.PLACEHOLDERS}
                cb = {t.lemma_.lower() for t in s if t.pos_ in ("NOUN", "PROPN", "VERB", "ADJ") and not t.is_stop
                      and t.text not in binding.PLACEHOLDERS}
                if len(ca & cb) >= 4 and len(ca & cb) / len(ca | cb) >= 0.5:
                    hits.append((line, "ECHO", "p12: repeats most content words of the previous sentence", txt, False))
                ra, rb = prev.root, s.root
                nega = any(t.dep_ == "neg" or t.lower_ in ("never", "no", "cannot") for t in prev)
                negb = any(t.dep_ == "neg" or t.lower_ in ("never", "no", "cannot") for t in s)
                if nega != negb and (ra.lemma_ == rb.lemma_ or (ca & cb and nw <= 6)):
                    hits.append((line, "MIRROR", "p5/p12: restates the previous sentence with the opposite polarity", txt, False))
            toks = [t for t in s if not t.is_space]
            if len(toks) > 2 and toks[0].lower_ in ("this", "that", "these", "those", "such") and toks[1].pos_ == "NOUN":
                prevn = {t.lemma_.lower() for t in prev if t.pos_ in ("NOUN", "PROPN")} if prev is not None else set()
                if toks[1].lemma_.lower() not in prevn:
                    hits.append((line, "PTR", f"p26: '{toks[0].text} {toks[1].text}' names nothing in the previous sentence",
                                 txt, False))
            if toks and toks[0].tag_ == "VBG" and toks[0].dep_ in ("advcl", "csubj", "pcomp"):
                subj = [c for c in s.root.children if c.dep_ in ("nsubj", "nsubjpass")]
                if subj and subj[0].lower_ not in ("we", "you", "i", "players", "player", "they", "one") and subj[0].i > toks[0].i:
                    hits.append((line, "DANGLING", f"p26: opening '{toks[0].text} ...' has subject '{subj[0].text}'", txt, False))
            last = [t for t in s if not t.is_punct]
            if last and nw <= 8 and (last[-1].lower_ in AUX_END and last[-1].pos_ in ("AUX", "VERB", "ADV", "PART")):
                hits.append((line, "ELLIPSIS", "p1/p12: elliptical punchline (ends on an auxiliary)", txt, False))
            for t in s:
                if t.text == ":" and t.i > s.start:
                    left, right = s.doc[s.start:t.i], s.doc[t.i + 1:s.end]
                    fin = lambda sp: any("Fin" in x.morph.get("VerbForm") or any(c.dep_ in ("nsubj", "nsubjpass") for c in x.children)
                                         for x in sp if x.pos_ in ("VERB", "AUX"))
                    lw = len([x for x in left if not x.is_punct])
                    rw = len([x for x in right if not x.is_punct])
                    if lw <= 14 and rw >= 3 and fin(left) and fin(right) and not right.text.strip().startswith(("if ", "Xeq")):
                        hits.append((line, "COLON-REVEAL", f"p8: colon reveal after '{left[-4:].text}'", txt, False))
                        break
            tags = "".join("A" if t.pos_ == "ADJ" else "," if t.text == "," else "C" if t.pos_ == "CCONJ" else "x" for t in s)
            m3 = re.search(r"A,A,?CA", tags)
            if m3:
                hits.append((line, "TRIAD", f"p18: adjective triad '{s[m3.start():m3.end()].text}'", txt, False))
            sents.append((pline, txt))
            prev = s
    seen_para = Counter()
    for line, txt in sents:
        if re.match(r"(First|Second|Third|Fourth|Fifth|Finally|Lastly),", txt):
            seen_para[line] += 1
    for line, n in seen_para.items():
        if n >= 3:
            hits.append((line, "ORDINAL", "p11: First/Second/Third scaffolding", f"{n} ordinal openers", False))
    for k in range(len(lens) - 8):
        window = [n for _, n, _ in lens[k:k + 8]]
        if sum(window) / 8 > 8 and (max(window) - min(window)) <= 6:
            hits.append((lens[k][0], "MONOTONY", "p20: 8 sentences of near-equal length", lens[k][2], False))
            break
    return hits


def list_items(t, start):
    """Count top-level \\item entries of the list environment opening at t[start:]."""
    depth, n = 0, 0
    for m in re.finditer(r"\\begin\{(itemize|enumerate|description)\}|\\end\{(itemize|enumerate|description)\}|\\item\b", t[start:]):
        if m.group(1):
            depth += 1
        elif m.group(2):
            depth -= 1
            if depth == 0:
                return n
        elif depth == 1:
            n += 1
    return n


def structure_hits(raw, masked, tex, titles):
    hits = []
    ln = lambda pos, s=masked: s.count("\n", 0, pos) + 1
    # count word in a lead-in vs the list that follows it
    if tex:
        for m in re.finditer(r"([^.\n]*(?:\n[^.\n]*){0,2}):\s*\n\s*\\begin\{(itemize|enumerate)\}", masked):
            lead = m.group(1)
            w = [NUMWORD[x.lower()] for x in re.findall(COUNT_LEAD, lead.strip(), re.I)]
            if w:
                n = list_items(masked, m.end() - len(f"\\begin{{{m.group(2)}}}"))
                if n and w[-1] != n:
                    hits.append((ln(m.start(2)), "COUNT-MISMATCH", f"p11: lead-in says {w[-1]}, list has {n} items",
                                 lead.strip()[-100:], False))
    else:
        lines = masked.split("\n")
        for i, l in enumerate(lines):
            if l.rstrip().endswith(":"):
                w = [NUMWORD[x.lower()] for x in re.findall(COUNT_LEAD, l.rstrip().rstrip(":"), re.I)]
                j, n = i + 1, 0
                while j < len(lines) and (re.match(r"^([-*+] |\d+[.)] )", lines[j]) or (n and lines[j].startswith("  "))):
                    n += bool(re.match(r"^([-*+] |\d+[.)] )", lines[j]))
                    j += 1
                if w and n and w[-1] != n:
                    hits.append((i + 1, "COUNT-MISMATCH", f"p11: lead-in says {w[-1]}, list has {n} items", l.strip(), False))
    # emphasis bolding
    bolds = re.findall(r"\\textbf\{([^{}]*)\}|\*\*([^*]+)\*\*", masked)
    freq = Counter((a or b).strip() for a, b in bolds)
    for i, l in enumerate(masked.split("\n"), 1):
        for m in re.finditer(r"\\(?:textbf|mathbf)\{([^{}]*)\}|\*\*([^*]+)\*\*", l):
            c = (m.group(1) if m.group(1) is not None else m.group(2)).strip()
            before = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?\s*|^\s*([-*+]|\d+[.)])\s+|[{}]", "", l[:m.start()]).strip()
            if re.sub(r"\\pm|\\%|\$|[\s(),.%+\-–g]", "", c).isdigit():
                hits.append((i, "EMPH-NUM", "st-emph: bolded number", l.strip()[:120], False))
            elif before and not before.endswith((":", "(")) and freq[c] < 3 and not c.endswith(":") and m.group(0).startswith(("\\textbf", "**")):
                hits.append((i, "EMPH-WORD", f"st-emph: mid-sentence bold '{c[:40]}'", l.strip()[:120], False))
    # undefined acronyms (first use without a parenthesised definition)
    import binding
    plain = [(l, binding.clean(x) if tex else x) for l, x in enumerate(masked.split("\n"), 1)]
    first = {}
    lower_words = set(re.findall(r"\b[a-z]{2,}\b", " ".join(x for _, x in plain)))
    for l, x in plain:
        for m in re.finditer(r"(?<![\w$\\-])([A-Z]{2,})s?(?![\w-])", x):
            a = m.group(1)
            if a in ACR_OK or a in first or a.lower() in lower_words:
                continue
            if re.search(r"\b[A-Z]{2,}\b[\s,]+(?:or |and )?$", x[:m.start()]) or re.match(r"[\s,]+(?:or |and )?[A-Z]{2,}\b", x[m.end():]):
                continue  # a run of capitalised labels (CLEAR, LOST), not an abbreviation
            ctx = x[max(0, m.start() - 3):m.end() + 3]
            first[a] = (l, "(" in ctx and ")" in ctx, x.strip()[:120])
    for a, (l, ok, ctx) in first.items():
        if not ok:
            hits.append((l, "ACRONYM", f"st-abbr: '{a}' not defined at first use", ctx, False))
    # spelling convention
    body = " ".join(x for _, x in plain).lower()
    for name, br, am in SPELL:
        bn = [w for w in re.findall(br, body)] if br else []
        if name == "ise":
            bn = [m for m in re.finditer(br, body) if m.group(0) not in ISE_STOP and len(m.group(1)) > 2]
            an = [m for m in re.finditer(am, body) if m.group(0) not in ISE_STOP and len(m.group(1)) > 2]
        elif name == "our":
            bn = [m for m in re.finditer(r"\b(colour|behaviour|favour|labour|neighbour|honour)\w*", body)]
            an = [m for m in re.finditer(r"\b(color|behavior|favor|labor|neighbor|honor)\w*", body)]
        else:
            bn, an = list(re.finditer(br, body)), list(re.finditer(am, body))
        if bn and an:
            hits.append((0, "SPELLING-MIX", f"st-spell: British and American -{name} both used",
                         f"{bn[0].group(0)} / {an[0].group(0)}", False))
    # heading case
    cases = set()
    for l, t, sec in titles:
        if not sec:
            continue
        ws = [w for w in re.sub(r"\\\w+\{([^}]*)\}|\$[^$]*\$", r"\1", t).split() if re.match(r"[A-Za-z]", w)]
        later = [w for w in ws[1:] if len(w) > 3]
        if later:
            cases.add("title" if all(w[0].isupper() for w in later) else "sentence")
    if len(cases) > 1:
        hits.append((titles[0][0] if titles else 0, "HEADING-CASE", "st-headcase: Title Case and sentence case mixed", "", False))
    if not tex:
        item, start = [], 0
        for i, l in enumerate(masked.split("\n") + [""], 1):
            if re.match(r"^\s*([-*+] |\d+[.)] )", l) or not l.strip():
                if len(re.findall(r"[A-Za-z]{2,}", " ".join(item))) > 60:
                    hits.append((start, "BULLET-ARG", "p21: list item carries an argument (>60 words)", " ".join(item)[:100], False))
                item, start = ([l], i) if l.strip() else ([], i)
            elif item:
                item.append(l)
        return hits
    # references, floats, equations
    labels = {}
    section_of, cur = {}, 0
    for m in re.finditer(r"\\section\*?\{|\\label\{([^}]*)\}", masked):
        if m.group(1) is None:
            cur += 1
            continue
        labels[m.group(1)] = (ln(m.start()), cur)
    for m in re.finditer(r"\\label\{([^}]*)\}", raw):
        if m.group(1) not in labels:
            pre = raw[:m.start()]
            labels[m.group(1)] = (raw.count("\n", 0, m.start()) + 1, len(re.findall(r"\\section\*?\{", pre)))
    refs = [(m.group(1), ln(m.start(), raw), len(re.findall(r"\\section\*?\{", raw[:m.start()])))
            for m in re.finditer(r"\\(?:[cC]ref|ref|eqref|autoref|pageref)\*?\{([^}]*)\}", raw)]
    refd = Counter(k.strip() for r, _, _ in refs for k in r.split(","))
    for m in re.finditer(r"(?s)\\begin\{(figure|table)\*?\}(.*?)\\end\{\1\*?\}", raw):
        for lab in re.findall(r"\\label\{([^}]*)\}", m.group(2)):
            if not refd[lab]:
                hits.append((ln(m.start(), raw), "FLOAT-UNREF", f"st-floats: {m.group(1)} '{lab}' never cited", lab, False))
    for m in re.finditer(r"(?s)\\begin\{(equation|align|gather|multline)\}(.*?)\\end\{\1\}", raw):
        labs = re.findall(r"\\label\{([^}]*)\}", m.group(2))
        if not labs:
            hits.append((ln(m.start(), raw), "EQ-UNREF", "st-eqref: numbered equation without a label", m.group(2).strip()[:60], False))
        for lab in labs:
            if not refd[lab]:
                hits.append((ln(m.start(), raw), "EQ-UNREF", f"st-eqref: equation '{lab}' numbered but never referred to", lab, False))
    for r, rl, rsec in refs:
        for k in (x.strip() for x in r.split(",")):
            if k not in labels or k.startswith(("sec:", "ch:", "app:")):
                continue
            tl, tsec = labels[k]
            if re.match(r"(fig|tab)", k):
                if tsec > rsec:
                    hits.append((rl, "FORWARD-REF", f"S6: cites {k}, which sits in a later section", k, False))
            elif tl > rl:
                hits.append((rl, "FORWARD-REF", f"S6: uses {k} before it is stated", k, False))
    for i, l in enumerate(masked.split("\n"), 1):
        for m in re.finditer(r"\b(Section|Sect\.|Figure|Fig\.|Table|Eq\.|Equation|Theorem|Lemma|Appendix|Chapter)s?~?\s+\d", l):
            hits.append((i, "HARDREF", "st-labels: hard-coded cross-reference number", l.strip()[:120], False))
    for a, b in (("Fig.", "Figure"), ("Sect.", "Section"), ("Eq.", "Equation"), ("Chap.", "Chapter")):
        ua = re.search(re.escape(a) + r"~?\\(?:[cC]?ref|eqref)", masked)
        ub = re.search(r"\b" + b + r"s?~?\\(?:[cC]?ref|eqref)", masked)
        if ua and ub:
            hits.append((ln(ua.start()), "ABBR-MIX", f"st-abbrform: both '{a}' and '{b}' before references", "", False))
    # bullets carrying an argument
    for m in re.finditer(r"(?s)\\item\b(.*?)(?=\\item\b|\\end\{(?:itemize|enumerate)\})", raw):
        body_ = m.group(1)
        words = len(re.findall(r"[A-Za-z]{2,}", re.sub(r"\$[^$]*\$", " ", body_)))
        if re.search(r"\\begin\{(equation|align)", body_) or words > 60:
            hits.append((ln(m.start(), raw), "BULLET-ARG", "p21: list item carries an argument (equation or >60 words)",
                         re.sub(r"\s+", " ", body_).strip()[:100], False))
    return hits


def analyze_text(raw, tex, banned, nlp):
    import lint
    masked = mask(raw, tex)
    hits = lint.line_hits(list(enumerate(masked.split("\n"), 1)), tex, banned)
    hits += [(l, k, r, t, b) for (l, k, r, t, b) in lint.line_hits(picture_labels(raw), tex, banned) if k != "BANNED"]
    if banned:
        hits += [(l, "BANNED", p, t, True) for l, t in picture_labels(raw) for p in banned if re.search(p, t)]
    hh, titles = lint.heading_hits(masked)
    hits += hh
    hits += lint.eq_punct_hits(raw) if tex else []
    paras = paragraphs(masked, tex)
    hits += lint.dash_hits(paras, tex)
    import binding
    cl = {i: (binding.clean(l) if tex else l) for i, l in enumerate(masked.split("\n"), 1)}
    hits += sentence_hits(paras, nlp, cl)
    hits += structure_hits(raw, masked, tex, titles)
    prose = " ".join(p for _, p in paras)
    return hits, prose


def git_old(rev, f):
    rel = subprocess.run(["git", "ls-files", "--full-name", f], capture_output=True, text=True,
                         cwd=Path(f).resolve().parent).stdout.strip()
    if not rel:
        raise RuntimeError(f"{f} is not tracked by git")
    r = subprocess.run(["git", "show", f"{rev}:{rel}"], capture_output=True, text=True, cwd=Path(f).resolve().parent)
    if r.returncode:
        raise RuntimeError(f"git show {rev}:{rel} failed: {r.stderr.strip()}")
    return r.stdout


def norm(t):
    return re.sub(r"\W+", " ", t).strip().lower()


def introduced(old, new):
    """Candidate hits the edit created. Phrase-lint kinds compare counts of (kind, matched term); sentence kinds need a
    same-kind old hit on a similar sentence (difflib ratio >= 0.6)."""
    import lint
    phrase = {k for k, *_ in lint.CHECKS} | {"EMPH-NUM", "EMPH-WORD", "ACRONYM", "EQ-UNREF", "FLOAT-UNREF", "HARDREF"}
    left = Counter((h[1], h[2]) for h in old if h[1] in phrase)
    pool = {}
    for h in old:
        if h[1] not in phrase:
            pool.setdefault(h[1], []).append(norm(h[3]))
    out = []
    for h in sorted(new):
        if h[1] in BLOCKING:
            continue
        if h[1] in phrase:
            if left[(h[1], h[2])] > 0:
                left[(h[1], h[2])] -= 1
                continue
        else:
            cands, t = pool.get(h[1], []), norm(h[3])
            best = max(range(len(cands)), key=lambda i: difflib.SequenceMatcher(None, cands[i], t).ratio(), default=None)
            if best is not None and difflib.SequenceMatcher(None, cands[best], t).ratio() >= 0.6:
                cands.pop(best)
                continue
        out.append((h[0], "INTRODUCED", f"E2: new {h[1]} ({h[2]})", h[3], False))
    return out


def registry_drift():
    """Numbered rules in SKILL.md and patterns in references/prose.md that have no registry row."""
    ids = {r[0] for r in RULES}
    missing = []
    skill = (HERE.parent / "SKILL.md").read_text(encoding="utf-8")
    sec = skill.split("## Rules", 1)[1].split("\n## ", 1)[0] if "## Rules" in skill else ""
    missing += [f"S{n}" for n in re.findall(r"(?m)^(\d+)\. ", sec) if f"S{n}" not in ids]
    prose = (HERE.parent / "references" / "prose.md").read_text(encoding="utf-8")
    missing += [f"p{n}" for n in re.findall(r"(?m)^(\d+)\. \*\*", prose) if f"p{n}" not in ids]
    return missing


def run(files, base, oldfile, content_change, banned, nlp):
    """Analyze each file; returns (hits as (file, line, kind, rule, text, blocking), edit notes, stamps, modes, incomplete)."""
    allhits, out, stamps, modes, incomplete = [], [], [], [], []
    for f in files:
        raw = Path(f).read_text(encoding="utf-8")
        tex = f.endswith(".tex")
        stamps.append(f"{f}@{hashlib.sha256(raw.encode()).hexdigest()[:12]}")
        try:
            if nlp is None:
                raise RuntimeError("no spaCy model")
            hits, prose = analyze_text(raw, tex, banned, nlp)
        except Exception as e:  # noqa: BLE001
            incomplete.append(f"{f}: analysis failed: {type(e).__name__}: {e}")
            continue
        old = None
        try:
            if oldfile:
                old, mode = Path(oldfile).read_text(encoding="utf-8"), f"edit vs {oldfile}"
            else:
                old, mode = git_old(base or "HEAD", f), f"edit vs {base or 'HEAD'}"
        except Exception as e:  # noqa: BLE001
            if base or oldfile:
                incomplete.append(f"{f}: no base text: {e}")
            mode = "new (untracked)"
        modes.append(mode)
        if old is not None:
            try:
                import content_guard
                stops, notes = content_guard.compare(old, raw, tex)
                hits += [(0, "GUARD-STOP", "E1: content changed" + (" (declared)" if content_change else ""), s,
                          not content_change) for s in stops]
                ohits, oprose = analyze_text(old, tex, banned, nlp)
                hits += introduced(ohits, hits)
                split = lambda t: [x for x in re.split(r"(?<=[.!?])\s+", t) if x.strip()]
                pool = Counter(split(oprose))
                changed = 0
                for x in split(prose):
                    if pool[x] > 0:
                        pool[x] -= 1  # unchanged sentence, possibly moved
                    else:
                        changed += len(x.split())
                ow = oprose.split()
                out.append(f"{f}: {mode}: {changed} of {len(ow)} prose words are in new or changed sentences "
                           f"({100 * changed / max(len(ow), 1):.1f}%; moved sentences not counted); "
                           f"candidate hits before {len(ohits)}, after {len([h for h in hits if h[1] not in ('INTRODUCED', 'GUARD-STOP')])}"
                           + (f"; guard notes: {'; '.join(notes)}" if notes else ""))
            except Exception as e:  # noqa: BLE001
                incomplete.append(f"{f}: edit checks failed: {type(e).__name__}: {e}")
        unknown = {h[1] for h in hits} - set(KIND_RULES)
        if unknown:
            incomplete.append(f"{f}: hit kinds with no registered rule: {sorted(unknown)}")
        allhits += [(f,) + h for h in hits]
    allhits.sort(key=lambda h: (h[0], h[1], h[2]))
    return allhits, out, stamps, modes, incomplete


def selftest(nlp):
    """Run fixtures/cases.md (positives and negatives per kind) and fixtures/cases.tex; report recall and false alarms."""
    fx = HERE / "fixtures"
    rows, fails = [], 0
    for path in sorted(fx.glob("cases.*")):
        tex = path.suffix == ".tex"
        blocks = re.split(r"(?m)^%% (POS|NEG) ([A-Z0-9-]+)\s*$", path.read_text(encoding="utf-8"))
        for i in range(1, len(blocks), 3):
            want, kind, body = blocks[i], blocks[i + 1], blocks[i + 2]
            src = ("\\begin{document}\n" + body + "\n\\end{document}\n") if tex else body
            hits, _ = analyze_text(src, tex, [], nlp)
            got = any(h[1] == kind for h in hits)
            ok = got if want == "POS" else not got
            fails += not ok
            rows.append(f"{'ok  ' if ok else 'FAIL'} {want} {kind:<14} {path.name}: {body.strip().splitlines()[0][:90]}")
    kinds = set(KIND_RULES) - {"GUARD-STOP", "INTRODUCED", "BANNED"}
    tested = {r.split()[2] for r in rows if " POS " in r}
    untested = sorted(kinds - tested)
    print("\n".join(rows))
    print(f"selftest: {len(rows)} cases, {fails} failed; kinds without a positive case: {', '.join(untested) or 'none'}")
    return 1 if fails or untested else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--base")
    g.add_argument("--old")
    ap.add_argument("--content-change", action="store_true")
    ap.add_argument("--banned")
    ap.add_argument("--report")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.old and len(a.files) != 1:
        ap.error("--old takes exactly one FILE")
    if not a.files and not a.selftest:
        ap.error("give at least one FILE")
    incomplete = [f"rule registry lacks rows for {', '.join(m)}" for m in [registry_drift()] if m]
    err = ensure_spacy()
    nlp = None
    if err:
        incomplete.append(f"sentence checks: {err}")
    else:
        try:
            import binding
            nlp = binding.load_nlp()
        except Exception as e:  # noqa: BLE001
            incomplete.append(f"sentence checks: {e}")
    if a.selftest:
        if incomplete:
            print("\n".join(f"INCOMPLETE: {x}" for x in incomplete))
            return 2
        return selftest(nlp)
    banned = []
    if a.banned:
        banned = [l.strip() for l in open(a.banned, encoding="utf-8") if l.strip() and not l.startswith("#")]
    allhits, out, stamps, modes, inc = run(a.files, a.base, a.old, a.content_change, banned, nlp)
    incomplete += inc
    edit = any(m.startswith("edit") for m in modes)
    fmt = lambda h: f"{h[0]}:{h[1]}: [{h[2]}{'!' if h[5] else ''}] {h[3]} :: {re.sub(chr(10), ' ', h[4])[:160]}"
    counts = Counter(h[2] for h in allhits)
    cov = ["COVERAGE (rule | status | hits | kinds)"]
    for rid, src, title, status, kinds in RULES:
        st = "N/A (new)" if rid.startswith("E") and not edit else status
        cov.append(f"  {rid:<11} {st:<9} {sum(counts[k] for k in kinds):>4}  {title}" + (f"  [{', '.join(kinds)}]" if kinds else ""))
    nblock = sum(1 for h in allhits if h[5])
    verdict = "INCOMPLETE" if incomplete else ("BLOCKED" if nblock else "RAN-ALL")
    att = (f"ATTEST analyze.py v{VERSION} | {verdict} | {'; '.join(sorted(set(modes)))} | {', '.join(stamps)} | "
           f"{len(allhits)} hits, {nblock} blocking, {counts['INTRODUCED']} introduced | rules "
           f"{sum(r[3] == 'CHECKED' for r in RULES)} checked, {sum(r[3] == 'PARTIAL' for r in RULES)} partial, "
           f"{sum(r[3] == 'MANUAL' for r in RULES)} manual")
    manual = [f"{rid} {title}" for rid, _, title, st, _ in RULES if st == "MANUAL"]
    partial = [rid for rid, _, _, st, _ in RULES if st == "PARTIAL"]
    rp = Path(a.report) if a.report else Path(tempfile.gettempdir()) / "writing-analyze" / (
        Path(a.files[0]).name + f".{stamps[0].split('@')[1] if stamps else 'x'}.txt")
    full = ([fmt(h) for h in allhits] + [""] + out + [""] + cov + [""]
            + ["MANUAL (no tool check; read for each): " + "; ".join(manual),
               "PARTIAL (hits are candidates; read for the rest): " + ", ".join(partial)]
            + [f"INCOMPLETE: {x}" for x in incomplete] + [att])
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text("\n".join(full) + "\n", encoding="utf-8")
    shown = [h for h in allhits if h[5] or h[2] == "INTRODUCED"]
    summary = ([fmt(h) for h in shown] + ([""] if shown else []) + out
               + ["hits by kind: " + ", ".join(f"{k} {n}" for k, n in counts.most_common())]
               + ["MANUAL (no tool check; read for each): " + "; ".join(manual),
                  f"PARTIAL rules ({len(partial)}): their hits are candidates; read for the rest. Coverage table in the report."]
               + [f"INCOMPLETE: {x}" for x in incomplete] + [att,
                  f"report (every hit, coverage table): {rp}  -- read it whole before editing"])
    print("\n".join(summary))
    return 2 if incomplete else (1 if nblock else 0)


if __name__ == "__main__":
    sys.exit(main())
