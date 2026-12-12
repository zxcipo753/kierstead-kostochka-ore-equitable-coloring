#!/usr/bin/env python3
"""Exact supplementary checks for Ore-type equitable coloring.

Run with Python 3.9 or later. The coefficient checks are symbolic. Graphs,
paths and degree profiles range over the finite families generated below.
"""
import ast
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path


counts = Counter()
rejected = []


class Failure(ValueError):
    """An exact test or a deliberately bad control failed."""


def need(test, kind, *args):
    if not test:
        raise Failure(kind, *args)


def reject(kind, func, *args):
    try:
        func(*args)
    except Failure as exc:
        need(exc.args[0] == kind, "wrong negative", kind, exc.args)
        rejected.append(kind)
        return
    raise Failure("control accepted", kind)


def source_check():
    modules = {"ast", "collections", "fractions", "itertools", "pathlib"}
    bad_calls = {"compile", "eval", "exec", "__import__"}
    audit = [0, 0, 0, 0]
    for n in ast.walk(ast.parse(Path(__file__).read_text(encoding="utf8"))):
        if isinstance(n, ast.Call):
            audit[0] += (getattr(n.func, "id", "") in bad_calls
                         or getattr(n.func, "attr", "") in bad_calls)
        audit[1] += isinstance(n, ast.Assert)
        audit[2] += isinstance(n, ast.Pass)
        audit[3] += isinstance(n, ast.ExceptHandler) and n.type is None
        need(not isinstance(n, ast.Div), "inexact division")
        if isinstance(n, ast.Constant):
            need(not isinstance(n.value, (float, complex)), "inexact literal")
        if isinstance(n, ast.Import):
            need(all(a.name in modules for a in n.names), "bad module")
        if isinstance(n, ast.ImportFrom):
            need(not n.level and n.module in modules, "bad import")
    need(audit == [0] * 4, "AST audit", audit)
    return "/".join(map(str, audit))


def graph(n, edges=()):
    g = [set() for _ in range(n)]
    for x, y in edges:
        need(0 <= x < n and 0 <= y < n and x != y, "invalid edge")
        g[x].add(y)
        g[y].add(x)
    return g


def ore(g, r):
    need(all(len(v) + len(g[j]) <= 2 * r for v in g for j in v), "Ore")


def proper(g, classes, r, equal=True, removal=None):
    need(len(classes) == r, "palette size")
    expected = set(range(len(g)))
    if removal is not None:
        need(removal in expected, "invalid removal")
        expected.remove(removal)
    seen = set()
    for part in classes:
        members = set(part)
        for v in part:
            need(0 <= v < len(g) and v not in seen and not (g[v] & members), "improper")
            seen.add(v)
    need(seen == expected, "coverage")
    if equal:
        sizes = list(map(len, classes))
        need(max(sizes) - min(sizes) <= 1, "unequal")


def component(g, start, active):
    reached = {start}
    todo = [start]
    while todo:
        v = todo.pop()
        for w in g[v] & active:
            if w not in reached:
                reached.add(w)
                todo.append(w)
    return reached


def balanced_two(g, active):
    unused = set(active)
    sums = {0}
    while unused:
        v = min(unused)
        signs = {v: 1}
        todo = [v]
        while todo:
            x = todo.pop()
            for y in g[x] & unused:
                if y in signs:
                    if signs[y] == signs[x]:
                        return False
                else:
                    signs[y] = -signs[x]
                    todo.append(y)
        unused.difference_update(signs)
        d = sum(signs.values())
        sums = {a + z for a in sums for z in (d, -d)}
    return 0 in sums


def require_two(g, active):
    need(balanced_two(g, active), "no equal bipartition")


def max_match(rows):
    owner = {}

    def augment(i, seen):
        for x in rows[i]:
            if x in seen:
                continue
            seen.add(x)
            if x not in owner or augment(owner[x], seen):
                owner[x] = i
                return True
        return False

    for i in range(len(rows)):
        augment(i, set())
    return owner


def require_sdr(rows):
    need(len(max_match(rows)) == len(rows), "no representatives")


def perfect_pairs(g, remaining):
    if not remaining:
        return True
    u = min(remaining)
    return any(perfect_pairs(g, remaining - {u, v})
               for v in remaining - {u} - g[u])


def excluded(g, r):
    # Under the Ore hypothesis an excluded copy must already be a component.
    unused = set(range(len(g)))
    while unused:
        v = min(unused)
        c = component(g, v, unused)
        unused -= c
        if len(c) == r + 1 and all(len(g[u]) == r for u in c):
            return True
        if len(c) == 2 * r and len(g[v]) % 2:
            shore = c - g[v]
            if all(g[u] == g[v] for u in shore) and all(g[u] == shore for u in g[v]):
                return True
    return False


def test_small():
    # All labeled graphs of order 6, then maximal matching barriers up to 24.
    edges = list(combinations(range(6), 2))
    for m in range(1 << len(edges)):
        g = graph(6, (e for j, e in enumerate(edges) if m >> j & 1))
        if any(len(row) + len(g[y]) > 6 for row in g for y in row):
            continue
        paired_ok = perfect_pairs(g, set(range(6)))
        need(paired_ok == balanced_search(g, 3), "order six coloring")
        need(paired_ok != excluded(g, 3), "order six obstruction")
        if not paired_ok:
            counts["six-vertex obstructions"] += 1
        counts["six-vertex Ore graphs"] += 1

    def parts(n, low=1):
        if n == 0:
            yield ()
        for i in range(low, n + 1):
            for tail in parts(n - i, i):
                yield (i,) + tail

    for r in range(3, 13):
        for j in range(r):
            for p in parts(2*r - j):
                if sum(v % 2 for v in p) < j + 2:
                    continue
                counts["matching barriers"] += 1
                if 2*j + p[0] + p[1] < 2*r:
                    continue
                need((j == 0 and len(p) == 2 and p[0] % 2)
                     or (j == r-1 and p == (1,) * (r+1)), "barrier parity", r, j, p)
        for n in range(1, 6*r + 1):
            pad = (-n) % r
            q = (n + pad) // r
            sizes = [q - (i < pad) for i in range(r)]
            need(sum(sizes) == n and max(sizes)-min(sizes) <= 1, "padding")
            counts["padding residues"] += 1


def biclique(r, m, isolates=0):
    return graph(2*r + isolates, product(range(m), range(m, 2*r)))


def paired(vs):
    need(len(vs) % 2 == 0, "odd shore")
    return [vs[i:i+2] for i in range(0, len(vs), 2)]


