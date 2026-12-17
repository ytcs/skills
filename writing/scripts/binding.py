#!/usr/bin/env python3
"""Sentence binding, locality and parse-depth flags (references/prose.md patterns 17, 25, 26). Library for analyze.py.

Flags (a flag is a candidate for the reader to check, not a verdict; the tool misses many failures):
  PRON        pronoun with three or more number-compatible noun candidates in this and the previous sentence
  PROP        bare this/that/these/those/which standing for a proposition, or a sentence opening on one
  KIND        such X / all the same / both / either / the former / the latter / that of / those of / the rest
  REL         relational noun without its arguments (difference, mismatch, shift, missing, in between, ...)
  CHAIN       this sentence and the previous one both open on a pointer back
  GARDEN      reduced relative that a parser takes for a main verb, or a heavy subject with a participle
  HEAVY       subject of more than ten words, or containing a clause, before the main verb
  SVDIST      six or more words wedged between subject and finite verb, or an 8+-word subject-head-to-verb span
  PPCHAIN     three or more stacked prepositional/genitive phrases
  NSTACK      four or more space-delimited pre-nominal modifiers stacked before a head noun
  PARTICIPLE  trailing comma + present-participial (-ing) adjunct smuggling a second proposition
  APPOS       defining apposition of five or more words
  MDD         high mean/max dependency distance (head–dependent integration cost, Gibson DLT)
  DEPTH       dependency depth above 9 or four or more subordinate/coordinate clauses
Requires spaCy with en_core_web_sm (pinned in analyze.py's script metadata).
"""
import re

NLP = None

ABBR = {r"\bSects?\.": "Sect", r"\bEqs?\.": "Eq", r"\bRefs?\.": "Ref", r"\bFigs?\.": "Fig", r"\bChaps?\.": "Chap",
        r"\bApp\.": "App", r"\be\.g\.": "for example", r"\bi\.e\.": "that is", r"\bcf\.": "compare", r"\bet al\.": "et al",
        r"\bvs\.": "versus", r"\bapprox\.": "approximately", r"\bNo\.": "No"}
SKIP_ENV = r"equation|align|gather|multline|eqnarray|tabular|longtable|tikzpicture|verbatim|lstlisting|minted|displaymath|table"
POINTER_OPEN = re.compile(r"^(It|Its|This|These|That|Those|Such|They|Their|Both|The latter|The former|Here|There|Each|Either)\b")
KIND = re.compile(r"\bsuch (?!as\b|that\b|a\b)[a-z]+|\ball the same\b|\bthe (?:former|latter)\b|\b(?:that|those) of\b|\bthe rest\b"
                  r"|\bthe remainder\b|\bthe one\b|\bthe other\b(?! \w+ (?:hand|way))|\bin between\b")
REL = {"difference", "mismatch", "ratio", "shift", "excess", "deficit", "remainder", "correction", "denominator",
       "numerator", "offset", "discrepancy"}
REL_ADJ = {"missing", "remaining", "extra", "former", "latter"}
PRONS = {"it", "its", "itself", "they", "them", "their", "themselves"}
DEMS = {"this", "that", "these", "those"}


def load_nlp():
    """Load the pinned English model; raise if unavailable (analyze.py reports the run as incomplete)."""
    global NLP
    if NLP is None:
        import spacy
        NLP = spacy.load("en_core_web_sm", disable=["ner"])
    return NLP


def md_pre(t):
    """Markdown source -> prose-ish text with the same line count."""
    t = re.sub(r"(?ms)^```.*?^```", lambda m: "\n" * m.group(0).count("\n"), t)
    t = re.sub(r"(?m)^(#{1,6} .*|\|.*|[ \t]*[-*+] |[ \t]*\d+[.)] |>\s?)", lambda m: "" if m.group(0)[:1] in "#|" else " ", t)
    t = re.sub(r"`[^`\n]*`", " Xc ", t)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return re.sub(r"(\*\*|__|\*|_)(\S[^*_]*?)\1", r"\2", t)


