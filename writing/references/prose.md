# Prose review

Run `scripts/analyze.py` first, then read every paragraph whole: its hits rank where to look and it misses many failures (its coverage table says which rules it only partly checks). Report every hit with its location and a concrete rewrite.

Machine prose misses the efficiency frontier between **accuracy** and **reader parse effort** in four distinct ways:
- **I. Zero-payoff effort** (patterns 1–15): wording that adds reading effort for zero accuracy gain. Fix: cut it or replace it with the named fact, size, condition or location.
- **II. Over-qualification and scope packing** (patterns 16–17): writing for a zero-context adversary instead of the stated reader's common ground, packing caveats into unparseable syntax. Fix: prune defaults, hoist shared scope, or assert first and bound second.
- **III. Parse cost, information rate and structure** (patterns 18–26): syntax that stretches working memory (long subject–verb or head–dependent spans), obscures antecedents, or causes local surprisal spikes (unexpected jumps in information density from over-compression). Fix: keep dependencies local, put Given before New, and pace roughly one new claim or condition per clause.
- **IV. Discourse and common-ground failures** (patterns 27–28): constructions that presuppose unestablished context or answer no open question.

The deletion test applies to group I, never at the expense of group III: never cut relational-noun arguments (what is missing from what), the concept a passage explains, a repeated noun that keeps a reference unambiguous (pattern 26), or a structural cue (such as "that" before an unexpected clause) that smooths local surprisal.

## I. Zero-payoff effort (Pareto-dominated)
1. **Low-content gestures.** "plays a key role", "is central to", "has important consequences", "rich structure", "subtle interplay", "deep connection", "nontrivial"; evaluations without a referent ("remarkably", "interestingly", "crucially", "of course", "indeed", "in fact", "it turns out", "the key point", "no accident"); aphoristic one-line summaries and elliptical punchlines ("Six clicks always can."); sentences true of any text ("This is an important topic", "Several factors contribute").
2. **Self-narration.** "In this section we will", "Let us now turn to", "It is worth noting", "As we will see", "We state it here without derivation", "We give it in the form of [1, Eq. 8]". Do the thing instead. Deferrals say where the content is ("derived in Sect. 2").
3. **Inflated vocabulary.** delve, crucial, pivotal, intricate, realm, landscape, tapestry, robust (non-technical), seamless, leverage (verb), underscore, showcase, notably, essentially, fundamentally, holistic, paradigm, nuanced, "a wide range of", "cutting-edge", "game-changing".
4. **Praise, verdicts, anthropomorphism.** "this elegant result", "this powerful framework", "unlocks", "empowers", "the system knows"; figurative praise (honest, clean, sharp, tidy, neat, beautiful); paired verdict adjectives ("sufficient but loose", "exact but slow"). Let the result speak, or state the property ("exact; costs N^3").
5. **Negation framing.** "This is not just X, it is Y"; "not X but Y"; "X, not Y"; "rather than merely"; "does little more than". State the positive fact. Keep a contrast, in one clause, only where the reader would otherwise assume the wrong thing ("an estimate, not a bound").
6. **Periphrasis and withheld positives.** A figurative stand-in for the plain word, often inside stacked negations: "the data tell us", "that silence" (for null results), "sits at the heart of", "never … anything except", "nothing … but", "has yet to"; metaphor verbs and nouns for technical statements (sits, lives in, carries the weight, earns its place, pays off, turns on, buys, the price of, takes over, kicks in, enters the picture, the story, the catch, the upshot, the bottom line). Rewrite with the plain noun or technical verb (is, is given by, dominates above, depends on) and no negations. Motivate with concrete stakes, not cadence or aphorism.
7. **Invented metaphor vocabulary.** A private metaphor promoted to a term ("rung", "tier", "layer", "pillar") where the field has a name. Use the field's term; test: would a referee or practitioner use this word?
8. **Teasers.** Colon reveals and rhetorical questions for drama ("The answer: caching.", "The answer? Caching."); count-teasers ("Two consequences follow."). State the answer; name the consequences.
9. **Vague quantifiers and intensifiers.** "significantly", "substantially", "a large number", "relatively small", "quite", "very", "extremely", "truly". Give the number or the scaling.
10. **Wordiness and nominalisation bloat.** Throat-clearing openers, doubled synonyms ("each and every", "first and foremost"), "in order to", "due to the fact that", "the fact that", and bureaucratic nominalisations hiding the verb ("performs an optimisation of", "achieves a reduction in"). Take the shorter verb-led equivalent ("optimises", "reduces").
11. **Abstract category frames.** Naming a category instead of its members, so the reader asks "like what?": "We collect the facts we need", "Two consequences follow", "The previous sections fixed …". Name the facts, the consequences, the new question. Check every opening sentence and every roadmap.
12. **Restatement.** A sentence that restates its neighbour, often as a mirrored contrast ("Three clicks can never … Six always can."); a paragraph that summarises the previous one; closing paragraphs that loop over what is already established. A part ends on its last new fact; the only sanctioned recap is a designated summary.
13. **Gesturing titles.** "Putting it together", "Beyond the basics", "What X fixes", "X and its consequences", "Some subtleties", colon pairs, questions, puns. Test: from the title alone a reader can predict the central result and find it in an index. Prefer the established name.
14. **Process artifacts.** Sentences that exist only because the text went through drafts and reviews: consistency assurances ("we use the same value throughout"), justifications aimed at a reviewer, bookkeeping about unremarkable choices, announcements of a fix; reader-directed phrases ("what a reader needs", "the one fact the reader needs", "read one at a time"). State the value and use it; keep a convention note only where a reader comparing with other sources would be misled, as one clause about those sources. An internal label becomes a descriptive name defined in the text; an internal acronym survives only if it helps the reader and is defined at first use.
15. **Citations as content.** "Source: [12], Eq. (77)", "as defined in [12]", "see the docs for the format". State the content; keep the citation for credit.

