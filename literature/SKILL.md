---
name: literature
description: Search and fetch open-access scholarly literature from the shell, with no required API keys. arXiv, OpenAlex (search, citation graph, dissertations), Crossref (DOIs, SSRN working papers), Semantic Scholar, Europe PMC, HAL theses, Unpaywall, INSPIRE, and for mathematics TheoremSearch and zbMATH Open. Use for prior-art and novelty checks, finding a known result or method, walking references and citing papers, finding theses, and resolving a DOI or arXiv id to full text.
---

# literature

## Rules
1. Search for the parts, not the headline: the objects, methods, named results and adjacent problems (a special case, a bound, a dual formulation). Write several short queries in different vocabularies, not one long one.
2. An empty result is never evidence that the literature is empty. Most APIs AND the terms, so long queries fail mechanically. Pre-2000 work is largely absent from arXiv. Before concluding "nothing exists", shorten the query, swap in synonyms and try a second corpus.
3. Read the full text before citing or relying on a result: the HTML, TeX or PDF, not the abstract, a review blurb or memory. You need the hypotheses, not just the headline claim.
4. Walk the citation graph around each key paper: its references, then later papers that cite it. Related work that never cites the key paper is found by querying its conclusion in a different vocabulary.
5. Theses and working papers hold failed attempts, folklore lemmas and data tables that journals cut. Search them on purpose when depth matters.
6. Default sweep for a topic: arXiv, OpenAlex, then the field's own index (Europe PMC, INSPIRE, TheoremSearch and zbMATH), then theses and working papers. A failing source is skipped and reported, never fatal.
7. Be polite. Every recipe sends a User-Agent and retries on 429 (curl's `--retry` honours `Retry-After`). Pause about 0.5 s between calls to the same host.
8. Recipes use `curl -f`: an HTTP error prints `curl: (22) … error: 429` (or 403, 503) on stderr and jq prints nothing. That is a failed call, not zero hits. Retry later or use another source.
9. Optional environment: `LIT_MAILTO` is a contact address sent to OpenAlex and Crossref (their faster "polite pool"). `UNPAYWALL_EMAIL` is required by Unpaywall. `S2_API_KEY` lifts the Semantic Scholar rate limit. Never hard-code an address in a recipe.
10. Full-text order: arXiv HTML/TeX/PDF; an open-access URL from OpenAlex, Unpaywall, Europe PMC or Semantic Scholar; HAL or the field's archives; the author's homepage or institutional repository. Then stop. Do not bypass paywalls.

Recipes run in bash or zsh. Each one starts by defining `litcurl`, so it can be pasted alone:
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
```

## arXiv
The API matches a bare term against every field, authors included, so `local time` finds an author named Time. The recipe restricts bare terms to title or abstract and ANDs them. A query that already uses a field prefix (`ti: abs: au: cat: all:`) or `AND/OR/ANDNOT` is sent verbatim. If the restricted query finds nothing, it retries once unrestricted and sets `widened`. Use 2–4 terms. Arguments: query, category (`""` for any; e.g. `math.CO`, `cs.LG`, `q-bio.GN`), count, sort (`relevance`, `submittedDate`, `lastUpdatedDate`).
```bash
python3 - "spectral gap random regular" "" 10 relevance <<'EOF'
import json, re, sys, time, urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET
q, cat, n, sort = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
A = "{http://www.w3.org/2005/Atom}"
def fetch(s):
    if cat: s = f"({s}) AND cat:{cat}"
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": s, "max_results": n, "sortBy": sort, "sortOrder": "descending"})
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "literature-search/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return ET.fromstring(r.read()).findall(A + "entry")
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 3: raise
            time.sleep(3 * 2 ** i)
verbatim = re.search(r"\b(ti|abs|au|cat|all|co|jr|rn|id):|\b(AND|OR|ANDNOT)\b", q)
fq = q if verbatim else " AND ".join(f'(ti:"{t}" OR abs:"{t}")' for t in q.split())
es, used = fetch(fq), fq
if not es and fq != q:
    es, used = fetch(q), q
txt = lambda e, k: " ".join((e.findtext(A + k) or "").split())
print(json.dumps({"query": used, "widened": used != fq, "n": len(es), "papers": [{
    "id": txt(e, "id").rsplit("/abs/", 1)[-1], "title": txt(e, "title"), "date": txt(e, "published")[:10],
    "authors": [a.findtext(A + "name") for a in e.iter(A + "author")],
    "categories": [c.get("term") for c in e.iter(A + "category")],
    "abstract": txt(e, "summary")[:500]} for e in es]}, indent=1, ensure_ascii=False))
EOF
```
Full text for one id. Older papers have no HTML (404). The e-print is the TeX source, usually a gzipped tarball:
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
id=2306.04799; mkdir -p papers
for k in html pdf e-print; do litcurl -L -o "papers/${id//\//_}.$k" "https://arxiv.org/$k/$id" || echo "no $k"; sleep 0.5; done
```

## OpenAlex (default for every field)
The broadest open index of works, with DOIs, open-access URLs, references and cited-by counts. `search` ranks by relevance. Never combine `search` with `sort=cited_by_count`, which floods the results with unrelated blockbusters. For the classics on a topic, use the title/abstract filter with citation sort.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
J='{count:.meta.count, results:[.results[]|{id, title:.display_name, year:.publication_year, type, doi, cited_by:.cited_by_count, oa_url:.open_access.oa_url}]}'
litcurl -G https://api.openalex.org/works --data-urlencode "search=expander graphs ramanujan" -d per-page=15 | jq "$J"
litcurl -G https://api.openalex.org/works --data-urlencode "filter=title_and_abstract.search:expander graphs ramanujan" -d sort=cited_by_count:desc -d per-page=15 | jq "$J"
```
Further filters, comma-joined inside `filter=`: `publication_year:2015-2024`, `type:dissertation` (theses), `is_oa:true`, `authorships.author.id:A…` (author ids are in a work's `authorships`). Lookup and citation graph, with `litcurl` and `J` as above:
```bash
litcurl https://api.openalex.org/works/doi:10.1038/nature12373 | jq '{id, title:.display_name, referenced_works}'   # also works/W…, works/pmid:…
litcurl -G https://api.openalex.org/works -d filter=cites:W4235946010 -d sort=cited_by_count:desc -d per-page=25 | jq "$J"      # papers citing W…
litcurl -G https://api.openalex.org/works -d filter=cited_by:W4235946010 -d per-page=50 | jq "$J"                              # its references
```

## Crossref (DOIs, SSRN)
Bibliographic metadata for every DOI. SSRN's own site and API are gated, but its working papers carry DOI prefix `10.2139`, so the second line is the open path to SSRN.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
J='{count:.message."total-results", results:[.message.items[]|{doi:.DOI, title:.title[0], year:.issued."date-parts"[0][0], type, venue:."container-title"[0], url:.URL}]}'
litcurl -G https://api.crossref.org/works --data-urlencode "query=cycle double cover conjecture" -d rows=15 | jq "$J"
litcurl -G https://api.crossref.org/works --data-urlencode "query=market microstructure noise" -d filter=prefix:10.2139 -d rows=15 | jq "$J"
```

## Semantic Scholar
Abstracts, an `openAccessPdf` link and arXiv/DOI cross-ids. Unauthenticated calls usually get a 429 at once, so retry once and otherwise fall back to OpenAlex, which covers the same citation graph.
```bash
set --; [ -n "$S2_API_KEY" ] && set -- -H "x-api-key: $S2_API_KEY"
curl -fsS --retry 1 -A literature-search/1.0 "$@" -G https://api.semanticscholar.org/graph/v1/paper/search \
  --data-urlencode "query=expander graphs ramanujan" -d limit=15 -d fields=title,year,externalIds,openAccessPdf,citationCount,abstract,url \
  | jq '{total, results:[.data[]?|{title, year, citationCount, arxiv:.externalIds.ArXiv, doi:.externalIds.DOI, pdf:.openAccessPdf.url, url}]}'
```

## Europe PMC (life sciences, medicine)
PubMed, PMC full text and preprints (`source:"PPR"`). When `pmcid` is set, the full text is JATS XML at `https://www.ebi.ac.uk/europepmc/webservices/rest/<pmcid>/fullTextXML`.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
litcurl -G https://www.ebi.ac.uk/europepmc/webservices/rest/search --data-urlencode "query=CRISPR off-target prediction" -d format=json -d pageSize=15 \
  | jq '{hits:.hitCount, results:[.resultList.result[]|{title, authors:.authorString, year:.pubYear, journal:.journalTitle, doi, pmid, pmcid, oa:.isOpenAccess, cited_by:.citedByCount}]}'
```

## Theses
OpenAlex `filter=type:dissertation` covers theses worldwide. HAL/TEL holds French theses, usually with the full PDF in `pdf`. Drop `tel/` from the path to search all of HAL.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
litcurl -G https://api.archives-ouvertes.fr/search/tel/ --data-urlencode "q=random matrices" -d wt=json -d rows=15 -d fl=title_s,authFullName_s,producedDateY_i,uri_s,doiId_s,fileMain_s \
  | jq '{count:.response.numFound, results:[.response.docs[]|{title:.title_s[0], authors:.authFullName_s, year:.producedDateY_i, uri:.uri_s, doi:.doiId_s, pdf:.fileMain_s}]}'
```
Browse-only catalogues: EThOS (UK), DiVA (Nordic), DART-Europe, university repositories (DSpace, eScholarship and similar), Harvard DASH. OATD and NDLTD exist but are often Cloudflare-blocked or down from datacenter IPs. Read a thesis's failed-attempt chapters and appendices, not only its main theorem.

## Unpaywall (DOI to open-access PDF)
Requires `UNPAYWALL_EMAIL`. If it is unset, use the `oa_url` from OpenAlex instead.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
doi=10.1038/nature12373
litcurl "https://api.unpaywall.org/v2/${doi#https://doi.org/}?email=${UNPAYWALL_EMAIL:?set UNPAYWALL_EMAIL}" \
  | jq '{doi, title, year, is_oa, oa_status, url:(.best_oa_location.url_for_pdf // .best_oa_location.url), version:.best_oa_location.version}'
```

## Physics (INSPIRE)
High-energy physics and related areas, with a full citation graph. Query syntax: `t` (title), `a` (author), `refersto:recid:N` (papers citing N), `citedby:recid:N` (N's references).
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
litcurl -G https://inspirehep.net/api/literature --data-urlencode "q=t holographic entanglement entropy" -d sort=mostcited -d size=15 -d fields=control_number,titles,citation_count,arxiv_eprints,dois \
  | jq '{total:.hits.total, results:[.hits.hits[].metadata|{recid:.control_number, title:.titles[0].title, cited_by:.citation_count, arxiv:.arxiv_eprints[0].value, doi:.dois[0].value}]}'
```

## Mathematics
TheoremSearch indexes millions of theorem, lemma and proposition statements from arXiv, the Stacks Project, ProofWiki and other sources. It searches *for a statement* semantically, so describe the result in words. Optional `"tags":["math.NT"]` and `"sources":["Stacks Project"]` narrow it.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
litcurl -X POST https://api.theoremsearch.com/search -H 'Content-Type: application/json' -d '{"query":"spectral gap of random regular graphs","n_results":10}' \
  | jq '[.theorems[]|{name, type:.theorem_type, score:(.score*100|round/100), slogan, paper:.paper.title, id:.paper.paper_id, year:.paper.year, link:.paper.link}]'
litcurl -G https://api.theoremsearch.com/graph/paper -d external_id=1306.5434 | jq '.statements|length'   # all statements of one arXiv paper
```
zbMATH Open reviews say what a paper actually proved. Its web UI is bot-gated, so use the REST API. Fields in the query: `ti: au: py: cc:` (MSC class) `ab: any:`. It answers HTTP 404 (`curl: (22)`), not an empty list, when nothing matches.
```bash
litcurl() { curl -fsS --retry 3 --retry-max-time 40 -A "literature-search/1.0${LIT_MAILTO:+ (mailto:$LIT_MAILTO)}" "$@"; }
litcurl -G https://api.zbmath.org/v1/document/_search --data-urlencode "search_string=any:pair correlation AND cc:11M26" -d results_per_page=15 \
  | jq '{n:(.result|length), results:[.result[]?|{id, url:.zbmath_url, title:(.title.title // .title), year, authors:[.contributors.authors[]?.name], msc:[.msc[]?.code], doi:([.links[]?|select(.type=="doi").identifier][0])}]}'
```
Older European journals are on EuDML (`https://eudml.org/search?q=…`) and NUMDAM (browse from `https://www.numdam.org/`; its search URL returns 400). Living references for definitions, not priority: Stacks Project, Kerodon, nLab. Concrete objects: LMFDB, OEIS, House of Graphs, FindStat. MathOverflow gives pointers, not proofs.

## Other fields
Economics: RePEc/IDEAS (`https://ideas.repec.org/`) and SSRN via Crossref. Computer science: OpenAlex and arXiv `cs.*`, since DBLP's API serves a bot challenge to scripts.