def clean(p):
    """One paragraph of source -> plain sentence text. Math becomes a noun placeholder, references a proper noun."""
    p = re.sub(r"(?s)\\begin\{(%s)\*?\}.*?\\end\{\1\*?\}" % SKIP_ENV, " Xeq ", p)
    p = re.sub(r"(?s)\\\[.*?\\\]", " Xeq ", p)
    p = re.sub(r"\$\$.*?\$\$", " Xeq ", p, flags=re.S)
    p = re.sub(r"\\\((.*?)\\\)", " Xm ", p)
    p = re.sub(r"\$[^$]*\$", " Xm ", p)
    p = re.sub(r"\\SI\{([^}]*)\}\{[^}]*\}", r" \1 units", p)
    p = re.sub(r"\\num\{([^}]*)\}", r" \1", p)
    p = re.sub(r"\\(?:c|C)ref(?:range)?\*?\{[^}]*\}(?:\{[^}]*\})?|\\(?:eq|page)?ref\{[^}]*\}", " Ref1 ", p)
    p = re.sub(r"~?\\cites?(?:\[[^\]]*\])*\{[^}]*\}", "", p)
    p = re.sub(r"\\label\{[^}]*\}|\\index\{[^}]*\}", "", p)
    p = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}", " ", p)
    p = re.sub(r"\\captionof\{[^}]*\}", " ", p)
    p = re.sub(r"\\(?:caption|emph|textit|textbf|mathrm|text|keyterm|term|enquote|coord)\*?(?:\[[^\]]*\])?\{([^{}]*)\}", r"\1", p)
    p = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\{[^}]*\})*(?:\[[^\]]*\])?", " ", p)
    p = re.sub(r"\\(?:sub)*section\*?\{[^}]*\}|\\chapter\*?\{[^}]*\}|\\paragraph\*?\{[^}]*\}", " ", p)
    p = re.sub(r"\\(?:color|definecolor|vspace|hspace|setlength|rule|thispagestyle|pagestyle|fancyhead|fancyfoot)\*?"
               r"(?:\[[^\]]*\])?(?:\{[^{}]*\})+", " ", p)
    p = re.sub(r"\\textcolor\{[^}]*\}", " ", p)
    p = re.sub(r"\\\\(?:\[[^\]]*\])?", " ", p)
    p = p.replace("\\%", "%").replace("\\&", "&").replace("\\,", " ").replace("\\ ", " ")
    p = re.sub(r"\\[a-zA-Z]+\*?", " ", p)
    p = re.sub(r"[{}~]", " ", p).replace("``", '"').replace("''", '"').replace("---", " — ").replace("--", "-")
    for k, v in ABBR.items():
        p = re.sub(k, v, p)
    return re.sub(r"\s+", " ", p).strip()


def depth(tok):
    d = 0
    while tok.head.i != tok.i:
        tok, d = tok.head, d + 1
    return d


PLACEHOLDERS = {"Xm", "Xeq", "Xc", "Ref1", "units"}


def nouns(span):
    return [t for t in span if t.pos_ in ("NOUN", "PROPN") and t.text not in PLACEHOLDERS]


def number(t):
    n = t.morph.get("Number")
    return n[0] if n else ("Plur" if t.tag_ in ("NNS", "NNPS") else "Sing")


BOUND_PARTICIPLES = {"assuming", "given", "ignoring", "excluding", "including", "holding", "provided"}


def is_trailing_participle(t, sent):
    """Detect trailing ', [adv] VBG' participial adjuncts attached to an earlier head."""
    if t.tag_ != "VBG" or t.dep_ != "advcl" or t.i <= t.head.i or t.lower_ in BOUND_PARTICIPLES:
        return False
    j = t.i - 1
    while j >= sent.start and sent.doc[j].pos_ == "ADV":
        j -= 1
    return j >= sent.start and sent.doc[j].text in (",", "—", ";")


def prenominal_stack_len(t, sent):
    """Count space-delimited pre-nominal modifiers immediately preceding head noun t."""
    if t.pos_ != "NOUN" or t.dep_ == "compound" or t.text in PLACEHOLDERS:
        return 0
    sub_ids = {w.i for w in t.subtree}
    j = t.i - 1
    # Skip tokens hyphen-joined directly to the head noun (e.g. "state-machine").
    while j >= sent.start + 1 and sent.doc[j].text == "-" and (j - 1) in sub_ids:
        j -= 2
    units = 0
    while j >= sent.start and j in sub_ids:
        w = sent.doc[j]
        if w.text in PLACEHOLDERS:
            break
        if w.dep_ in ("compound", "amod", "nmod") or (w.pos_ in ("NOUN", "PROPN", "ADJ") and w.dep_ not in ("det", "nummod")):
            units += 1
            j -= 1
            # Absorb hyphen-joined left halves (e.g. "well-known", "two-stage", "in-memory", "end-to-end").
            while j >= sent.start + 1 and sent.doc[j].text == "-" and (j - 1) in sub_ids:
                j -= 2
        else:
            break
    return units


