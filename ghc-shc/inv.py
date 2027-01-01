#!/usr/bin/env python3
# inv.py: the owner's program of 2026-12-31T00:12:39Z, kept verbatim below, with a main added under it that feeds it two files as byte sequences.
# Owner: "הרץ ghc על shc". a and b are the bytes of two .shc, as the .ghc archives of the namespace hold them.
# --- his program, unchanged ---
from collections import Counter
import math
import random

def mod3_hist(seq: list[int]) -> list[int]:
    c = Counter(x % 3 for x in seq)
    return [c[0], c[1], c[2]]

def chi2_uniform3(counts: list[int]) -> float:
    n = sum(counts)
    if n == 0:
        return 0.0
    exp = n / 3.0
    return sum((k - exp) ** 2 / exp for k in counts)

def tvd_uniform3(counts: list[int]) -> float:
    n = sum(counts)
    if n == 0:
        return 0.0
    return 0.5 * sum(abs(k / n - 1.0 / 3.0) for k in counts)

def inv_score_12(ca: list[int], cb: list[int]) -> float:
    """מדד פשוט להיפוך 1<->2 מנורמל לגודל המדגם."""
    na, nb = sum(ca), sum(cb)
    if na == 0 or nb == 0:
        return 0.0
    return ((ca[1] / na) - (ca[2] / na)) - ((cb[1] / nb) - (cb[2] / nb))

def analyze_inversion(a: list[int], b: list[int], max_shift: int = 8, n_perm: int = 2000, seed: int = 42) -> None:
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]

    ha, hb = mod3_hist(a), mod3_hist(b)
    print(f"N={n} | hist_a={ha} chi2={chi2_uniform3(ha):.2f} tvd={tvd_uniform3(ha):.3f}")
    print(f"N={n} | hist_b={hb} chi2={chi2_uniform3(hb):.2f} tvd={tvd_uniform3(hb):.3f}")
    print(f"inv_score(k=0)={inv_score_12(ha, hb):+.3f}")

    # 1. סריקת הזזות k בין a ל-b
    best_k, best_match = 0, -1.0
    print("\n[Shift scan: k -> (sum_mod3_0_share, inv_score)]")
    for k in range(-max_shift, max_shift + 1):
        if k < 0:
            sa, sb = a[-k:], b[:n + k]
        elif k > 0:
            sa, sb = a[:n - k], b[k:]
        else:
            sa, sb = a, b
        if len(sa) < 5:
            continue
        sums = Counter((x + y) % 3 for x, y in zip(sa, sb))
        zero_share = sums[0] / len(sa)
        score = inv_score_12(mod3_hist(sa), mod3_hist(sb))
        marker = " <-- best_sum0" if zero_share > best_match else ""
        if zero_share > best_match:
            best_match, best_k = zero_share, k
        print(f"k={k:+d}: len={len(sa):3d} (a+b)%3==0:{zero_share:.3f} inv_score:{score:+.3f}{marker}")
    print(f"best_shift_for_sum0={best_k}")

    # 2. יציבות חלונות (למדגמים גדולים יותר)
    if n >= 40:
        win = max(20, n // 5)
        print(f"\n[Rolling windows: size={win}]")
        for start in range(0, n - win + 1, win):
            wa, wb = a[start:start + win], b[start:start + win]
            print(f"[{start}:{start+win}] inv_score={inv_score_12(mod3_hist(wa), mod3_hist(wb)):+.3f}")

    # 3. מבחן תמורות פשוט להפרש ההיפוך
    rng = random.Random(seed)
    pooled = a + b
    obs = abs(inv_score_12(ha, hb))
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(pooled)
        pa, pb = pooled[:n], pooled[n:]
        if abs(inv_score_12(mod3_hist(pa), mod3_hist(pb))) >= obs:
            ge += 1
    print(f"\nperm_p_value={ge / n_perm:.4f} (n_perm={n_perm})")
# --- end of his program ---

if __name__ == "__main__":
    import sys
    name, pa, pb = sys.argv[1], sys.argv[2], sys.argv[3]
    if pa == "pulses":   # the two lists of his Main.hs, one per line, as numbers
        rows = [[int(x) for x in l.split()] for l in open(pb).read().splitlines() if l.strip()]
        a, b = rows[0], rows[1]
    else:
        a = list(open(pa, "rb").read()); b = list(open(pb, "rb").read())
    print("CHNK|inv|%s|a=%d|b=%d" % (name, len(a), len(b)), flush=True)
    analyze_inversion(a, b)