## II. Over-qualification and scope packing (accuracy–effort trade-off)
16. **Stacked hedges and defensive caveats.** Stacked hedges ("may potentially", "could possibly", "it might be argued"), over-qualifying established results while under-qualifying new ones, and zero-information disclaimers ("in many cases", "under certain conditions", "depending on the context", "while exceptions exist", "generally speaking"). **Relevance test:** if cutting the caveat does not lead the *stated reader* to a false conclusion, cut it; if it does, replace the vague hedge with the actual condition or bound.
17. **Inline caveat wedges and unfactored scope.** Wedging boundary conditions, concessions or domain qualifiers between a subject and its verb ("The estimator, although biased in finite samples under heteroskedastic noise, remains consistent"), chaining multiple conditions inside one sentence, or repeating standing assumptions in every claim. Apply three moves in order:
    - *Prune common-ground defaults:* drop qualifiers the stated reader already assumes for the venue and domain.
    - *Factor standing scope:* state shared assumptions once at the paragraph or section opening ("Throughout this section, $f$ is smooth and convex.").
    - *Assert, then bound:* state the clean main claim first, then attach the condition or exception in a right-branching clause or the next sentence.

## III. Parse cost, information rate and structure
18. **Reflexive triads.** Three adjectives or clauses chosen for rhythm rather than distinct content.
19. **Dash overuse and parenthetical interruption.** More than about one em dash per paragraph, especially paired dashes interrupting a clause between subject and verb or verb and object.
20. **Uniform rhythm and surprisal spikes.** Runs of sentences of equal length and shape (including runs of choppy declaratives that create pointer chains), and the opposite failure: telegraphic over-compression that packs several unfamiliar concepts into one clause without structural cues. Smooth information flow (roughly one new claim or condition per clause): keep optional cues ("that" before an unexpected complement, a concrete anchor before an abstraction) when local surprisal is high, and cut them when the continuation is obvious.
21. **Bullets instead of argument.** Reasoning goes in connected prose. Bullets for enumerations, and where the venue is list-native (slides, release notes, checklists, reference docs).
22. **Unanchored referents.** "This shows …", "the latter", "the second form" when the referent is unclear. Name it. This is the simplest case of pattern 26.
23. **Unannotated master equations** (technical). When a central equation is a product or sum of distinct pieces the text then discusses one by one, label the pieces in the display (underbraces, one or two words each). Only for the few organising equations.
24. **Clefts, emphatics, double negatives.** Clefts and pseudo-clefts ("What X needs is Y", "What remains is …"): say it directly. Sentence-final emphatics ("… at all.", "… on its own.", "… in its own right."). Double negatives ("not unlike", "not without").
25. **Trailing participial adjuncts and pre-nominal noun stacks.** Tacking a comma + `-ing` clause (", enabling …", ", ensuring …", ", highlighting …", ", leading to …", ", reflecting …", ", thereby …") onto a sentence end to smuggle in a second vague claim or evaluative gloss with an ambiguous subject; stacking four or more pre-nominal modifiers ("asynchronous multi-agent context-dependent state synchronization mechanism"). Promote a real second claim to its own finite verb or sentence (or cut a hollow gloss); unpack noun stacks with a plain verb or a short `of`/`for` phrase.
26. **Unbound reference, dependency distance and parse depth.** See below; no word list catches it.

