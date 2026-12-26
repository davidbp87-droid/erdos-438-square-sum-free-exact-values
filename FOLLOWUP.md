# Follow-up — Erdős #438 (2026-12-26)

Reviewer verdict on the original submission: PARTIAL. The sets were
correct and the solver reproduced a(150)=54, a(175)=62, a(200)=70, but the
reviewer's independent method reproduced only a(126); a checkable proof
certificate (e.g. SAT proof log / DRAT) for the three upper bounds would
close it.

## What was added

An exact, independently checkable certificate for each upper bound
(equivalent in force to a DRAT proof for these finite statements):

- `cert_150.txt.gz` — a(150) ≤ 54, 79,057 tree nodes (39,529 leaves)
- `cert_175.txt.gz` — a(175) ≤ 62, 418,709 tree nodes (209,355 leaves)
- `cert_200.txt.gz` — a(200) ≤ 70, 921,355 tree nodes (460,678 leaves)

Each certificate is a preorder branch-and-bound tree for the maximum
independent set in the square-sum conflict graph (vertices with 2a a
perfect square removed). Node format: `R <forced takes…> ; B <v>` or
`R <forced takes…> ; L`. A forced take is a vertex of degree ≤ 1 in the
current candidate graph — some maximum independent set contains it (swap
out its unique neighbour if present, else add it), so
α(mask) = 1 + α(mask minus the vertex and its neighbours). Branching is
include-v / exclude-v. A leaf is closed by a partition of the remaining
vertices into cliques: an independent set meets each clique in at most
one vertex, so α(remaining) ≤ number of parts.

`check_cert438.py` (pure Python 3, no dependencies) is the independent
checker. It trusts nothing from the generator: it replays the tree,
verifies every forced take really has degree ≤ 1, verifies branching is
exhaustive, rebuilds the greedy clique partition at each leaf itself and
verifies the parts really are cliques partitioning the remaining set, and
checks taken + #parts ≤ target at every leaf. Run:

```
python3 check_cert438.py cert_150.txt.gz 150 54 cert_175.txt.gz 175 62 cert_200.txt.gz 200 70
# OK cert_150.txt.gz: a(150) <= 54 certified (79057 nodes, 39529 leaves)
# OK cert_175.txt.gz: a(175) <= 62 certified (418709 nodes, 209355 leaves)
# OK cert_200.txt.gz: a(200) <= 70 certified (921355 nodes, 460678 leaves)
```

Negative controls (`python3 check_cert438.py --selftest cert_150.txt.gz
150 54`), all rejected as required: certificate truncated to half its
nodes; an extra node appended; first branch vertex replaced by the
forbidden vertex 2; and the genuine certificate checked against target 53
(rejected at a leaf with bound 5+49 > 53 — as it must be, since a
54-element square-sum-free set is exhibited and checked by
`verify438.py`).

With the exhibited optimal sets (lower bounds) this makes
a(150)=54, a(175)=62, a(200)=70 checkable end-to-end without trusting
HiGHS or any other solver. `gen_cert438.c` is the generator, included for
reproducibility; checking does not need it.

## SAT/DRAT attempt (did not close)

A DRAT proof was attempted first. Encoding: one Boolean per vertex, a
binary clause per square-sum pair, unit clauses for forbidden vertices,
and a cardinality constraint "at least 55 true" at N=150. CaDiCaL 3.1.1
timed out at 60 s on each of the sequential-counter, totalizer,
cardinality-network and mtotalizer encodings, and at 90 s with
sliding-window α constraints added; Kissat and MapleCM timed out at 75 s
(mtotalizer encoding); native-cardinality Minicard and Gluecard timed out
at 120 s. No DRAT proof was obtained in this budget, hence the equivalent
branch-and-bound certificate above. This is a statement about these
bounded attempts only, not about SAT infeasibility in principle.

## Limits (unchanged)

PARTIAL finite result only: not a complete solution of Erdős #438 (the
asymptotic was settled by Khalfalah–Lodha–Szemerédi, 2002) and not
prize-eligible (no prize attaches to #438). Novelty caveats in README.md
are unchanged.

Submitter: David Balsa <davidbp87@gmail.com>. Consent: yes.
AI disclosure: produced by Muse (Meta) Spark 1.3 under David Balsa's
authorization; David did not personally check the computation.
Not peer reviewed.
