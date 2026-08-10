# §4.6 addition — the 2/3 "half-pervasive" keywords

Requested by Veronika 2026-08-06 (Slack): combine 3/3 and 2/3 so that "most cover all or
nearly all doc parts". Numbers from `halfperv.py` / `halfperv-report.txt`.

**Headline:** at least 2 of 3 segments = **66% (en) / 63% (fi) / 69% (fr)**.

---

## 1. Paste this after the position-specific paragraph

> Relaxing the criterion from three segments to at least two changes the picture substantially.
> Keywords stable in at least two of the three segments account for 66\% (English), 63\%
> (Finnish) and 69\% (French) of all keywords, so around two thirds of what the classifier
> relies on is shared by most of a document rather than being confined to one part of it.
>
> The keywords stable in exactly two segments are not, however, merely borderline cases of
> pervasiveness: the segment they are missing from is disproportionately the beginning.
> Restricting this count to the six registers whose segment lists are all truncated at the same
> 200-keyword limit, so that differences in list length cannot bias the comparison, the missing
> segment is the beginning for 45\% of these keywords, the end for 32\% and the middle for only
> 23\%. Middle and end sections thus share vocabulary more closely with each other than either
> does with beginnings, and beginnings carry additional distinctive material on top of a shared
> core. This is the same asymmetry that the position-specific counts show, measured a different
> way. Consistent with it, the wider set is somewhat less well confirmed against the
> full-document keyword lists than the pervasive set alone (57\%, 59\% and 52\% versus 71\%,
> 65\% and 60\%), as expected if the additional keywords are genuinely more position-bound.
>
> Both observations point the same way. The text macrostructure hypothesis would predict that
> each part of a document signals its register through its own distinct apparatus; what we find
> instead is a substantial shared core running through the whole document, with beginnings ---
> the structurally most marked part --- carrying extra material of their own.

## 2. Three corrections to what is already in §4.6

**(a) Wrong abbreviation — introduced in the paste.** Current text reads "the end-only keywords
of ID (Informational Description)". ID is Interactive Discussion; Informational Description is
**IN**, and those keywords are IN's. Fix to `IN (Informational Description)`.

**(b) `references` is not an end-only keyword — my error in the original draft.** Verified: for
en/IN, `references` is stable in **all three** segments (it is a pervasive keyword, and it is in
the full-document list). `disclaimer` and `conclusion` are correctly end-only. Minimal fix: drop
`references` from that list, leaving "include \textit{disclaimer} and \textit{conclusion}".
(`methodology` is a verified en/IN end-only alternative if a third item is wanted.)

**(c) Soften the truncation clause — it currently overclaims.** Current text: "…where no
truncation occurs the shares are considerably higher, reaching 73\% (English) and 76\% (French)
for SP (Spoken)." The trouble is that the untruncated set consists of **only SP and ID**, and ID
is 15\% / 15\% / 36\%. Mean pervasive share is 45\% for untruncated registers against 42\% for
truncated ones — i.e. essentially no difference. The high figures are an SP fact, not a
truncation fact. Suggested replacement:

> …these shares are lower bounds, since a keyword can fail the pervasiveness test simply by
> falling below the cut-off in one segment. The untruncated SP (Spoken) lists reach 73\%
> (English) and 76\% (French).

## 3. Why this is a better argument than the cap conjecture

Worth knowing before replying to Veronika: **the "the 200-cap depresses the 3/3 share" argument
does not survive checking**, and the new material makes it unnecessary.

- The only untruncated registers are SP and ID. SP is high (73/76/55) but ID is low (15/15/36),
  so untruncated mean pervasiveness (45%) is barely above truncated (42%). The "~70% for
  uncapped combos" figure quoted in Slack holds for SP alone.
- A cap-noise account also predicts that the segment missing from a 2/3 keyword should be
  roughly uniform across positions. It is not: 45/23/32 on the truncation-free subset. So the
  2/3 class is mostly **real positional structure**, not measurement artifact.

That is a stronger position, not a weaker one. Veronika's own worry was that the cap argument is
"slightly post-hoc and maybe conjecture". It can now simply be dropped: the ≥2/3 share gives her
the number she wanted (63–69%), and the beginning-vs-rest asymmetry explains *why* the 3/3 figure
is lower without appealing to a measurement artifact — while still cutting against the
macrostructure hypothesis, since middle and end are the parts that resemble each other.

## 4. Optional table variant

The means could go into Table \ref{tab:pervasive} as a third column per language (Perv. / ≥2/3 /
Full), but that takes it to 10 columns and would need `\footnotesize`. Prose is probably the
better trade at this stage.

Per-register ≥2/3 shares, if wanted:

| | en | fi | fr |
|---|---|---|---|
| IN | 59 | 56 | 62 |
| NA | 67 | 62 | 70 |
| OP | 69 | 70 | 67 |
| HI | 52 | 62 | 60 |
| IP | 66 | 67 | 69 |
| MT | 69 | 63 | 64 |
| SP | 89 | 82 | 86 |
| ID | 56 | 43 | 72 |
| **Mean** | **66** | **63** | **69** |
