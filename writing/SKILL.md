---
name: writing
description: Write, edit or review prose of any length (messages, emails, READMEs, docs, reports, proposals, papers, essays, posts, manuals, books) so it reads as plain, well-paced human writing for a stated reader. Optimises accuracy per unit of reader parse effort relative to common ground. Covers scope factoring, information pacing, an anti-AI-prose taxonomy and lint, a syntactic locality and binding check, content-preserving edits, register matching, cold-reader review, technical house style, and multi-agent drafting.
---

# writing

Good prose balances **accuracy** against **reader parse effort**, relative to the reader's **common ground**. Cut zero-payoff wording, never pack accuracy into unparseable syntax, and never compress so tightly that information arrives in hard-to-parse bursts (local surprisal spikes).

## Rules (every text)
1. Name the reader, their common ground and the purpose first: who reads it, what they already know and assume by default, and what they must know or do afterwards. Use the persona the user gives, else the obvious one for the venue.
2. Information content and uniform pacing govern. Every sentence and title carries a fact, number, definition, named object, instruction or step of argument, paced evenly at roughly one new claim or condition per clause. Deletion test: remove a phrase; if the reader loses neither accuracy nor a processing cue, cut it or make it carry something. Never delete the arguments of a relational noun, the name of the concept being explained, a repeated noun that keeps a reference unambiguous, or a structural cue (such as "that" before an unexpected complement) that prevents a misparse.
3. Every sentence parses in one pass. Open on short, familiar material (Given) and place heavy, new or qualifying material at the end (End-Weight). Keep subjects close to their verbs: no subjects heavier than about eight words and no qualifying clauses wedged between subject and verb. Avoid garden paths, chains of three prepositional phrases, trailing `-ing` adjuncts smuggling a second claim, and stacks of four or more pre-nominal modifiers. Each pronoun, "such", "both", "the latter" and definite noun phrase has one antecedent noun phrase in the same or the previous sentence; a technical object keeps one name (`references/prose.md`, patterns 17, 25, 26).
4. Remove the patterns in `references/prose.md`. Run `scripts/lint.py` on any draft longer than a few paragraphs (and `scripts/binding.py` when spaCy is available).
5. Sound like the field and the venue: its terms of art, plain verbs and concrete nouns, its idioms at its frequency (`references/prose.md`, Register).
6. Arrange so each part follows from the last: the reader's question first, the simplest correct case before the general one, nothing used before it is defined.
7. Be concise without becoming telegraphic. Vary sentence length to match conceptual density. Titles and headings are short noun phrases naming the content: no subtitles, punchlines, questions or epigraphs.
8. Standalone: the text never shows the process that produced it (drafts, reviews, agents, tools, internal labels, file paths, branch names) unless the reader needs it. No sentence announces a fix, assures consistency or answers a past reviewer. Every name the reader meets is defined in the text or common to the audience.
9. Citations and links attribute and let the reader verify; they never carry the argument. State the formula, value, definition or step the reader needs where it is used.
10. Follow the venue's conventions (publisher, journal, docs site, repo, organisation; including its heading forms, such as FAQ questions or email subject lines) where they exist; `references/style.md` is the default where they do not.
11. Calibrate confidence and factor scope. State each claim with its true condition and scope, without paying unnecessary parse cost:
    - *Prune common-ground defaults:* omit caveats the stated reader already assumes unless omission would mislead them.
    - *Factor standing scope:* state shared assumptions once at section or paragraph level instead of repeating them inside each sentence.
    - *Assert, then bound:* state the clean main claim first, then attach its boundary condition or exception in a following clause or sentence—never wedged inline. No stacked hedges, no unearned certainty, no unchecked priority claims.
12. Technical text: every equation that is not a definition, and every number, is derived in the text (or an appendix it points to) or cited to a specific location in a public source. No "it can be shown", "straightforward algebra" or "left to the reader" without the steps. Check derivations independently, with a CAS where possible.

## Short texts
One context: a message up to a few thousand words.
1. Fix reader, common ground, purpose and venue (rules 1, 10).
2. Outline as the ordered list of facts the reader must leave with.
3. Draft.
4. Revise: run the deletion and pacing check per sentence, and audit qualifiers (prune defaults, hoist standing scope, split inline wedges). List each paragraph's new fact and open question, cut repeats, check pointers and presuppositions against `references/prose.md`, and run `lint.py` (plus `binding.py` on longer texts).
5. When the text matters, have a fresh agent that sees only the text and the persona read it cold (`references/reader-review.md`). Fix every point where it got lost or misread scope.

## Language-only edits
When editing existing text for language (tells, sentence construction, scope placement), truth-conditional content stays fixed: claims, their logical strength and real conditions, numbers, symbols, citations, labels, links and code. Zero-information hedging ("may potentially", "it might be argued") may be cut. Real scope conditions stay (do not prune them as common-ground defaults here), though an inline wedge may move to a following clause or a paragraph scope frame without weakening the claim.
1. Read every paragraph whole, flagged or not; the tools only rank where to look.
2. Check each changed sentence against the repair pitfalls in `references/prose.md` (meaning loss, strength drift, over-repair, over-compression, new garden paths).
3. Run `scripts/content_guard.py` (against the base commit, or old file against new). A stop is a content change: revert it.
4. Content problems found on the way are not fixed silently: write each up (location, old text, proposed text, evidence) for separate review.
5. Judge the result by before/after examples and a reviewer's miss rate, not by detector counts; naming antecedents and factoring scope barely move surface word-list counts.

## Long texts
Switch to `references/long-form.md` when the text is more than one agent can draft and revise in one context, or when many parts must share notation, terminology and a narrative thread (long reports, theses, manuals, books).

## Files
- `references/prose.md`: four-pillar anti-AI taxonomy (patterns 1-28), scope factoring, sentence locality and binding, discourse, register, arrangement, review report format.
- `references/style.md`: default house style (titles, text, equations, figures, citations, book structure).
- `references/reader-review.md`: cold-reader protocol and report.
- `references/long-form.md`: multi-agent orchestration, state files, reviews, templates.
- `scripts/lint.py FILE... [--banned TERMS.txt] [--max-dash 1.0] [--json]`: word- and phrase-level tells, caveats, titles, equation punctuation, rhythm; LaTeX or Markdown; hits per 1,000 words. Exit 1 on a blocking hit (banned term or unsupported-step phrase).
- `scripts/binding.py [--summary] [--min N] FILE...`: ranks sentences for patterns 17, 25 and 26 (binding, subject–verb interruption, dependency distance, trailing participles, noun stacks, parse depth). Needs spaCy and an English model (`pip install spacy && python -m spacy download en_core_web_sm`).
- `scripts/content_guard.py BASE_COMMIT FILE...` or `content_guard.py OLD NEW`: checks that a language edit left math, code, numbers, citations, labels and links unchanged. Exit 1 on a stop.