def test_shores():
    for r in range(3, 31):
        for m in range(1, 2*r):
            g = biclique(r, m)
            ore(g, r)
            need(excluded(g, r) == bool(m % 2), "shore recognition")
            left, right = list(range(m)), list(range(m, 2*r))
            if not m % 2:
                proper(g, paired(left) + paired(right), r)
            else:
                # Removing one edge, adjoining an isolate and doubling the component.
                if len(right) == 1:
                    left, right = right, left
                g2 = [s.copy() for s in g]
                g2[left[0]].remove(right[0])
                g2[right[0]].remove(left[0])
                proper(g2, [[left[0], right[0]]] + paired(left[1:]) + paired(right[1:]), r)
                classes = [left[:1], right[:3]] + paired(left[1:]) + paired(right[3:])
                plus = [z[:] for z in classes]
                plus[0].append(2*r)
                proper(biclique(r, m, 1), plus, r)
                g3 = g + [{x + 2*r for x in row} for row in g]
                double = [part + [x + 2*r for x in classes[1-i if i < 2 else i]]
                          for i, part in enumerate(classes)]
                proper(g3, double, r)
                for removal in (0, m):
                    a = [x for x in range(m) if x != removal]
                    b = [x for x in range(m, 2*r) if x != removal]
                    if not len(a) % 2:
                        a, b = b, a
                    repair = [a[:1]] + paired(a[1:]) + paired(b)
                    proper(g, repair, r, removal=removal)
                    need(sorted(map(len, repair)) == [1]+[2]*(r-1), "damaged biclique")
                    counts["biclique vertex repairs"] += 1
            counts["complete bipartite examples"] += 1
        # Every possible inaccessible side in the pair obstruction.
        for b in range(1, r):
            m = 2*b+1
            g = biclique(r, m)
            classes = [list(range(m, m+1))] + paired(list(range(m+1, 2*r)))
            classes += [[0, 1, 2]] + paired(list(range(3, m)))
            proper(g, classes, r, equal=False)
            acc = {0}
            for unused in range(r):
                acc |= {i for i, c in enumerate(classes)
                        if any(not (g[x] & set(classes[j])) for x in c for j in acc)}
            need(len(classes) == r and r-len(acc) == b, "exceptional split")
            counts["sharp splits"] += 1


def test_merges():
    # A type (k, a) retains color k and forbids at most one different color a
    # on the extra occurrence. -1 is an unrestricted extra occurrence.
    for r in range(3, 7):
        types = [(k, a) for k in range(r) for a in range(-1, r) if k != a]
        allc = set(range(r))
        for pairs in combinations_with_replacement(types, r-1):
            used = {k for k, a in pairs}
            bars = {a for k, a in pairs}
            center = min(bars) if len(bars) == 1 and -1 not in bars else min(allc - used)
            need(center not in used, "center collision")
            require_sdr([allc - {a, center} for k, a in pairs])
            counts["merged neighbor types"] += 1
        for colors in combinations_with_replacement(range(-1, r), r):
            if len(set(colors)) > 1 or -1 in colors:
                require_sdr([allc - {c} for c in colors])
                counts["clique port patterns"] += 1


def test_access():
    # All rooted digraphs up to five accessible names. Edges out of root irrelevant.
    for a in range(2, 6):
        vset = set(range(a))
        arcs = [(i, j) for i in range(1, a) for j in vset-{i}]
        for bits in range(1 << len(arcs)):
            out = [set() for _ in range(a)]
            for i, (x, y) in enumerate(arcs):
                if bits >> i & 1:
                    out[x].add(y)

            def reach(removed):
                ans = {0} - removed
                while True:
                    more = {x for x in vset - ans - removed if out[x] & ans}
                    if not more:
                        return ans
                    ans |= more

            if reach(set()) != vset:
                continue
            below = {v: vset - {v} - reach({v}) for v in vset}
            bottom = [v for v in vset if below[v] and not any(below[u] for u in below[v])]
            need(bottom, "bottom parent")
            for p in bottom:
                children = below[p]
                need(all(out[u] <= children | {p} for u in children), "exit from group")
                need(reach(children) == vset-children, "outside tree")
                if p:
                    need(reach(children | {p}) == vset-children-{p}, "parent leaf")
            counts["rooted access graphs"] += 1


def test_single():
    # Lists of the X-neighbors of the unmatched-side vertices.
    for size in range(2, 6):
        sets = [v for k in range(2, size+1) for v in combinations(range(size), k)]
        for rows in combinations_with_replacement(sets, size+1):
            owner = max_match(rows)
            # Closure under changing the mate at any reached center.
            exposed = set(range(size+1))-set(owner.values())
            deficit = len(exposed)
            for unused in rows:
                cols = {x for i in exposed for x in rows[i]}
                need(cols <= owner.keys(), "augmenting path")
                exposed |= {owner[x] for x in cols}
            need(deficit and len(exposed) == len(cols)+deficit, "matching deficiency")
            counts["deficient set systems"] += 1
    for t in range(2, 64):
        # Each positive edge is from a degree-r contributor or a large one.
        for regular in range(t+3):
            need(Q(regular, 2*t) <= 1, "regular budget")
        for large in range(1, 4):
            for regular in range(4-large):
                for extra in range(4-large-regular):
                    # A large contributor of degree r+t-1+extra can spend at
                    # most 2+extra edges on X and the center can see at most 3-extra.
                    for xhits in range(2, 3+extra):
                        w = Q(large, xhits)+Q(regular, 2*t)
                        if w > 1:
                            need(large >= 2 and large+regular == 3 and not extra
                                 and xhits == 2, "positive center")
                            loss = Q(1, 2) - Q(1, 2*t)
                            need(large*loss >= w-1, "failed assignment budget")
                        counts["weighted center profiles"] += 1
        for f in range(16):
            r = f+t+2
            need((2*t+1+f)+(3+f) == 2*r, "shore degrees")
            need(f+t+2 > f+3 and t+2 > 3 and 2*t+1 > 3, "outer shortage")
            need(2+2*t-2 == 2*t and (3-1)+(2*t+1-1) == 2*(t+1), "pair slots")
            counts["outer fill counts"] += 1
    for r in range(3, 46):
        for bdeg in range(1, r):
            for contact in range(1, r):
                if (r-3)+contact+bdeg <= r-1:
                    need(contact == 1 and bdeg <= 1, "star exchange")
        for length in range(1, 30):
            n = 2*length
            g = graph(n, ((i, i+1) for i in range(n-1)))
            p, q = list(range(0, n, 2)), list(range(1, n, 2))
            proper(g, [q, p], 2)
            for i in range(1, n, 2):
                # Preceding segment after exporting its adjacent odd vertex.
                need(len([x for x in p if x < i]) == 1+len([x for x in q if x < i]),
                     "segment surplus")
            counts["path switches"] += 1


