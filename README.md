# Erdős Problem #438 — exact finite values a(150)=54, a(175)=62, a(200)=70

**Status: PARTIAL finite result. This is not a complete solution of Erdős
Problem #438 and is not prize-eligible** (no prize is attached to #438).
The asymptotic question was settled long ago (see below); this package only
extends the table of exact finite values beyond the previously tabulated
frontier.

## Exact statement

Erdős Problem #438 (erdosproblems.com/438): How large can
A ⊆ {1, …, N} be if A + A contains no square numbers? Here A + A includes
sums a + b with a = b allowed, so any a with 2a a perfect square
(a = 2t²) is forbidden outright. Write a(N) for the maximum |A|.

Known background: integers ≡ 1 (mod 3) give |A| ≥ N/3; Massias's residues
{1,5,9,13,14,17,21,25,26,29,30} mod 32 give |A| ≥ 11N/32.
Lagarias–Odlyzko–Shearer (1983) proved 11/32 sharp for the modular version;
Khalfalah–Lodha–Szemerédi (2002) proved |A| ≤ (11/32 + o(1))N in general.
So the main (asymptotic) question is already answered; nothing here claims
otherwise.

## Result (computed 2026-12-25)

Exact values beyond the OEIS A363069 b-file frontier (which stops at
n = 126, a(126) = 45):

| N   | a(N) | status |
|-----|------|--------|
| 71  | 27   | validation (matches OEIS A363069) |
| 126 | 45   | validation (matches OEIS b-file frontier) |
| 150 | 54   | **new exact value** |
| 175 | 62   | **new exact value** |
| 200 | 70   | **new exact value** |

Optimal sets are in `data/result_<N>.json`. For example an optimal
70-element set for N = 200 is
[3,4,7,11,15,19,23,27,31,35,39,40,43,47,48,51,55,56,59,63,64,67,68,71,75,
79,83,87,91,92,95,99,100,103,107,108,111,112,115,116,119,123,124,127,131,
135,136,139,143,147,151,152,155,159,160,163,167,168,171,175,176,179,180,
183,184,187,191,195,196,199].

Note a(150) = 54 > 11·150/32 ≈ 51.6 and a(200) = 70 > 11·200/32 = 68.75;
this is the expected finite-N boundary effect and does not contradict the
(11/32 + o(1))N asymptotic.

## Method

Maximum independent set in the conflict graph on {1,…,N} (edge a–b iff
a + b is a perfect square; vertices with 2a square removed), solved exactly
as a binary ILP with HiGHS 1.2.0 via `scipy.optimize.milp`
(`mip_rel_gap = 0`). `solve438.py` is the primary formulation
(x_a + x_b ≤ 1 for every square-sum pair). Solver logs in `logs/` show
primal bound = dual bound (gap 0%) at each N: N=150 in 36.2 s (500 edges,
335 nodes), N=175 in 47.7 s (631 edges, 519 nodes), N=200 in 46.0 s
(771 edges, 998 nodes).

## Adversarial verification

- **Second independent formulation** (`second438.py`): independently coded
  ILP with the pair constraints plus, for each square s, the partition
  constraint that the pairs (a, s−a) partition
  {a ∈ [1,N] : s−a ∈ [1,N]}, so the sum over that set is at most
  ⌈k/2⌉ (k = its size). It reproduced a(150)=54, a(175)=62, a(200)=70
  exactly (optimal, gap 0%; `data/second_result_<N>.json`,
  `logs/second438.log`), with different optimal sets.
- **Set verifier** (`verify438.py`): checks every claimed set directly
  against the definition (all pair sums including a+a are non-squares),
  and includes negative controls: adding 2, 8, 18 or 50 to the N=150 set
  is rejected (2+2=4, 31+50=81, etc.).
- **Validation against known values:** a(71)=27 and a(126)=45 reproduce
  OEIS A363069 (data line and b-file frontier respectively).
- **Clean-copy run:** the package was copied to a fresh directory and
  `verify438.py` plus a fresh `solve438.py 71` run were executed there
  (see commit history / run instructions below).

