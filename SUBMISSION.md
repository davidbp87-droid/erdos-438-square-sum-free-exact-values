# Submission — Erdős Problem #438 (PARTIAL finite result)

- **Problem:** Erdős #438 — largest A ⊆ {1,…,N} with A + A containing no
  square numbers.
- **Claim:** exact values a(150) = 54, a(175) = 62, a(200) = 70, extending
  the OEIS A363069 b-file frontier (n = 126, a(126) = 45). Validation:
  a(71) = 27, a(126) = 45 reproduce known values.
- **Label:** PARTIAL finite result only. Not a complete solution of #438
  (the asymptotic was settled by Khalfalah–Lodha–Szemerédi, 2002) and not
  prize-eligible (no prize attaches to #438).
- **Submitter:** David Balsa <davidbp87@gmail.com>
- **Consent:** yes — David Balsa authorized this work and its submission.
- **AI disclosure:** produced with Muse (Meta) Spark 1.3. David Balsa
  authorized the work and did not personally check the computation.
- **Peer review:** not peer reviewed.
- **Proposed repository:** `erdos-438-square-sum-free-exact-values`
- **Date:** 2026-12-25

**Follow-up (2026-12-26).** Each upper bound now has an exact,
independently checkable branch-and-bound certificate (`cert_<N>.txt.gz`,
checked by `check_cert438.py` with negative controls), so the exact values
no longer rest on a solver's dual bound. See `FOLLOWUP.md`. Still a PARTIAL
finite result; not a complete solution and not prize-eligible.

Package: https://github.com/davidbp87-droid/erdos-438-square-sum-free-exact-values