def test_ore_local():
    for r in range(3, 85):
        b = r-1
        for d in range(1, 2*b):
            k = 2*b+1-d
            for h in range(d+1):
                if d+h <= 2*b:
                    continue
                need(h >= k >= 2 and d >= b+1, "one-class budget")
                if d == b+1:
                    need(h+1 >= r, "forced clique")
                else:
                    need(d-1 > b and (k % 2 == 0 or h-1 >= 2), "new obstruction")
                counts["one-accessible overloads"] += 1
    for b in range(2, 19):
        # Remaining b class sizes of the neighborhood, counted up to permutation.
        def partitions(total, left, low):
            if left == 0:
                if total == 0:
                    yield ()
                return
            for i in range(low, total // left + 1):
                for tail in partitions(total-i, left-1, i):
                    yield (i,) + tail
        for d in range(b+1, 2*b):
            for sizes in partitions(d, b, 1):
                need(1 in sizes, "no unique neighbor")
                counts["solo displacement profiles"] += 1


def paths(n, minimum=(1, 0)):
    if not n:
        yield ()
    for m in range(minimum[0], n+1):
        for cyc in (0, 1):
            if (m, cyc) < minimum or (cyc and (m < 4 or m % 2)):
                continue
            for suffix in paths(n-m, (m, cyc)):
                yield ((m, cyc),) + suffix


def path_graph(parts, spare=0):
    edges = []
    i = 0
    for m, cyc in parts:
        edges.extend((j, j+1) for j in range(i, i+m-1))
        if cyc:
            edges.append((i, i+m-1))
        i += m
    return graph(i+spare, edges)


def test_pairs():
    for n in range(1, 13, 2):
        for parts in paths(n):
            g = path_graph(parts, 1)
            alive = set(range(n))
            c = n
            for v in alive:
                require_two(g, alive-{v})
            for a, b in combinations(range(n), 2):
                if b in g[a]:
                    continue
                for v in alive-{a, b}:
                    if len(g[v]) > 1:
                        continue
                    g[c].add(v)
                    g[v].add(c)
                    require_two(g, (alive-{a, b}) | {c})
                    g[c].remove(v)
                    g[v].remove(c)
                    counts["two solos and a leaf"] += 1
            for trio in combinations(range(n), 3):
                vset = set(trio)
                if any(g[v] & vset for v in trio):
                    continue
                g[c] = vset.copy()
                for v in trio:
                    g[v].add(c)
                need(any(balanced_two(g, (alive-vset) | {v, c}) for v in trio),
                     "no usable pair")
                for v in trio:
                    g[v].remove(c)
                g[c].clear()
                counts["three independent solos"] += 1
    for b in range(2, 10):
        for k in range(1, 8):
            # k stars together with a path of odd order and b isolated edges.
            star = [(4*i, 4*i+j) for i in range(k) for j in (1, 2, 3)]
            g = graph(4*k + 2*b+1, star+[(4*k+2*i, 4*k+2*i+1) for i in range(b)])
            ore(g, 2)
            for v in range(4*k):
                require_two(g, set(range(len(g)))-{v})
                counts["damaged star deletions"] += 1
    for ports in product(range(-1, 4), repeat=3):
        if ports[1] == ports[2] and ports[1] >= 0:
            continue
        require_sdr([set(range(3)) - {a} for a in ports])
        counts["triangle lifts"] += 1
    for length in range(4, 28):
        for cycle in (0, 1):
            if cycle and length % 2:
                continue
            g = path_graph(((length, cycle),))
            for i in range(1, length-2):
                keep = set(range(length)) - {i, i+1}
                u, v = i-1, i+2
                g[u].add(v)
                g[v].add(u)
                need(all(len(g[j] & keep) <= 2 for j in keep), "splice degree")
                if not length % 2:
                    require_two(g, keep)
                if not cycle or length != 4:
                    g[u].remove(v)
                    g[v].remove(u)
                counts["triangle splices"] += 1


def multigraph_profile(k, edges, half):
    # Vertices 0..k-1 represent degree-four centers. Every object of 'rows'
    # is a distinct isolated payer. Complete the incidence degrees with links.
    ordinary = len(edges)
    degree = Counter(x for e in edges for x in e)
    degree.update(half)
    if any(d > 4 for d in degree.values()):
        return
    skeleton = graph(k, edges)
    centers = set(range(k))
    if component(skeleton, 0, centers) != centers:
        return
    rows = list(edges) + [(x,) for x in half]
    links = [x for x in range(k) for unused in range(4-degree[x])]
    base = len(rows)
    rows.extend((x,) for x in links)
    ng = [(x, k+i) for i, row in enumerate(rows) for x in row]
    counts["connected multigraphs"] += 1
    if base > k:
        # Find a witness independently by subsets of centers and incidences.
        found = False
        for m in range(1, k+1):
            for chosen in combinations(range(k), m):
                use = set(chosen)
                available = [i for i in range(base) if set(rows[i]) <= use]
                for picks in combinations(available, m+1):
                    if sum(i >= ordinary for i in picks) > 2:
                        continue
                    d = Counter(x for j in picks for x in rows[j])
                    if not all(d[x] >= 2 for x in use):
                        continue
                    v = k+len(rows)
                    g = graph(v+1, ng)
                    alive = use | {k+i for i in range(len(rows)) if i not in picks}
                    if len(alive) % 2:
                        alive.add(v)
                    need(all(len(g[x] & alive) <= 2 for x in alive), "residual degree")
                    require_two(g, alive)
                    found = True
                    break
                if found:
                    break
            if found:
                break
        need(found, "no excess subgraph", k, edges, half)
        counts["excess witnesses"] += 1
        return
    if not half:
        need(Q(len(links), 2)+ordinary == 2*k, "component budget")
        return
    need(len(half) == 1 and ordinary == k-1 and len(links) == 2*k+1, "tree load")
    # Root the tree at the half-edge. Track links to the same outside center.
    root = half[0]
    route = {root: frozenset()}
    while len(route) != k:
        before = len(route)
        for i, (x, y) in enumerate(edges):
            if x in route and y not in route:
                route[y] = route[x] | {i}
            if y in route and x not in route:
                route[x] = route[y] | {i}
        need(len(route) > before, "tree disconnected")
    for number in (1, 2):
        for pick in combinations(range(len(links)), number):
            paths_used = set().union(*(route[links[i]] for i in pick))
            use = {root} | {x for i in paths_used for x in edges[i]}
            take = paths_used | {ordinary} | {base+i for i in pick}
            extra = k+len(rows)
            edges2 = ng + [(extra, k+base+i) for i in pick]
            if number == 2:
                use.add(extra)
            need(len(take) == len(use)+1, "tree transfer count")
            d = Counter(x for i in take for x in rows[i])
            need(all(d[x] >= 2 for x in use-{extra}), "tree contacts")
            # A possible third link may still be incident with the outside center.
            remaining = sorted(set(range(len(links))) - set(pick))
            if number == 2 and remaining:
                edges2.append((extra, k+base+remaining[0]))
            g = graph(extra+2, edges2)
            alive = use | {k+i for i in range(len(rows)) if i not in take}
            if len(alive) % 2:
                alive.add(extra+1)
            need(all(len(g[x] & alive) <= 2 for x in alive), "path residual")
            require_two(g, alive)
            counts["union of paths" if number == 2 else "path to a mark"] += 1


def test_multigraph():
    for k in range(1, 6):
        types = tuple(combinations(range(k), 2))
        # A connected component has a tree subgraph. Up to two extra incidences
        # suffice for a minimal violation, with multiplicities allowed.
        for m in range(k-1, k+2):
            for edges in combinations_with_replacement(types, m):
                for h in range(k+2-m):
                    for half in combinations_with_replacement(range(k), h):
                        multigraph_profile(k, edges, half)


def reserve(n, p, barset, export):
    need(n - len(set(barset)) >= p-1+export, "reserve exhausted")


def test_reserve():
    for n in range(3, 27):
        for p in range(2, n):
            for hits in range(4):
                if min(n-p+2, p+1) <= hits:
                    need(hits == 3, "missed core")
                    if max(n-p+2, p+1) <= hits:
                        need(n == 3 and p == 2, "three free vertices")
            for export in (0, 1):
                for nb in range(3-export):
                    for bars in combinations(range(n), nb):
                        reserve(n, p, bars, export)
                        counts["available reserve subsets"] += 1
    for s in range(2, 101):
        for p in range(2, s+1):
            for other in range(2, s+1):
                n = p+other-1
                cap_i = 4 if n == 3 else 0
                need(cap_i < 2*p+1, "reserve bound")
                for export in (0, 1):
                    need(s-p+1-export+p-1+export == s, "target size")
                    need(s-other+export+n-(p-1+export) == s, "other size")
                counts["demand identities"] += 1


def common_lift(b, ports):
    # -1 means an absent port. The moving vertex occurs at slots encoded by -2.
    palette = set(range(b+1))
    now = [palette - ({0, 1} if p == -2 else {p}) for p in ports]
    require_sdr(now)


def test_higher():
    # Fixed lists before and after changing a port. Ordinary colors can be
    # permuted, so a multiset of port data suffices.
    for b in range(3, 9):
        for ports in combinations_with_replacement(range(-2, b+1), b+1):
            if ports.count(-2) >= b:
                continue
            if any(all(p == -2 or p == a for p in ports) for a in (0, 1)):
                continue
            if len(set(ports)) == 1 and ports[0] >= 0:
                continue
            common_lift(b, ports)
            counts["common clique lifts"] += 1
    for b in range(2, 81):
        for j in range(1, b+1, 2):
            # An incoming low vertex is on the large shore of the component.
            need(2*b-j >= 3 and 2*b-j-1 >= 2, "cleaning trial count")
            need((2*b-j-1)+j == 2*b-1, "damaged piece size")
            counts["biclique branches"] += 1
        for nodes in range(1, 129):
            need(3 + 2*(nodes-1) > 1+2*(nodes-1), "arrival capacity")
            counts["arrival gaps"] += 1
        for eps in range(-b, 1):
            for internal in range(b+eps+1):
                # Recorded neighbor saw two centers and >= b-1 payers.
                if internal >= b-1 and internal+2 <= b+1+eps:
                    need(eps == 0 and internal-(b-1)+1 <= 1, "recorded degree")
                if internal+2 <= b+1+eps:
                    need(internal+1 <= b+eps, "remaining nonsolo")
                counts["record and splice degrees"] += 1
        for d in range(b+1, 2*b):
            for h in range(d+1):
                if d+h > 2*b:
                    need(h >= 2 and (d != b+1 or h >= b), "effective solos")
                counts["higher center bounds"] += 1
            for eps_c in range(d-b-1, b):
                # Project the edge bound onto an old neighbor gaining a
                # contact with c. Its signed allowance never exceeds b-eps_c.
                need(d-2+b-eps_c <= 2*b-1, "slack at insertion")
                counts["inserted center degrees"] += 1
        for k in range(1, 40):
            for e in (k-1, k):
                need(2*e + (2*b*k-2*e) == 2*b*k, "tree incidence identity")
            for dy in (1, 2):
                dc = 2*b-2
                need(dc+dy <= 2*b and (dc+dy < 2*b or dc % 2 == dy % 2 == 0),
                     "even extremum")
            counts["general component counts"] += 1
        for a in range(2, 81):
            r = a+b
            for missed in range(1, a):
                # The signed bound at a movable center after removing exceptional components.
                for degree in (2*b+1, 2*b+missed):
                    dx = degree+a-1-missed
                    need(dx+a+1 <= 2*r, "positive mark")
                    need(degree-2*b == missed+dx-r-b+1, "signed charge")
                    if missed == 1:
                        need(dx == r+b-1 and 2*r-dx == a+1, "unique target")
                    counts["terminal arithmetic"] += 1
        for p in range(2, 40):
            need(b*p+1 > 2*b, "exceptional reserve")
            counts["higher reserve deficits"] += 1


def test_bipartite_witness():
    # Check the orientation which maximizes access on both odd shores.
    for b in range(2, 20):
        for a in range(b+1, 25):
            r = a+b
            d = 2*b+1
            eps = d-r
            need(2*(d-2*b) == 2*(a-1+eps-b+1) == 2, "sharp charge")
            need(min(b, a-1) == b, "max access on odd shores")
            counts["sharp terminal examples"] += 1


def one_class_paths():
    # r-2 contacts outside the L,X pair are forced at all L vertices
    # and at each immovable X vertex. Enumerate nonempty rows up to permutation.
    for s in range(2, 5):
        choices = [frozenset(row) for k in range(1, s+1) for row in combinations(range(s), k)]
        left = set(range(s, 2*s+1))
        right = set(range(s))
        for rows in combinations_with_replacement(choices, s+1):
            if len(rows[0]) > 1:
                continue
            g = graph(2*s+1, ((s+j, x) for j, row in enumerate(rows) for x in row))
            movable = {x for x in right if len(g[x]) > 2
                       or any(len(g[x])+len(g[y]) > 4 for y in g[x])}
            # Mark extra movable vertices one at a time. The test looks
            # for an actual export and a subsequent union of swapped vertices.
            for z in right:
                marks = movable | {z}
                bad = False
                for y in left:
                    if len(g[y]) != 1:
                        continue
                    comp = component(g, y, left | right)
                    if (len(comp & left) != len(comp & right) or comp & marks
                            or any(len(g[v]) > 2 for v in comp)):
                        bad = True
                        break
                if bad:
                    finished = False
                    for x in marks:
                        active = (left | right)-{x}
                        for y in left:
                            comp = component(g, y, active)
                            if len(comp & left) == 1+len(comp & right):
                                newleft = (left-comp) | (right & comp)
                                newright = active-newleft
                                need(len(newleft) == len(newright) == s and
                                     all(not (g[v] & side) for side in (newleft, newright)
                                         for v in side), "path export")
                                finished = True
                                break
                        if finished:
                            break
                    need(finished, "no path repair")
                    counts["path export witnesses"] += 1
                else:
                    counts["balanced path profiles"] += 1


def example_test():
    for b in range(2, 14):
        for a in range(3, b+2):
            r = a+b
            x = list(range(2*a-1))
            y = list(range(len(x), 2*r))
            u = list(range(2*r, 2*r+a))
            v = list(range(2*r+a, 3*r))
            edges = [(i, j) for i in x for j in y if (i, j) != (x[0], y[0])]
            edges += list(combinations(u, 2)) + list(product(u, v)) + [(u[0], y[0])]
            g = graph(3*r, edges)
            ore(g, r)
            need(not excluded(g, r), "unexpected exception")
            near = [[x[0], u[0]]] + [p+[z] for p, z in zip(paired(x[1:]), u[1:])]
            near += [y[:3]+[v[0]]] + [p+[z] for p, z in zip(paired(y[3:]), v[1:])]
            proper(g, near, r, equal=False)
            need(len(near) == r and sorted(map(len, near)) == [2]+[3]*(r-2)+[4],
                 "near sizes")
            block = set(y+v)
            need(all(g[z] & set(c) for z in block for c in near[:a]), "extra access")
            for i in range(1, a):
                marked = [z for z in near[i] if
                          any(j != i and not (g[z] & set(c)) for j, c in enumerate(near[:a]))]
                need(len(marked) == 2 and sum(len(g[z] & block)-2*b for z in marked) == 2,
                     "local equality")
            pairs = [[x[0], y[0]]] + paired(x[1:]) + paired(y[1:])
            proper(g, [p+[z] for p, z in zip(pairs, v+u)], r)
            counts["repairable equality examples"] += 1


def effect(b, k, d, runs, modified=False):
    if b == 2:
        ell, den = 3, 3*k+4
    else:
        ell, den = b+2, (b-1)*(2*k+b)

    def step(j):
        if modified:
            need((b, k) == (2, 3), "wrong cost change")
            return Q(0) if j < 4 else Q(1, 8) if j == 4 else Q(1, 5)
        return Q(max(0, j-ell), den)

    down, up = step(d), step(d+1)
    need(0 <= down <= up and (d > b+1 or down == 0), "convex increments")
    return runs*d*down-b*(2*b+k-d)*up


def check_deficit(b, k, d, runs, modified):
    delta = effect(b, k, d, runs, modified) - (d-2*b)
    need(delta > -1, "loss of one unit", (b, k, d, runs, delta))
    return delta


def test_cost():
    for b in range(2, 43):
        for k in range(2, 25):
            ell = 3 if b == 2 else b+2
            den = 3*k+4 if b == 2 else (b-1)*(2*k+b)
            for d in range(2*b+k+1):
                u = d-2*b
                value = effect(b, k, d, k)
                polynomial = (den*u + (k+b)*u*u
                              + (0 if b == 2 else b*k*(b-3)))
                need(den*value == (polynomial if d >= ell else 0),
                     "cost identity")
                need(value >= u and (u <= 0 or value > u), "insufficient payment")
                counts["convex cost identities"] += 1
                if b == 2 and k == 3:
                    need(effect(b, k, d, 3, True) >= u, "modified full cost")
                if d <= 2*b+1 and k in (2, 3):
                    mod = b == 2 and k == 3
                    delta = check_deficit(b, k, d, k-1, mod)
                    if mod:
                        need(delta >= -Q(1, 5), "modified lost run")
                    if b >= 3 and d >= ell:
                        expected = ((2-3*b)*u + (b+k-1)*u*u
                                    + (-2*b if k == 2 else b*(b-5)))
                        need(den*delta == expected, "deficit identity")
                    counts["deficit cost identities"] += 1
    for b in range(2, 61):
        for a in range(2, 65):
            for h in range(1, a):
                # In all three uses k = degree of x - 2b + h - a + 2.
                for t in range(4):
                    k = min(h-t+1, 5)
                    if k < 2:
                        continue
                    dx = k+2*b-h+a-2
                    dv = 2*(a+b)-dx
                    need(h-(dv-a-1-t) == k-1+t, "helper identity")
                    need((k-1+t)*(1+(t == 0)) >= k, "request multiplicity")
                    counts["helper lower bounds"] += 1
            for j in range(1, a):
                high = 2*b+a-j
                need(high+a+j == 2*(a+b), "failed path degree")
                if j < a-1:
                    need(high > 2*b+1, "two witness levels")
                counts["blocked exit degrees"] += 1


def reached_exits(out, live):
    # A bit mask of names with a path to a surviving exit.
    while True:
        first = live
        for i, row in enumerate(out):
            if row & live:
                live |= 1 << i
        if first == live:
            return live


def require_paths(out, live):
    need(reached_exits(out, live) == (1 << len(out))-1, "blocked exit")


def check_exit_mask(out, live, claimed):
    # Search forward from each source independently of the reverse closure.
    exact = 0
    for source in range(len(out)):
        seen = {source}
        stack = [source]
        while stack:
            v = stack.pop()
            if live & (1 << v):
                exact |= 1 << source
                break
            for w in range(len(out)):
                if out[v] & (1 << w) and w not in seen:
                    seen.add(w)
                    stack.append(w)
    need(claimed == exact, "exit mask", out, live, claimed, exact)


def test_access_changes():
    # All directed internal graphs on at most four group classes and all
    # surviving sets of direct exits. The small helper is outside the mask.
    for g in range(1, 5):
        full = (1 << g)-1
        choices = [[row for row in range(full+1) if not (row >> v & 1)]
                   for v in range(g)]
        for out in product(*choices):
            for live in range(full+1):
                reached = reached_exits(out, live)
                check_exit_mask(out, live, reached)
                failed = full ^ reached
                need(not (live & failed), "unexpected surviving donor")
                for i, row in enumerate(out):
                    if failed >> i & 1:
                        need(not (row & reached), "not a closed failure")
                if failed:
                    counts["closed failed groups"] += 1
                    continue
                counts["surviving exit patterns"] += 1
    for d in range(1, 201):
        for j in range(1, d+1):
            k = d+3-j
            supplied = 2*(k-2)
            need(supplied >= k or (j == d and k == 3 and supplied == 2),
                 "bottom group deficit")
            counts["bottom group losses"] += 1


def test_replay():
    # One prescribed edge in an odd cycle through a helper insertion.
    # Exchange one end at the target. If the insertion misses the center
    # and the cycle has length > 3, it can stay solo. An additional port
    # at the center can join only a piece outside the cycle.
    for n in range(3, 26, 2):
        cycle = [(i, (i+1) % n) for i in range(n)]
        for u in range(1, n-1):
            pair = {u, u+1}
            g = graph(n+1, cycle+[(x, n) for x in pair])
            ends = pair-g[0]
            need(bool(ends) == (n > 3), "triangle stop criterion")
            entrant = min(ends or pair)
            active = set(range(n+1)) - {entrant}
            need(max(len(g[x] & active) for x in active) <= 2, "bad cycle opening")
            need(sum(len(g[x] & active) for x in active) == 2*(n-1),
                 "cycle opening edge count")
            need(component(g, 0, active) == active, "broken cycle disconnected")
            counts["cycle pair openings"] += 1
        # Either end of the old path may depart. The new insertion sees
        # that end and its mate, but cannot repair the degree at 0.
        for departing, mate in ((1, 2), (n-1, n-2)):
            g = graph(n+1, cycle+[(n, departing), (n, mate)])
            left = set(range(n+1)) - {departing}
            need(component(g, n, left) == left and len(g[0] & left) == 1,
                 "attaching to damaged cycle")
            counts["triangle mate orientations"] += 1
        for nport in range(2, n):
            g = graph(n+1, cycle+[(n, nport)])
            left = set(range(n+1)) - {1}
            need(0 in component(g, n, left) and len(g[0] & left) == 1,
                 "attaching to damaged cycle")
            counts["damaged cycle attachments"] += 1
    # Reversal of an initial helper exchange at an odd cycle. A continuation
    # starts at end 1. Only the far end may have an extra edge to the root.
    for n in range(3, 56, 2):
        for extra in (0, 1):
            root = n
            fresh = list(range(1, n))
            base = [(i, i+1) for i in range(1, n-1)]
            if extra:
                base.append((root, n-1))
            g = graph(n+1, base)
            recovered = [1]
            while True:
                nxt = g[recovered[-1]] - set(recovered) - {root}
                if not nxt:
                    break
                need(len(nxt) == 1, "ambiguous reversal")
                recovered.append(next(iter(nxt)))
            need(recovered == fresh, "recovery lost vertex")
            counts["recovered hard paths"] += 1


def test_final_reserve():
    for a in range(2, 9):
        n = 2*a-1
        for size in range(a+1):
            for bars in combinations(range(n), size):
                reserve(n, 2, bars, 0)
                if size <= a-1:
                    reserve(n, 2, bars, 1)
                counts["single entrant bar sets"] += 1
        for size in range(n):
            for bars in combinations(range(n), size):
                # Any union of two sets of size at most a-1.
                reserve(n, 2, bars, 0)
                counts["pair entrant bar unions"] += 1
    for b in range(2, 121):
        for q in range(2, 131):
            lower = b*q+1-b*(q-2)
            need(lower == 2*b+1, "last shore count")
            counts["last shore counts"] += 1
        for a in range(2, 151):
            if 2*b+1 <= a+b:
                need(b+1 <= a, "added bar degree")
            need(2*a-1 + 2*b+1 == 2*(a+b), "saturated shores")
            counts["reserve edge signs"] += 1


# Coefficient comparison in Z[B,K,u], with b = 3+B and k = 2+K.
class Poly(dict):
    def __add__(self, other):
        out = Poly(self)
        for key, value in polynomial(other).items():
            out[key] = out.get(key, 0) + value
            if not out[key]:
                del out[key]
        return out

    __radd__ = __add__

    def __neg__(self):
        return Poly({e: -c for e, c in self.items()})

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        out = Poly()
        for a, c in self.items():
            for b, d in polynomial(other).items():
                e = tuple(x + y for x, y in zip(a, b))
                out = out + Poly({e: c * d})
        return out

    __rmul__ = __mul__


def polynomial(x):
    if isinstance(x, Poly):
        return x
    return Poly({(0, 0, 0): x}) if x else Poly()


def convex_certificate(offset=3):
    b = Poly({(1, 0, 0): 1}) + 3
    k = Poly({(0, 1, 0): 1}) + 2
    u = Poly({(0, 0, 1): 1})
    d = 2 * b + u
    difference = k * d * (d - b - 2) - b * (2 * b + k - d) * (d - b - 1)
    const = b * k * (b - offset)
    linear = (b - 1) * (2 * k + b)
    square = k + b
    need(difference == const + linear * u + square * u * u, "convex coefficient")
    for p in (const, linear, square):
        need(all(e[2] == 0 and x > 0 for e, x in p.items()), "sign")
    need(linear.get((0, 0, 0), 0) == 14, "strict linear term")
    need(square.get((0, 0, 0), 0) == 5, "positive quadratic term")
    need(all(e[0] > 0 for e in const), "boundary b=3")


def coefficient_tests():
    convex_certificate()
    k = Poly({(0, 1, 0): 1})
    u = Poly({(0, 0, 1): 1})
    b = Poly({(1, 0, 0): 1})
    need(k*(4+u)*(1+u)-2*(k-u)*(2+u) == (3*k+4)*u+(k+2)*u*u,
         "two-color coefficient")
    need(2*(2*b+u)*(b-2+u)-b*(3-u)*(b-1+u)-(b-1)*(6+b)*u ==
         b*(b-5)+(2-3*b)*u+(b+2)*u*u, "three-request loss")
    need((2*b+u)*(b-2+u)-b*(2-u)*(b-1+u)-(b-1)*(4+b)*u ==
         -2*b+(2-3*b)*u+(1+b)*u*u, "two-request loss")
    counts["symbolic polynomial identities"] += 4


def balanced_search(g, r):
    # Exhaust all assignments up to color symmetry with exact floor/ceiling quotas.
    n = len(g)
    order = sorted(range(n), key=lambda i: (-len(g[i]), i))
    lo, rem = divmod(n, r)
    slots = [lo+int(i < rem) for i in range(r)]
    masks = [sum(1 << v for v in row) for row in g]
    unavailable = [0] * r
    future = [sum(1 << v for v in order[j:]) for j in range(n+1)]
    colors = [-1]*n

    def room(available, demand):
        if demand <= 1:
            return not demand or bool(available)
        # Cover the allowed graph greedily by cliques. A class uses
        # at most one vertex of each such clique.
        while available and demand:
            cand = available
            while cand:
                bit = cand & -cand
                available ^= bit
                cand &= masks[bit.bit_length()-1]
            demand -= 1
        return not demand

    def place(j):
        if j == n:
            return True
        x = order[j]
        banned = {colors[y] for y in g[x]}
        tried = set()
        for i in range(r):
            if not slots[i] or i in banned:
                continue
            # Equal remaining quotas and forbidden future sets are interchangeable.
            signature = (slots[i], unavailable[i] & future[j])
            if signature in tried:
                continue
            tried.add(signature)
            old_mask = unavailable[i]
            unavailable[i] |= masks[x]
            colors[x] = i
            slots[i] -= 1
            enough = all(room(future[j+1] & ~unavailable[t], slots[t])
                         for t in range(r))
            if enough and place(j+1):
                return True
            slots[i] += 1
            unavailable[i] = old_mask
            colors[x] = -1
        return False

    if not place(0):
        return False
    proper(g, [[j for j, c in enumerate(colors) if i == c] for i in range(r)], r)
    return True


def local_candidates():
    for r in range(3, 9):
        clique = list(combinations(range(r), 2))
        forbidden = graph(r+1, combinations(range(r+1), 2))
        ore(forbidden, r)
        need(excluded(forbidden, r) and not balanced_search(forbidden, r), "clique")
        for m in range(1, 2*r):
            g = biclique(r, m)
            ore(g, r)
            need(perfect_pairs(g, set(range(2*r))) == (m % 2 == 0), "pair obstruction")
            need(balanced_search(g, r) == (m % 2 == 0), "biclique search")
            for isolates in (1, 2):
                need(balanced_search(biclique(r, m, isolates), r), "parity repair")
            counts["biclique optimizer trials"] += 3
        for deg in range(r+1, 2*r):
            for contacts in range(1, r+1):
                edges = clique+[(r, i) for i in range(contacts)]
                edges += [(r, r+i+1) for i in range(deg-contacts)]
                g = graph(r+1+deg-contacts, edges)
                reject_candidate = any(len(g[x])+len(g[y]) > 2*r for x, y in edges)
                need(reject_candidate, "large vertex touching clique")
                counts["large-to-clique rejections"] += 1
            # Distance two through a subdivided edge is allowed except at the top.
            for padding in range(3):
                edges = clique+[(0, r), (r, r+1)]
                edges += [(r+1, r+2+i) for i in range(deg-1)]
                g = graph(r+deg+1+padding, edges)
                if deg == 2*r-1:
                    need(len(g[r])+len(g[r+1]) > 2*r, "subdivision barrier")
                else:
                    ore(g, r)
                    need(not excluded(g, r) and balanced_search(g, r), "subdivision")
                    counts["near-clique colorings"] += 1
        # A family of disconnected and connected examples with an extra large vertex.
        for j in range(1, r+1):
            g = graph(2*r+j, [(0, i) for i in range(1, 2*r-1)]
                      + [(1, 2*r-1)] + [(i-1, i) for i in range(2*r, 2*r+j)])
            ore(g, r)
            need(not excluded(g, r) and balanced_search(g, r), "star with tail")
            counts["star tails"] += 1


def decode_chain(g, b, original, helpers, target_degree, last):
    """Recover a history from the original incidences and the last ordered edge."""
    backward = []
    used = set()
    u, z = last
    while True:
        need(u in original and z in helpers-used and z in g[u], "invalid last edge")
        backward.append((u, z))
        used.add(z)
        if target_degree[u] >= 2:
            return backward[::-1]
        need(target_degree[u] == 1, "missing target")
        prior = (g[u] & helpers) - {z}
        need(len(prior) == 1, "predecessor ambiguity")
        p = next(iter(prior))
        if b >= 3:
            inside = (g[u] & original) | {u}
            need(len(inside) == b and inside <= g[p], "clique contacts")
        else:
            path = {u}
            here = u
            while True:
                choices = {v for v in (g[here] & original)-path if target_degree[v] == 1}
                if not choices:
                    break
                need(len(choices) == 1, "ambiguous continuation")
                here = next(iter(choices))
                path.add(here)
            inside = {u, here}
            need(len(inside) == 2 and inside <= g[p], "closing vertices")
        entering = (g[p] & original)-inside
        need(len(entering) == 1, "previous departure")
        u, z = next(iter(entering)), p


def check_chain(g, b, original, helpers, target_degree, history):
    payer, helper = original.copy(), helpers.copy()
    root = history[0][0]
    used = set()
    for j, (u, p) in enumerate(history):
        need(u in payer and g[u] & helper == {p}, "helper solo")
        payer.remove(u)
        payer.add(p)
        helper.remove(p)
        helper.add(u)
        if j+1 < len(history):
            part = component(g, p, payer)
            nxt = history[j+1][0]
            need(nxt in part & g[p] and root not in g[nxt], "ineligible departure")
            need(all(len(g[x] & payer) == b for x in part), "saturation")
            piece = component(g, nxt, original-{root})
            need(part == piece | {p} and not used & piece, "fresh hard component")
            used.update(piece)
    decoded = decode_chain(g, b, original, helpers, target_degree, history[-1])
    need(decoded == history, "reverse reconstruction", history, decoded)
    return payer


def shared_recipient():
    # The two possible departures after the first exchange see the same
    # unused helper vertex. Their ordered last edges distinguish the histories.
    g = graph(5, [(0, 3), (1, 2), (1, 3), (2, 3), (1, 4), (2, 4)])
    for u in (1, 2):
        payer = check_chain(g, 2, {0, 1, 2}, {3, 4}, [2, 1, 1], [(0, 3), (u, 4)])
        need(sorted(len(g[v] & payer) for v in payer) == [1, 1, 2], "ordinary path")
        counts["shared recipient histories"] += 1


def chain_trials():
    # A root, a sequence of clique pieces or even paths and an endpoint.
    # Simulate the swaps and reconstruct the preceding edges in reverse.
    for b in range(2, 8):
        lengths = [2, 4, 6, 8] if b == 2 else [b]
        for n in range(1, 5):
            for word in product(lengths, repeat=n):
                for extra in (0, 1):
                    for where in range(n if extra else 1):
                        pieces = []
                        m = 1
                        for size in word:
                            pieces.append(list(range(m, m+size)))
                            m += size
                        original = set(range(m))
                        helpers = set(range(m, m+n+1))
                        edges = [(0, m)]
                        for j, path in enumerate(pieces):
                            if b == 2:
                                edges += list(zip(path, path[1:]))
                                edges += [(m+j, path[i]) for i in (0, -1)]
                            else:
                                edges += list(combinations(path, 2))
                                edges += [(m+j, v) for v in path]
                            edges += [(path[0], m+j+1)]
                        if extra:
                            edges.append((0, pieces[where][-1]))
                        g = graph(m+n+1, edges)
                        target_degree = {v: 1 for v in original}
                        target_degree[0] = 2
                        history = [(0, m)] + [(path[0], m+j+1)
                                              for j, path in enumerate(pieces)]
                        check_chain(g, b, original, helpers, target_degree, history)
                        counts["decoded hard chains"] += 1


def odd_classes(r, m):
    left, right = list(range(m)), list(range(m, 2*r))
    if len(right) < 3:
        left, right = right, left
    return [left[:1], right[:3]] + paired(left[1:]) + paired(right[3:])


def mixed_shores():
    # Use different, independently chosen odd splits in the two components.
    for r in range(3, 17):
        for i, j in combinations(range(1, r+1, 2), 2):
            g = biclique(r, i) + [{x+2*r for x in row} for row in biclique(r, j)]
            a = odd_classes(r, i)
            b = odd_classes(r, j)
            b[0], b[1] = b[1], b[0]
            ore(g, r)
            proper(g, [x + [v+2*r for v in y] for x, y in zip(a, b)], r)
            counts["mixed odd biclique pairs"] += 1


def shorten(g, x, y):
    need(y in g[x], "lost prescribed edge")
    px, py = g[x] - {y}, g[y] - {x}
    need(len(px) <= 1 and len(py) <= 1, "excess ports")
    for z in px:
        g[z].remove(x)
    for z in py:
        g[z].remove(y)
    g[x].clear()
    g[y].clear()
    if px and py:
        u, v = next(iter(px)), next(iter(py))
        need(u != v, "coincident ports")
        g[u].add(v)
        g[v].add(u)


def check_deleted(g, x, y):
    need(not g[x] and not g[y], "undeleted pair", x, y)
    need(all(x not in row and y not in row for row in g), "dangling pair", x, y)


def orders(path, cycle=False):
    # A two-vertex remainder has just one edge even on a shortened cycle.
    if not path:
        yield ()
        return
    for i in range(len(path)-1):
        for rest in orders(path[:i] + path[i+2:], cycle):
            yield ((path[i], path[i+1]),) + rest
    if cycle and len(path) > 2:
        for rest in orders(path[1:-1], True):
            yield ((path[-1], path[0]),) + rest


def replay_orders():
    for n in range(2, 13, 2):
        edges = [(i, i+1) for i in range(n-1)]
        tail = [(x+3, y+3) for x, y in edges]
        for seq in orders(tuple(range(n))):
            g = graph(n, edges)
            for x, y in seq:
                shorten(g, x, y)
            need(not any(g), "residual path edge")
            counts["prescribed path orders"] += 1
            # Replace the pendant end 0 by n+3 and omit the root 2.
            for attach in (0, 1):
                h = graph(n+5, [(n+3, 1)] + ([(1, n+4)] if attach else []) + tail)
                old = graph(n+3, [(0, 1), (1, 2), (2, 3)] + tail)
                for j, (x, y) in enumerate(seq):
                    if j == len(seq) // 2:
                        shorten(old, 0, 1)
                        need(h[n+3] == {1} and h[1] == ({n+3, n+4} if attach else {n+3}),
                             "missing substituted pair")
                        shorten(h, n+3, 1)
                        check_deleted(h, n+3, 1)
                        need(not h[n+4], "retained attachment")
                    shorten(old, x+3, y+3)
                    shorten(h, x+3, y+3)
                    for t in range(3, n+3):
                        need(old[t]-{2} == h[t], "shortening changed retained path")
                need(not any(h) and not any(old), "residual replay edge")
                counts["pendant substitutions"] += 1


def double_replays():
    # Two prescribed triangles, then an ordinary insertion z. Interleave the
    # two changed pairs with all deletions on a disjoint path or even cycle.
    for n in range(2, 9, 2):
        tail = tuple(range(5, 5+n))
        p, q, z = n+5, n+6, n+7
        original = set(range(p))
        for cycle in (False, True):
            if cycle and n == 2:
                continue
            base = list(zip(tail, tail[1:]))
            if cycle:
                base.append((tail[-1], tail[0]))
            for (x, y), (u, w) in product(((1, 2), (2, 1)), ((3, 4), (4, 3))):
                pairs = [(p, y), (q, w)]
                edges = base + [(0, p), (x, y), (u, w), (p, x), (p, y),
                                (x, q), (q, u), (q, w), (u, z)]
                # Only the original multiplicities at the target enter recovery.
                degree = {i: 1 for i in original}
                degree[0] = 3
                for port in ([None, y, w] if cycle else [None, y, w, tail[0]]):
                    g = graph(z+1, edges + ([] if port is None else [(z, port)]))
                    payer = check_chain(g, 2, original, {p, q, z}, degree,
                                        [(0, p), (x, q), (u, z)])
                    final = [row & payer if v in payer else set() for v, row in enumerate(g)]
                    need(payer == {p, y, q, w, z} | set(tail), "double exchange")
                    counts["double substitution histories"] += 1
                    for order in orders(tail, cycle):
                        for i, j in permutations(range(len(order)+2), 2):
                            h = [row.copy() for row in final]
                            choices = iter(order)
                            active = payer.copy()
                            for step in range(len(order)+2):
                                if step in (i, j):
                                    a, b = pairs[int(step == j)]
                                    need(h[a] == {b} and a in h[b], "missing substituted pair")
                                else:
                                    a, b = next(choices)
                                    if b not in g[a]:
                                        counts["shortened edges replayed"] += 1
                                need({a, b} <= active, "repeated deletion")
                                shorten(h, a, b)
                                active -= {a, b}
                                check_deleted(h, a, b)
                                # An independent description of the entire residual
                                # graph follows the original order of the survivors.
                                left = [v for v in tail if v in active]
                                expected = list(zip(left, left[1:]))
                                if cycle and len(left) > 2:
                                    expected.append((left[-1], left[0]))
                                expected.extend((l, r) for l, r in pairs if l in active)
                                if port == tail[0] and left:
                                    expected.append((z, left[0]))
                                elif port in (y, w) and port in active:
                                    expected.append((z, port))
                                need(h == graph(z+1, expected), "incorrect replay prefix")
                            need(active == {z} and not any(h), "double replay remainder")
                            counts["double substitution orders"] += 1


def run_controls():
    reject("Ore", ore, biclique(4, 1), 3)
    reject("Ore", ore, graph(7, [(0, i) for i in range(1, 7)]), 3)
    reject("loss of one unit", check_deficit, 3, 3, 6, 0, False)
    reject("exit mask", check_exit_mask, (0, 0), 0, 1)
    need(reached_exits((0, 0), 0) == 0, "false reachable name")
    reject("palette size", proper, biclique(3, 3), [[v] for v in range(6)], 3)
    reject("coverage", proper, graph(4), [[0, 1], [2]], 2, True, 0)
    reject("improper", proper, graph(4), [[0, 1], [1]], 2, True, 3)
    reject("undeleted pair", check_deleted, graph(3, [(0, 1), (1, 2)]), 0, 1)
    reject("dangling pair", check_deleted, [set(), set(), {1}], 0, 1)
    reject("odd shore", paired, [0, 1, 2])
    reject("improper", proper, graph(4, [(0, 1)]), [[0, 1], [2, 3]], 2)
    reject("unequal", proper, graph(4), [[0, 1, 2], [3]], 2)
    reject("no representatives", require_sdr, [{0, 2}, {0, 2}, {0, 2}])
    reject("no representatives", require_sdr, [{0, 1}, {0, 1}, {0, 1}, {2, 3}])
    reject("no equal bipartition", require_two, biclique(2, 1), set(range(4)))
    reject("no equal bipartition", require_two,
           graph(4, [(0, 1), (1, 2), (2, 0)]), set(range(4)))
    reject("reserve exhausted", reserve, 3, 2, [0, 1], 1)
    reject("reserve exhausted", reserve, 3, 2, [0, 1, 2], 0)
    reject("no representatives", common_lift, 3, (-2,-2,-2,2))
    reject("blocked exit", require_paths, (2, 1, 1), 4)
    reject("loss of one unit", check_deficit, 2, 2, 5, 0, False)
    reject("loss of one unit", check_deficit, 3, 3, 7, 0, False)
    reject("wrong cost change", effect, 3, 3, 6, 3, True)
    reject("convex coefficient", convex_certificate, 4)
    reject("lost prescribed edge", shorten, graph(3, [(0, 2)]), 0, 1)
    reject("coincident ports", shorten, graph(3, [(0, 1), (0, 2), (1, 2)]), 0, 1)
    reject("excess ports", shorten, graph(4, [(0, 1), (0, 2), (0, 3)]), 0, 1)
    reject("coverage", proper, graph(4), [[0, 1], [2]], 2)
    need(len(rejected) == 28, "control count")


def check_totals():
    # Catch a skipped family or a truncated loop even if every case visited passed.
    expected = {
        "six-vertex Ore graphs": 13349, "six-vertex obstructions": 46,
        "complete bipartite examples": 896, "biclique vertex repairs": 924,
        "convex cost identities": 54694, "deficit cost identities": 3772,
        "symbolic polynomial identities": 4,
        "surviving exit patterns": 46905, "closed failed groups": 19161,
        "decoded hard chains": 1662, "shared recipient histories": 2,
        "triangle mate orientations": 24, "prescribed path orders": 11464,
        "pendant substitutions": 22928, "double substitution histories": 100,
        "double substitution orders": 131328, "shortened edges replayed": 120032,
    }
    for key, total in expected.items():
        need(counts[key] == total, "unexpected coverage", key, counts[key], total)


def main():
    audit = source_check()
    run_controls()
    coefficient_tests()
    test_shores()
    local_candidates()
    mixed_shores()
    chain_trials()
    shared_recipient()
    replay_orders()
    double_replays()
    test_replay()
    test_cost()
    test_access_changes()
    test_final_reserve()
    example_test()
    one_class_paths()
    test_higher()
    test_bipartite_witness()
    test_small()
    test_merges()
    test_access()
    test_single()
    test_ore_local()
    test_pairs()
    test_multigraph()
    test_reserve()
    check_totals()
    print("AST", audit)
    for k in sorted(counts):
        print(k, counts[k])
    print("semantic negatives rejected", len(rejected))
    print("PASS")


if __name__ == "__main__":
    main()