- **Checkable upper-bound certificates (added 2026-12-26).** The original
  version rested exactness of the upper bounds on HiGHS's dual bound; the
  reviewer's independent method reproduced only a(126). Each upper bound
  now has an exact, independently checkable certificate
  `cert_<N>.txt.gz`: a branch-and-bound tree for the maximum-independent-set
  problem in which every forced take is a vertex of degree ≤ 1 (some
  maximum independent set contains it), branching is include/exclude a
  vertex, and every leaf is closed by a partition of the remaining
  vertices into cliques (an independent set meets each clique at most
  once). `check_cert438.py` (pure Python 3) replays the tree, re-verifies
  every forced take and branching step, rebuilds and verifies the clique
  partition at each leaf itself, and checks the bound:
  a(150) ≤ 54 (79,057 nodes), a(175) ≤ 62 (418,709 nodes),
  a(200) ≤ 70 (921,355 nodes). Negative controls
  (`python3 check_cert438.py --selftest cert_150.txt.gz 150 54`): a
  truncated certificate, an extra node, branching on a forbidden vertex,
  and the same certificate with target 53 are all rejected. Together with
  the exhibited sets (lower bounds, checked by `verify438.py`) this makes
  the three exact values checkable without trusting any solver.
  A SAT/DRAT route was tried first and did not close in the time budget:
  CaDiCaL on the edge-clause + cardinality encoding of "independent set of
  size 55" at N=150 timed out at 60 s for each of the sequential-counter,
  totalizer, cardinality-network and mtotalizer encodings (90 s with
  sliding-window constraints added), as did Kissat/MapleCM (75 s) and
  native-cardinality Minicard/Gluecard (120 s); hence the equivalent
  branch-and-bound certificate above instead of a DRAT proof. See
  `FOLLOWUP.md`.

## Novelty check (2026-12-25)

- erdosproblems.com/438: statement as above, no prize; asymptotic settled
  by Khalfalah–Lodha–Szemerédi (2002). No exact-value table beyond OEIS.
- OEIS A363069 (internal page retrieved 2026-12-25, last modified
  2026-02-19): data through n=71 (a(71)=27); Links give Chai Wah Wu's
  table of n, a(n) for n=1..126 and Zachary DeStefano's page (n ≤ 100).
  The b-file https://oeis.org/A363069/b363069.txt was retrieved in full
  on 2026-12-25 and stops at "126 45". No values for n > 126.
- Zenodo site searches on 2026-12-25 for "Erdős Problem #438" / square-sum
  exact values returned only unrelated records; no #438 exact-value
  deposit found.
- erdosproblemaday.com/problem/438 (crawled 2026-12-24/25): status
  "Solved (Lean)" for the asymptotic statement; no exact-value submission
  for a(N), N > 126 found in site searches on 2026-12-25.
- Exact-value web searches ("A363069" 150/175/200) on 2026-12-25 returned
  only the OEIS entry and DeStefano's n ≤ 100 page.

Conclusion: a(150)=54, a(175)=62, a(200)=70 appear to be new exact values;
a(71) and a(126) are independent confirmations of known values. If any of
the three values turns out to have been recorded elsewhere, they should be
relabelled as independent confirmations.

## Files and run instructions

- `solve438.py` — primary ILP. Run: `python3 solve438.py 150 175 200`
  (writes `result_<N>.json` in the current directory; needs numpy/scipy).
- `second438.py` — strengthened second formulation, same usage.
- `verify438.py` — set verifier + negative controls:
  `python3 verify438.py` (reads `data/`).
- `cert_150.txt.gz`, `cert_175.txt.gz`, `cert_200.txt.gz` — upper-bound
  branch-and-bound certificates (see above).
- `check_cert438.py` — independent certificate checker:
  `python3 check_cert438.py cert_150.txt.gz 150 54 cert_175.txt.gz 175 62 cert_200.txt.gz 200 70`
  and `--selftest` negative controls.
- `gen_cert438.c` — certificate generator (not needed for checking):
  `cc -O2 -o gen_cert438 gen_cert438.c -lm && ./gen_cert438 150 54 cert_150.txt`.
- `data/` — result JSONs (primary and second formulation).
- `logs/` — HiGHS logs for the N=175/200 primary runs and the second
  formulation runs.
- `FOLLOWUP.md` — response to the reviewer's PARTIAL verdict.
- `SHA256SUMS` — SHA-256 hashes of the code, data, logs and certificates.

## Disclosure

Produced with AI assistance (Muse (Meta) Spark 1.3) under the direction of
David Balsa, who authorized the work and did not personally check the
computation. Not peer reviewed. See `SUBMISSION.md`.