def flags(sent, prev):
    f = []
    words = [t for t in sent if not t.is_punct]
    first = sent.text.strip()
    if POINTER_OPEN.match(first) and prev is not None and POINTER_OPEN.match(prev.text.strip()):
        f.append("CHAIN")
    for t in sent:
        lw = t.lower_
        if lw in PRONS and t.pos_ == "PRON" or lw in ("its", "their"):
            if lw == "it" and t.dep_ in ("nsubj", "expl") and any(c.lower_ in ("to", "that") for c in t.head.subtree if c.i > t.head.i):
                continue  # pleonastic "it is ... to/that"
            want = "Plur" if lw in ("they", "them", "their", "themselves") else "Sing"
            cand = {c.lemma_ for c in (nouns(prev) if prev is not None else []) + nouns(sent[:t.i - sent.start])
                    if number(c) == want and c.dep_ not in ("compound", "npadvmod")}
            if len(cand) >= 3:
                f.append(f"PRON[{t.text}:{len(cand)}]")
        nxt = sent.doc[t.i + 1] if t.i + 1 < sent.end else None
        relative = lw == "that" and (t.head.dep_ in ("relcl", "acl") or (nxt is not None and nxt.pos_ in (
            "DET", "NOUN", "PROPN", "PRON", "ADJ", "NUM")))
        if lw in DEMS and t.pos_ == "PRON" and t.dep_ in ("nsubj", "nsubjpass", "dobj", "pobj") and not relative:
            f.append(f"PROP[{t.text}]")
        if t.lemma_ in REL and t.pos_ == "NOUN" and not any(c.dep_ == "prep" and c.lower_ in ("of", "between", "from", "in", "to", "on")
                                                            for c in t.children) and not any(c.dep_ in ("compound", "amod", "poss", "nmod") for c in t.children):
            f.append(f"REL[{t.text}]")
        if lw in REL_ADJ and t.dep_ == "amod":
            f.append(f"REL[{t.text}]")
        if lw == "both" and t.dep_ != "preconj" and t.dep_ != "det":
            f.append("KIND[both]")
        if t.tag_ == "VBN" and t.dep_ == "acl" and t.head.dep_ in ("nsubj", "nsubjpass") and t.i < t.head.head.i:
            f.append(f"GARDEN[{t.head.text} {t.text}]")
        if t.tag_ in ("VBN", "VBD") and any(c.dep_ == "nsubj" for c in t.children) and any(
                c.dep_ == "conj" and c.tag_ in ("VBZ", "VBP", "VBD") for c in t.children):
            f.append(f"GARDEN[{t.text}]")
        if t.dep_ in ("nsubj", "nsubjpass") and t.head.pos_ in ("VERB", "AUX"):
            left_sub = [w for w in t.subtree if w.i < t.head.i]
            heavy = False
            if len([w for w in left_sub if not w.is_punct]) > 10 or any(w.dep_ in ("relcl", "acl") for w in left_sub if w is not t):
                if len(left_sub) > 6:
                    f.append(f"HEAVY[{len(left_sub)}]")
                    heavy = True
            if t.i < t.head.i and left_sub:
                sub_right = max(w.i for w in left_sub)
                wedge = len([w for w in sent.doc[sub_right + 1:t.head.i]
                             if not w.is_punct and w.dep_ not in ("aux", "auxpass", "neg")])
                span = len([w for w in sent.doc[t.i + 1:t.head.i]
                            if not w.is_punct and w.dep_ not in ("aux", "auxpass", "neg")])
                if wedge >= 6:
                    f.append(f"SVDIST[{wedge}]")
                elif not heavy and span >= 8:
                    f.append(f"SVDIST[{span}]")
        sub = sorted(t.subtree, key=lambda w: w.i)
        if t.dep_ == "appos" and len(sub) >= 5 and sub[0].i > sent.start and sent.doc[sub[0].i - 1].text in (",", "—"):
            f.append("APPOS")
        if is_trailing_participle(t, sent):
            f.append(f"PARTICIPLE[{t.text}]")
        nstack = prenominal_stack_len(t, sent)
        if nstack >= 4:
            f.append(f"NSTACK[{nstack + 1}:{t.text}]")
        if t.dep_ == "pobj":
            n, u = 0, t
            while True:
                pp = [c for c in u.children if c.dep_ == "prep" and c.lower_ in ("of", "in", "at", "on", "for", "from", "with", "to")]
                pob = [g for c in pp for g in c.children if g.dep_ == "pobj"]
                if not pob:
                    break
                n, u = n + 1, pob[0]
            if n >= 2 and (t.head.head is None or t.head.head.dep_ != "pobj"):
                f.append(f"PPCHAIN[{n + 1}]")
    for m in KIND.finditer(sent.text):
        f.append(f"KIND[{m.group(0)}]")
    clauses = sum(1 for t in sent if t.dep_ in ("relcl", "acl", "advcl", "ccomp", "csubj") or (t.dep_ == "conj" and t.pos_ == "VERB"))
    dmax = max(depth(t) for t in sent)
    if dmax > 9 or clauses >= 4:
        f.append(f"DEPTH[d{dmax},c{clauses}]")
    if len(words) >= 12:
        pos = {t.i: idx for idx, t in enumerate(words)}
        dists = [abs(pos[t.i] - pos[t.head.i]) for t in words if t.head.i != t.i and t.head.i in pos]
        if dists:
            mdd = sum(dists) / len(dists)
            maxdd = max(dists)
            if mdd >= 4.0 or (maxdd >= 15 and mdd >= 3.2):
                f.append(f"MDD[{mdd:.1f},max{maxdd}]")
    seen, uniq = set(), []
    for x in f:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq, len(words)
