#!/usr/bin/env python3
"""Independent checker for the Erdős #438 branch-and-bound certificates.

Certificate format (cert_<N>.txt[.gz]): a preorder list of nodes, one per
line:  R <v1> <v2> ... ; B <v>    (branch on v)
       R <v1> <v2> ... ; L        (leaf)
The checker maintains the current candidate mask and the number `cur` of
vertices already taken.  At each node it first applies the forced takes:
each listed vertex must currently have degree <= 1 in the candidate graph
(then some maximum independent set contains it: if its unique neighbour
were taken instead, swap; if neither, add it -- so
alpha(mask) = 1 + alpha(mask minus {v} and its neighbours)).
A branch node splits into include-v (cur+1, neighbours removed) and
exclude-v children, in that order.  At a leaf the checker itself builds a
partition of the remaining mask into cliques (greedy, specified below),
verifies that the parts are cliques partitioning the mask, and checks
cur + (#parts) <= target.  Since an independent set meets each clique in
at most one vertex, this proves alpha <= target for that subtree.
Nothing from the generator is trusted: branching exhaustiveness, forced
takes and the leaf bound are all re-verified here.
"""
import gzip
import math
import sys


def load_lines(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt") as f:
        return [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]


def check(path, N, target):
    sq = {s * s for s in range(2, int(math.sqrt(2 * N)) + 2)}
    verts = [a for a in range(1, N + 1) if 2 * a not in sq]
    idx = {a: i for i, a in enumerate(verts)}
    adj = [0] * len(verts)
    for a in verts:
        m = 0
        for b in verts:
            if a != b and a + b in sq:
                m |= 1 << idx[b]
        adj[idx[a]] = m
    lines = load_lines(path)
    pos = [0]
    leaves = [0]

    def clique_cover_bound(mask, cap):
        """Greedy clique partition; return #parts, or >cap early.
        Start each clique at the smallest-index remaining vertex; add the
        candidate with most neighbours in the candidate set (ties:
        smallest index).  Verifies each part is a clique."""
        bound = 0
        m = mask
        while m:
            v = (m & -m).bit_length() - 1
            clique = [v]
            cand = m & adj[v]
            m &= ~(1 << v)
            while cand:
                u, bestd, c = -1, -1, cand
                while c:
                    lsb = c & -c
                    w = lsb.bit_length() - 1
                    d = (cand & adj[w]).bit_count()
                    if d > bestd:
                        bestd, u = d, w
                    c ^= lsb
                clique.append(u)
                m &= ~(1 << u)
                cand &= adj[u]
            for i, a in enumerate(clique):
                for b in clique[i + 1:]:
                    assert (adj[a] >> b) & 1, "partition part is not a clique"
            bound += 1
            if bound > cap:
                return bound
        return bound

    sys.setrecursionlimit(100000)

    def rec(mask, cur):
        assert pos[0] < len(lines), "certificate truncated"
        line = lines[pos[0]]
        pos[0] += 1
        left, _, right = line.partition(";")
        toks = left.split()
        assert toks and toks[0] == "R", f"bad node line: {line}"
        for t in toks[1:]:
            assert int(t) in idx, f"forced take {t} is not a candidate vertex"
            v = idx[int(t)]
            assert (mask >> v) & 1, f"forced take {t} not in candidate set"
            nb = mask & adj[v]
            assert nb.bit_count() <= 1, f"forced take {t} has degree > 1"
            mask &= ~nb
            mask &= ~(1 << v)
            cur += 1
        rt = right.split()
        if rt == ["L"]:
            leaves[0] += 1
            if mask:
                bound = clique_cover_bound(mask, target - cur)
                assert cur + bound <= target, (
                    f"leaf bound {cur}+{bound} > target {target}")
            else:
                assert cur <= target, f"leaf cur {cur} > target {target}"
            return
        assert len(rt) == 2 and rt[0] == "B", f"bad node line: {line}"
        assert int(rt[1]) in idx, f"branch vertex {rt[1]} is not a candidate vertex"
        v = idx[int(rt[1])]
        assert (mask >> v) & 1, f"branch vertex {rt[1]} not in candidate set"
        rec(mask & ~adj[v] & ~(1 << v), cur + 1)   # include v
        rec(mask & ~(1 << v), cur)                  # exclude v

    rec((1 << len(verts)) - 1, 0)
    assert pos[0] == len(lines), "extra nodes after complete tree"
    print(f"OK {path}: a({N}) <= {target} certified "
          f"({len(lines)} nodes, {leaves[0]} leaves)")
    return True


def selftest(path, N, target):
    """Negative controls: corrupted certificates must be rejected."""
    import tempfile, os
    lines = load_lines(path)
    variants = {}
    variants["truncated"] = lines[: len(lines) // 2]
    variants["extra node"] = lines + ["R ; L"]
    # corrupt the first branch vertex to a forbidden vertex (2a a square)
    bad = list(lines)
    for i, ln in enumerate(bad):
        if "; B " in ln:
            bad[i] = ln.split(";")[0] + "; B 2"
            break
    variants["branch on forbidden vertex"] = bad
    for name, var in variants.items():
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("\n".join(var) + "\n")
            tmp = f.name
        try:
            check(tmp, N, target)
            raise SystemExit(f"NEGATIVE CONTROL FAILED: {name} accepted")
        except AssertionError as e:
            print(f"negative control OK: {name} rejected ({e})")
        finally:
            os.unlink(tmp)
    # A target one smaller must be rejected (the exhibited set of that
    # size is square-sum-free, so no sound certificate can prove it).
    try:
        check(path, N, target - 1)
        raise SystemExit("NEGATIVE CONTROL FAILED: target-1 accepted")
    except AssertionError as e:
        print(f"negative control OK: target-1 rejected ({e})")
    print("ALL NEGATIVE CONTROLS PASSED")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        selftest(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
        sys.exit(0)
    # usage: check_cert438.py cert_150.txt.gz 150 54 [cert_175... 175 62 ...]
    args = sys.argv[1:]
    assert len(args) % 3 == 0 and args, __doc__
    for i in range(0, len(args), 3):
        check(args[i], int(args[i + 1]), int(args[i + 2]))
    print("ALL CERTIFICATES VERIFIED")
