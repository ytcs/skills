#!/usr/bin/env python3
"""Content guard for language-only edits (library for analyze.py).

Compares the multisets of inline and display math, code spans and blocks, \\SI/\\num/\\qty, numbers in prose,
citation keys, labels and link targets. Repeating or dropping a repeat of an item that stays in the file, and
adding \\cref targets, are reported but allowed. An item new to the file, or one that disappears from it, is a stop.
Bold/roman wrappers inside math (\\mathbf, \\boldsymbol, \\bm, \\textbf, \\mathrm) are ignored, so dropping emphasis is not a stop.
"""
import re
from collections import Counter

WRAP = re.compile(r"\\(?:mathbf|boldsymbol|bm|textbf|mathrm)\{([^{}]*)\}")


def unwrap(m):
    while True:
        n = WRAP.sub(r"\1", m)
        if n == m:
            return m
        m = n

DISPLAY = r"equation|align|gather|multline|eqnarray"  # tables: their math, numbers and citations are compared item by item


def items(t, tex):
    out = Counter()
    if tex:
        t = re.sub(r"(?<!\\)%.*", "", t)
        for m in re.finditer(r"(?s)\\begin\{(%s)\*?\}(.*?)\\end\{\1\*?\}" % DISPLAY, t):
            out["display:" + re.sub(r"\s+", " ", m.group(2)).strip()] += 1
        t = re.sub(r"(?s)\\begin\{(%s)\*?\}.*?\\end\{\1\*?\}" % DISPLAY, " ", t)
    else:
        for m in re.finditer(r"(?ms)^```.*?^```", t):
            out["code:" + m.group(0)] += 1
        t = re.sub(r"(?ms)^```.*?^```", " ", t)
        for m in re.finditer(r"`([^`\n]+)`", t):
            out["code:" + m.group(1)] += 1
        t = re.sub(r"`[^`\n]+`", " ", t)
    for m in re.finditer(r"\$\$(.+?)\$\$|\$([^$]+)\$|\\\((.*?)\\\)|\\\[(.*?)\\\]", t, re.S):
        out["math:" + unwrap(re.sub(r"\s+", "", next(g for g in m.groups() if g is not None)))] += 1
    t = re.sub(r"\$\$.+?\$\$|\$[^$]+\$|\\\(.*?\\\)|\\\[.*?\\\]", " ", t, flags=re.S)
    for m in re.finditer(r"\\(SI|num|qty|SIrange|numrange)\{([^}]*)\}(?:\{([^}]*)\})?", t):
        out["num:" + m.group(0)] += 1
    for m in re.finditer(r"\\cites?(?:\[[^\]]*\])*\{([^}]*)\}", t):
        for k in m.group(1).split(","):
            out["cite:" + k.strip()] += 1
    for m in re.finditer(r"\\label\{([^}]*)\}", t):
        out["label:" + m.group(1)] += 1
    for m in re.finditer(r"\]\(([^)\s]+)[^)]*\)|\\(?:url|href)\{([^}]*)\}|(?<![(\w{])(https?://[^\s)>\]}]+)", t):
        out["link:" + next(g for g in m.groups() if g is not None)] += 1
    prose = re.sub(r"\\(?:SI|num|qty|SIrange|numrange|cites?|label|[cC]ref|ref|eqref|url|href|includegraphics)\*?"
                   r"(?:\[[^\]]*\])*(?:\{[^}]*\})+|\]\([^)]*\)|https?://\S+", " ", t)
    for m in re.finditer(r"(?<![\w.])\d+(?:[.,]\d+)*(?:[eE][-+]?\d+)?%?(?![\w])", prose):
        out["number:" + m.group(0)] += 1
    return out


def refs(t):
    c = Counter()
    for m in re.finditer(r"\\[cC]ref(?:range)?\*?\{([^}]*)\}", t):
        for k in m.group(1).split(","):
            c[k.strip()] += 1
    return c


def compare(old, new, tex):
    """Return (stops, notes): stops are content items lost or gained; notes are allowed recounts and added crefs."""
    o, n = items(old, tex), items(new, tex)
    lost = Counter({k: v for k, v in (o - n).items() if k not in n})      # item gone entirely
    flat = unwrap(re.sub(r"\s+", "", old))
    gained = Counter({k: v for k, v in (n - o).items() if k not in o       # item new to the file
                      and not (k.startswith("math:") and k[5:] in flat)})  # unless it is a piece of existing math
    recount = sorted(set((o - n) | (n - o)) - set(lost) - set(gained))     # repeats of existing items
    ro, rn = refs(old), refs(new)
    rlost, rgain = Counter({k: v for k, v in (ro - rn).items() if k not in rn}), rn - ro
    notes = [f"repeat count changed for {len(recount)} existing item(s)"] if recount else []
    notes += [f"added cref {k}" for k in rgain]
    stops = [f"- {v}x {k[:160]}" for k, v in lost.items()] + [f"+ {v}x {k[:160]}" for k, v in gained.items()]
    stops += [f"- {v}x cref {k}" for k, v in rlost.items()]
    return stops, notes
