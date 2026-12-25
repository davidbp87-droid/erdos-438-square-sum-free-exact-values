"""Independent checker: every claimed set is square-sum-free (all pair sums,
including a+a), with negative controls. Usage: python3 verify438.py [data-dir]"""
import json, math, sys, glob, os

def issq(x):
    r = math.isqrt(x)
    return r * r == x

def check(N, S):
    assert S == sorted(set(S)) and all(1 <= a <= N for a in S), (N, S)
    for i, a in enumerate(S):
        for b in S[i:]:
            assert not issq(a + b), (N, a, b, a + b)
    return True

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "data")
    for f in sorted(glob.glob(os.path.join(d, "*result_*.json"))):
        r = json.load(open(f))
        print(os.path.basename(f), r["N"], "obj", r["obj"], "len", len(r["set"]),
              "ok", check(r["N"], r["set"]))
        assert r["obj"] == len(r["set"])
    S = json.load(open(os.path.join(d, "result_150.json")))["set"]
    for add in [2, 8, 18, 50]:
        try:
            check(150, sorted(S + [add]))
            print("NEGATIVE CONTROL FAILED add", add)
            sys.exit(1)
        except AssertionError as e:
            print("negative control rejected add", add, e)
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