## Pattern 26: sentence construction, locality and information structure
The most damaging machine construction: every word can be plain while the paragraph still breaks working memory. A reader builds one incremental parse per sentence, holds open syntactic expectations until they resolve (storage cost), links incoming words to earlier heads across intervening tokens (integration cost), and binds each referring expression to one antecedent. Review it as syntax: for each sentence, find every pointer, its antecedent, its subject–verb span and where the parse is fixed. Target: each sentence parses in one pass, opens on short familiar material (Given), puts heavy or qualifying material at the end (End-Weight), keeps heads close to dependents, and gives every pointer one antecedent noun phrase in the same or the previous sentence.

**Binding and givenness failures**
- *Ambiguous pronoun:* it, its, they, them, their, this, that, these, those, which with several number-compatible candidates in this or the previous sentence, or whose antecedent is neither the nearest candidate nor the previous subject. Repeat the noun.
- *Pointer to a non-noun:* such X, all the same, this or that for a whole proposition, a spread-out predicate, or something stated only negatively ("has the energy but not the orientation" then "the missing alignment"). Name it as a noun phrase, then refer to that.
- *Quantifier pointers:* both, either, the former, the latter, that of, those of, the one, the other, the rest, only when the set was one coordinated noun phrase in the same sentence.
- *Definite before introduction:* "the rate", "the initial state" before the object exists in the text. Introduce it first (with "a", or by name and equation).
- *Relational noun without arguments:* missing, in between, mismatch, difference, ratio, correction, remainder, shift, excess, deficit, cost: say what from what, between what and what.
- *Several names for one referent:* "a complex that fixes the orientation", "the complex in between", "it". Name a technical object once and repeat exactly that name; no elegant variation.
- *Chained sentence-initial pointers:* successive sentences each opening on a pointer back (Such…, The complex…, It…). Merge the fragments or open on a named noun.

**Locality and parse-depth failures**
- *Subject–verb interruption:* an adverbial clause, concession or parenthetical wedged between subject and verb (pattern 17; `SVDIST` in `analyze.py`). Assert the main clause first, then bound it.
- *Long dependency spans:* verbs separated from subjects or objects across embedded clauses (`MDD` in `analyze.py`). Prefer right-branching order and end-weight.
- *Left-heavy subject:* more than about eight words, or a relative clause, before the main verb (`HEAVY`). Short subject first.
- *Garden path:* a reduced relative read as the main verb ("a proton transferred or released a moment later takes it to…"). Use a full relative or an active clause.
- *Coordination scope:* does "transferred or released a moment later" put "a moment later" on both verbs? Write it so one scope is possible.
- *Stacked prepositional or genitive chains* of three or more (`PPCHAIN`), or *pre-nominal noun stacks* of four or more modifiers (pattern 25; `NSTACK`). Name the intermediate object or unpack with a verb.
- *Trailing participial adjunct* tacked on after a comma to compress a second proposition (pattern 25; `PARTICIPLE`). Split into a finite clause or cut if empty.
- *Defining apposition:* "an activation barrier, the mismatch between its energy and that of the reactants". Use a clause or an equation reference.
- *Negation splitting a coordinated pair* ("fixes the orientation but not the charge … fixes both"). State each case positively.
- *Dangling modifier:* "Closing the contour there, the integral is…". Give the main clause the agent.

