# Draft prose for the SACX paper

Two pieces, both requested by Veronika 2026-08-04:
1. a short explanation of how SACX was done (§4.5 or §3, wherever it fits best);
2. a new §4.6 on pervasive vs. position-specific keywords — **conditional on the pervasive
   keywords looking reasonable, which they do** (see `pervasive-report.txt`).

Numbers below all come from `pervasive.py` over
`keywords/antti-seg/thirds/{beginning,middle,end}/style-all/threshold-04/{en,fi,fr}/`.

---

## 1. How SACX was done

> To analyse which linguistic features the classifier relies on, we applied the Stable
> Attribution Class Explanation method (SACX) \citep{ronnqvist-etal-2022-explaining}, which
> derives class-level keyword lists from token-level attributions produced by Integrated
> Gradients (IG) \citep{pmlr-v70-sundararajan17a}. For each document, and separately for each
> register predicted for it, IG accumulates the gradient of that register's score along a
> straight path in embedding space from a baseline input to the actual input, and assigns each
> token the resulting attribution. We computed attributions at the embedding layer using a
> blank-token baseline and 10 integration steps, summed them over the embedding dimensions and
> normalised them per document; sub-word attributions were merged to word level by taking the
> largest absolute value within each word. Word-level attributions were then averaged across
> documents to give a mean importance per token per register. A token is retained as a keyword
> for a register only if it recurs in at least 60\% of the document batches in which that
> register appears — the stability criterion that gives the method its name, and which
> suppresses attributions driven by individual documents. We keep at most the 200
> highest-scoring stable tokens per register.
>
> Two details of our setup should be noted. First, in its original formulation SACX assesses
> stability across several independently trained classifiers; we use a single classifier and
> assess stability across document batches instead, so the criterion here controls for
> document-level rather than model-level variation. Second, attributions were computed for
> every register whose prediction probability exceeded 0.5, which is stricter than the 0.35
> threshold used for the label assignments reported elsewhere in this paper; the keyword lists
> therefore rest on the classifier's more confident predictions.

**Why the second caveat is in there:** the explain step selects attribution targets at a
hardcoded `sigmoid > 0.5` (`explain_multilabel.py`, `wrt_class="winner"`). The `--prediction_th=0.4`
that the output paths advertise (`threshold-04/`) filters on `max(probs)` per row, which is always
already `> 0.5` for any explained row — so it removed nothing. The effective threshold is 0.5. It is
better to state this than to let the path name imply 0.4.

---

## 2. Draft §4.6 — Pervasive and position-specific keywords

> Section 4.5 showed that the *rankings* of the features the classifier relies on are highly
> correlated across document segments. This leaves open a more direct question: which features
> are actually shared between segments, and what do the ones that are not shared look like? If
> the classifier's register signal is carried by pervasive linguistic repertoires, the keywords
> shared by all three segments should be recognisable register vocabulary, and the keywords
> specific to a single segment should be the residue of text macrostructure.
>
> For each main register and language we compared the stable keyword lists of the three document
> thirds. We call a keyword *pervasive* if it is stable in all three segments and
> *position-specific* if it is stable in exactly one. As an additional check we compared the
> pervasive keywords against the keyword lists extracted from the full documents.
>
> Table X reports the results. Averaged over the eight registers with non-empty keyword lists,
> 42\% (English), 40\% (Finnish) and 46\% (French) of all keywords are pervasive, and of those
> pervasive keywords 71\%, 65\% and 60\% respectively also appear in the full-document keyword
> lists. These proportions are conservative for the six registers whose lists are truncated at
> the 200-keyword limit, where a keyword can fail the pervasiveness test simply by falling below
> the cut-off in one segment; in the registers where no truncation occurs the pervasive share is
> considerably higher, reaching 73\% (English) and 76\% (French) for Spoken.
>
> Qualitatively, the pervasive keywords are register vocabulary. For Narrative they include
> *blog, post, said, yesterday, comment, photos, readers, news, announced* and the weekday names;
> for How-to *recipe, tips, instructions, guide, steps, method, follow, apply*; for Informational
> Persuasion *clients, product, prices, customers, affordable, experts, offer, guarantee*; for
> Spoken *tell, yes, talk, say, feel, think, yeah*. The position-specific keywords, by contrast,
> are recognisably macrostructural: the end-of-document keywords for Informational Description
> include *disclaimer, conclusion, references*, those for Informational Persuasion include
> *consultation, appointment, booking, pricing, packages*, and those for How-to include *finally,
> advice, tip*.
>
> This is the linguistic counterpart of the quantitative results above. The features that the
> classifier relies on throughout a document are register repertoire; the features tied to a
> single position form a comparatively thin layer of macrostructural marking. Lyrical was
> excluded from this analysis, as too few documents carry that label for any keyword to pass the
> stability criterion.

