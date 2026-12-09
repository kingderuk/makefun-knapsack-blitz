# 0/1 knapsack, exact, batch solver (Python 3.13, standard library only).
#
# Reads the one file in /input (<id>.in): a first line T, then per case a
# line "N W" and N lines "weight value". Writes /output/<id>.out with one
# line per case: the largest total value of a subset of the case's items
# whose total weight is at most W, each item taken at most once.
#
# Every case meets at least one of four bounds, and the solver picks its
# method from the case itself:
#   - the usable items' total weight <= W: take them all (their value sum);
#   - n * W small: dynamic programming over capacities;
#   - n * (total usable value) small: dynamic programming over values
#     (the least weight that reaches each total value);
#   - n <= 30 with both products large: meet in the middle.
# Items heavier than W, and items of value 0, can never help and are
# dropped before any of this.

import os
from bisect import bisect_right


def dp_capacity(ws, vs, W):
    """Most value with total weight at most W, DP over capacities."""
    dp = [0] * (W + 1)
    for wi, vi in zip(ws, vs):
        dp[wi:] = [a if a >= b + vi else b + vi for a, b in zip(dp[wi:], dp)]
    return dp[W]


def dp_value(ws, vs, W, total_v):
    """Most value with total weight at most W, DP over values:
    dp[v] is the least total weight that reaches total value v."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in zip(ws, vs):
        dp[vi:] = [a if a <= b + wi else b + wi for a, b in zip(dp[vi:], dp)]
    for v in range(total_v, 0, -1):
        if dp[v] <= W:
            return v
    return 0


def meet_middle(ws, vs, W):
    """Exact by splitting the items in two halves: enumerate each half's
    subset sums that fit, prune the second half to the pairs no other pair
    beats, and pair every first-half sum with the best second-half sum
    that still fits by binary search."""
    n = len(ws)
    half = n // 2

    def subsets(lo, hi):
        sums = [(0, 0)]
        for i in range(lo, hi):
            wi = ws[i]
            vi = vs[i]
            sums += [(w + wi, v + vi) for w, v in sums if w + wi <= W]
        return sums

    first = subsets(0, half)
    second = subsets(half, n)
    second.sort()
    bw = []
    bv = []
    best = -1
    for w, v in second:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    ans = 0
    for w, v in first:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def frontier_solve(ws, vs, W):
    """Exact by the list of (weight, value) pairs no other pair beats,
    extended item by item. Only a fallback: the brief promises every
    case meets a bound one of the other methods is fast under, but a
    case that somehow meets none still gets an exact answer here
    instead of a table too large to build."""
    pairs = [(0, 0)]
    for wi, vi in zip(ws, vs):
        cand = [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
        merged = sorted(pairs + cand)
        pairs = []
        best = -1
        for w, v in merged:
            if v > best:
                pairs.append((w, v))
                best = v
    return pairs[-1][1]


def solve_case(nums, pos, n_items, W):
    """Solve one case starting at nums[pos]; return (answer, new pos)."""
    ws = []
    vs = []
    total_w = 0
    total_v = 0
    end = pos + 2 * n_items
    for i in range(pos, end, 2):
        w = nums[i]
        v = nums[i + 1]
        if w <= W and v > 0:
            ws.append(w)
            vs.append(v)
            total_w += w
            total_v += v
    pos = end
    if not ws:
        return 0, pos
    if total_w <= W:
        return total_v, pos
    n = len(ws)
    cost_cap = n * (W + 1)
    cost_val = n * (total_v + 1)
    if n <= 30:
        # Meet in the middle costs about 2 ** (n / 2) subset pairs; take
        # it when both DP tables would be far larger than that.
        mitm_cost = (1 << (n - n // 2)) + (1 << (n // 2))
        if mitm_cost * 24 < min(cost_cap, cost_val):
            return meet_middle(ws, vs, W), pos
    if min(cost_cap, cost_val) > 50_000_000:
        return frontier_solve(ws, vs, W), pos
    if cost_cap <= cost_val:
        return dp_capacity(ws, vs, W), pos
    return dp_value(ws, vs, W, total_v), pos


def main():
    in_dir = "/input" if os.path.isdir("/input") else "input"
    out_dir = "/output" if os.path.isdir("/output") else "output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n_items = nums[pos]
        W = nums[pos + 1]
        pos += 2
        ans, pos = solve_case(nums, pos, n_items, W)
        answers.append(str(ans))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main()