**Information structure (Given-before-New and Centering)**
- Open sentences on a short, familiar topic already active in the reader's mind, and place new, heavy or qualifying material at the end. Keep the same grammatical topic across consecutive sentences while developing one point; name the new subject explicitly when shifting focus.

**Fixing one axis must not break another.** Long sentences with nested relatives trade binding failures for locality failures; a split must not leave a sentence opening on a pointer back; repeating a long noun phrase three times where one unambiguous pronoun would do is a register failure; cutting every structural cue creates a surprisal spike.

*Example A (binding and garden paths):*
Before: "The two molecules have the energy to react but not the orientation, and the collision rate gives almost nothing. The reaction runs all the same, because a catalyst can supply the missing alignment. The catalyst binds one molecule into a complex that fixes the orientation but not the charge, and a proton transferred or released a moment later takes it to a product that fixes both. The complex in between is never isolated. It enters the rate through an activation barrier, the mismatch between its energy and that of the reactants."

Failures: "not the orientation" stated only negatively; "the collision rate" never introduced; "all the same" points at a proposition; "the missing alignment" at a negated object; "a proton transferred" is a garden path with ambiguous "a moment later" scope; "it" has five candidates; "both" is a pair split by negation; "the complex in between" is a second name missing both arguments; "It" is a third name; the apposition defines the barrier with more pointers; "its" has two candidates.

After: "Collisions between the two molecules have enough energy for the reaction but rarely the right orientation, so the uncatalysed reaction is slow. A catalyst supplies the orientation. The catalyst binds one molecule into an intermediate complex that has the reactive orientation but not yet the charge distribution of the product. Transferring a proton then converts the intermediate complex into the product. The intermediate complex is never isolated; it enters the reaction rate through the activation barrier, which is the difference between the energy of the intermediate complex and the energy of the reactants."

*Example B (inline caveat wedge, noun stack and trailing participial adjunct):*
Before: "The asynchronous multi-agent state synchronization protocol, although generally prone to bounded latency drift under certain non-stationary network conditions depending on the deployment context, maintains eventual consistency, thereby ensuring reliable failover across replicas."

Failures: four pre-nominal modifiers stacked before "protocol" (five-word noun cluster); 16-word caveat wedge separating subject from verb; zero-information caveats ("generally", "certain", "depending on the deployment context"); trailing ", thereby ensuring …" adjunct smuggling a second claim.

After: "The protocol synchronises multi-agent state asynchronously and maintains eventual consistency, so replicas fail over reliably. Under non-stationary network conditions, it still incurs bounded latency drift."

**Repair pitfalls** (check every repair):
- *Meaning loss:* restating a negated pair ("conserves A but not B") as "same A, different B" can drop a claim. Check the content is unchanged.
- *One name, two referents:* check every other use of a new name in the document.
- *Over-repair:* a pronoun with one candidate that is the previous subject is correct; replacing it makes the prose robotic.
- *Over-compression:* cutting load-bearing qualifiers or structural cues ("that", concrete anchors) until the sentence misleads or creates a surprisal spike.
- *Strength drift:* adding "therefore", "since", "about", "only", or dropping "at least", a width or a range, changes the claim.
- *New garden paths and heavy subjects* from moving a clause or gerund in front of the verb.
- *Invented names:* "this procedure", "this causal form" for objects the text never named.