### Table X (summary, per language × main register)

Columns: stable keywords per segment (beg/mid/end) · pervasive (3/3) · pervasive share of union ·
of those, also in the full-document list · whether all three lists hit the 200 cap.

| lang | reg | beg | mid | end | pervasive | share | in full-doc | capped |
|---|---|---|---|---|---|---|---|---|
| en | IN | 200 | 200 | 200 | 120 | 40% | 65 | Y |
| en | NA | 200 | 200 | 200 | 120 | 42% | 86 | Y |
| en | OP | 200 | 200 | 200 | 131 | 47% | 78 | Y |
| en | HI | 200 | 200 | 200 | 98 | 30% | 64 | Y |
| en | IP | 200 | 200 | 200 | 120 | 41% | 84 | Y |
| en | MT | 200 | 200 | 200 | 137 | 50% | 87 | Y |
| en | SP | 159 | 195 | 186 | 150 | 73% | 125 | · |
| en | ID | 105 | 200 | 200 | 45 | 15% | 45 | · |
| fi | IN | 200 | 200 | 200 | 93 | 29% | 55 | Y |
| fi | NA | 200 | 200 | 200 | 119 | 40% | 53 | Y |
| fi | OP | 200 | 200 | 200 | 123 | 44% | 55 | Y |
| fi | HI | 200 | 200 | 200 | 118 | 40% | 78 | Y |
| fi | IP | 200 | 200 | 200 | 139 | 50% | 81 | Y |
| fi | MT | 200 | 200 | 200 | 133 | 47% | 80 | Y |
| fi | SP | 21 | 37 | 32 | 21 | 55% | 19 | · |
| fi | ID | 194 | 200 | 200 | 56 | 15% | 56 | · |
| fr | IN | 200 | 200 | 200 | 118 | 40% | 63 | Y |
| fr | NA | 200 | 200 | 200 | 139 | 51% | 71 | Y |
| fr | OP | 200 | 200 | 200 | 124 | 44% | 57 | Y |
| fr | HI | 200 | 200 | 200 | 97 | 31% | 60 | Y |
| fr | IP | 200 | 200 | 200 | 129 | 46% | 55 | Y |
| fr | MT | 200 | 200 | 200 | 130 | 45% | 73 | Y |
| fr | SP | 141 | 153 | 143 | 127 | 76% | 96 | · |
| fr | ID | 83 | 155 | 200 | 76 | 36% | 73 | · |

LY is empty in all 24 combos and is omitted.

---

## Open points for Antti / Veronika

- **ID is the low outlier on this measure** (15% pervasive in en and fi), whereas §4.5 reports IN
  as the low-end outlier of the Spearman correlations. Not a contradiction — set overlap and rank
  correlation measure different things — but worth a sentence if both analyses stay in the paper.
- **Halves and `pars` segmentations are also available** (same pipeline, same settings) if a
  robustness check on the thirds result is wanted.
- The 200-keyword cap is the main measurement limitation here. It could be removed by re-running
  `kws.py` with a larger `--save_n`, if the reviewers would want unbiased pervasiveness shares.
