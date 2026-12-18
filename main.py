import os

# Per-size tables, built once and shared by every puzzle of that size:
# row/column peers, row/column units, and inequality bound masks.
TABLES = {}


def tables(n):
    t = TABLES.get(n)
    if t is not None:
        return t
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + k for k in range(n) if k != c]
                + [k * n + c for k in range(n) if k != r]
            ))
    units = [tuple(r * n + k for k in range(n)) for r in range(n)]
    units += [tuple(k * n + c for k in range(n)) for c in range(n)]
    full = (1 << n) - 1
    # below[k]: bits for values smaller than the value with bit k.
    # above[k]: bits for values larger than the value with bit k.
    below = [(1 << k) - 1 for k in range(n)]
    above = [full ^ ((1 << (k + 1)) - 1) for k in range(n)]
    t = (peers, units, full, below, above)
    TABLES[n] = t
    return t


def propagate(dom, stack, peers, below, above, ineq):
    """Queue-driven arc consistency. dom holds a value bitmask per cell.

    A settled cell removes its value from its row and column. An
    inequality a < b trims a below b's largest remaining value and b
    above a's smallest, even while both cells are still open, so bounds
    travel through empty cells instead of waiting for them to fill.
    Returns False on a wiped-out cell.
    """
    in_queue = bytearray(len(dom))
    push = stack.append
    pop = stack.pop
    for i in stack:
        in_queue[i] = 1
    while stack:
        i = pop()
        in_queue[i] = 0
        d = dom[i]
        if d == 0:
            return False
        if d & (d - 1) == 0:
            for p in peers[i]:
                if dom[p] & d:
                    nd = dom[p] & ~d
                    if nd == 0:
                        return False
                    dom[p] = nd
                    if not in_queue[p]:
                        in_queue[p] = 1
                        push(p)
        for j, i_is_smaller in ineq[i]:
            dj = dom[j]
            if i_is_smaller:
                nd_i = d & below[dj.bit_length() - 1]
                nd_j = dj & above[(d & -d).bit_length() - 1]
            else:
                nd_i = d & above[(dj & -dj).bit_length() - 1]
                nd_j = dj & below[d.bit_length() - 1]
            if nd_i == 0 or nd_j == 0:
                return False
            if nd_j != dj:
                dom[j] = nd_j
                if not in_queue[j]:
                    in_queue[j] = 1
                    push(j)
            if nd_i != d:
                dom[i] = nd_i
                d = nd_i
                if not in_queue[i]:
                    in_queue[i] = 1
                    push(i)
    return True


def hidden_singles(dom, units):
    """Assign any value that fits in only one cell of a row or column.

    Returns the list of newly settled cells, [] if none, or None on a
    contradiction (two homeless values sharing their only cell).
    """
    settled = []
    for unit in units:
        once = 0
        twice = 0
        placed = 0
        for i in unit:
            d = dom[i]
            twice |= once & d
            once |= d
            if d & (d - 1) == 0:
                placed |= d
        homeless = once & ~twice & ~placed
        if homeless:
            for i in unit:
                d = dom[i]
                if d & (d - 1) and d & homeless:
                    keep = d & homeless
                    if keep & (keep - 1):
                        return None
                    dom[i] = keep
                    settled.append(i)
    return settled


def solve(dom, stack, peers, units, below, above, ineq):
    while True:
        if not propagate(dom, stack, peers, below, above, ineq):
            return None
        stack = hidden_singles(dom, units)
        if stack is None:
            return None
        if not stack:
            break
    # Branch on the open cell with the fewest values left.
    best = -1
    best_count = 99
    for i, d in enumerate(dom):
        c = d.bit_count()
        if 1 < c < best_count:
            best_count = c
            best = i
            if c == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        trial = dom[:]
        trial[best] = bit
        got = solve(trial, [best], peers, units, below, above, ineq)
        if got is not None:
            return got
    return None


def main():
    names = os.listdir("/input")
    with open("/input/" + names[0], "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    total = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(total):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        peers, units, full, below, above = tables(n)
        cells = n * n
        dom = [full] * cells
        for i in range(cells):
            v = nums[pos + i]
            if v:
                dom[i] = 1 << (v - 1)
        pos += cells
        ineq = [[] for _ in range(cells)]
        for _ in range(k):
            a = nums[pos] * n + nums[pos + 1]
            b = nums[pos + 2] * n + nums[pos + 3]
            pos += 4
            ineq[a].append((b, True))
            ineq[b].append((a, False))
        ineq = [tuple(x) for x in ineq]
        solved = solve(dom, list(range(cells)), peers, units, below, above, ineq)
        for r in range(n):
            row = solved[r * n:(r + 1) * n]
            out_lines.append(" ".join(str(d.bit_length()) for d in row))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + names[0].replace(".in", ".out"), "w") as fh:
        fh.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