Writer rule: after drafting a paragraph, list each sentence's pointers, antecedents and subject–verb gaps; rewrite any pointer with zero or several candidates and factor or split any wedged qualifier. Reviewer rule: read the paragraph whole (binding and scope cross sentence boundaries) and report each failing pointer with its candidates, each wedged qualifier, and the rewrite.

## IV. Discourse and common-ground failures
A reader tracks what is already established, what is under discussion, and which question is open. Patterns 27 and 28 fail that model the way pattern 26 fails the parse.

27. **Presupposition without context.** Some constructions presuppose a state of the discussion, and the reader must invent that state when the text has not created it.
- Negation and contrast ("not X but Y", "X, not Y", "rather than X", "however") presuppose that X was expected or asserted. Keep one only where the reader could actually have assumed X; otherwise state Y.
- Clefts ("What X needs is Y", "It is Y that …") presuppose that "X needs something" is already the open question. Use one only to answer a question the text has raised.
- "Again", "still", "also", "even", "only" presuppose an earlier event, state, member or expectation. Check that it is in the text.
- Definite noun phrases and pronouns presuppose a familiar referent (pattern 26).
- Check: for each trigger, name the sentence that established what it presupposes. If there is none, rewrite positively or introduce the presupposed content first.

28. **Moves that answer no open question.** Each paragraph answers a question the reader has at that point, or raises one they will want answered next.
- Write down the implicit question each paragraph answers. Cut a paragraph that answers none (generic framing), one already answered (restatement, pattern 12), or one about the text instead of the subject (self-narration, pattern 2).
- A question raised (a count-teaser, a roadmap, a problem statement) is answered promptly, in the order raised.
- Order paragraphs so that each one's question arises from the previous answer. A paragraph whose question nobody would ask yet belongs later, or after the paragraph that makes it pressing.
- Connectives name the relation the reader would infer: "so" only for a consequence, "but" and "however" only for a real contrast, "for example" only for an instance of the claim just made.

## Register
The text reads as a practitioner explaining the subject to a colleague in the venue's own voice. For substantial work, name one to three human-written models known for clear writing in the field and venue. Distil their usage into a register note: terms of art, characteristic phrasings, how estimates and pictures are introduced, sentence rhythm, a few example sentences, connective frequencies.
- Use the field's terms in the field's sense; coin nothing that has a name. If a forced symbol or term is non-standard, say once what others write.
- Plain verb, concrete noun ("the rate drops", "the request fails") over bureaucratic constructions ("a reduction is obtained").
- Use idioms and connectives at the model's frequency; watch crutches ("so", "gives", "therefore", "only") running several times above it.
- Estimates before exact results where they help; a concrete picture, stated, then checked.
- Sentences a person would say aloud: active voice by default, no stacked appositives, nothing that needs a second reading.
- Do not narrate an equation or code block symbol by symbol when one sentence about its meaning does the job.
- Avoid "thereby", "whereby", "hence" chains, "respectively" pairings, "thus" at every turn.
- Calibrate: pick two or three passages and ask whether a model author could have written them. Where not, rewrite one sentence as that author would.

## Arrangement
- Each part opens with why the reader needs it, tied to what came before, in one or two sentences.
- Each step follows from the last. No forward references for definitions; no result before the tools to understand it.
- Simplest correct case first, then the generalisation.

## Clarity
- One job per paragraph; its first sentence says what it is.
- Every equation, code block or figure is introduced by what it is for and followed by what it means.
- Every symbol and term is defined at first use and used in one sense only (matching the notation and glossary files, where they exist).
- Intuition accompanies formal results and never replaces a derivation.

## Report
Table: location | pattern | text | rewrite (for pattern 17, note whether the qualifier was pruned as common ground, hoisted to scope, or split into claim + bound; for pattern 26, also the pointer and its candidates or the locality failure; for 27, the presupposition and where it is, or is not, established; for 28, the question the paragraph answers). Verdict: PASS (at most 3 minor hits per 1,000 words), REVISE, or REWRITE (systemic voice problems).
