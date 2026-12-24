"""
HDBSCAN* cài đặt từ đầu theo bài báo của Campello, Moulavi, Zimek, Sander
("Hierarchical Density Estimates for Data Clustering, Visualization, and Outlier Detection").

Chỉ dùng thư viện chuẩn (math, collections). Không dùng NumPy, SciPy hay gói hdbscan.
Mọi kết quả trung gian đều được trả về để lập báo cáo.

Quy ước đánh số cụm: id nội bộ bắt đầu từ 0 (gốc = 0). Khi hiển thị dùng tên C{id+1}
(gốc là C1), cho khớp với bản tính tay.
"""
import math
from collections import defaultdict

EPS_FLOOR = 1e-12  # tránh chia cho 0 khi có điểm trùng nhau (ε = 0)


def cname(cid):
    return f"C{cid + 1}"


# ------------------------------------------------------------------ Bước 1-2
def euclid(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def manhattan(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def chebyshev(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def distance_matrix(X, dist=euclid):
    """Ma trận khoảng cách (đối xứng, đường chéo = 0)."""
    n = len(X)
    D = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            D[i][j] = D[j][i] = dist(X[i], X[j])
    return D


def core_distances(D, mpts):
    """d_core(p) = khoảng cách tới láng giềng thứ mpts, TÍNH CẢ CHÍNH p,
    tức là láng giềng thứ (mpts-1) khác p. Trả về (core, knn) với knn[i] là danh sách
    (khoảng cách, chỉ số) sắp xếp tăng dần."""
    n = len(D)
    core, knn = [], []
    for i in range(n):
        order = sorted((D[i][j], j) for j in range(n) if j != i)
        core.append(order[mpts - 2][0])
        knn.append(order)
    return core, knn


def mutual_reachability_matrix(D, core):
    """d_mreach(p,q) = max{d_core(p), d_core(q), d(p,q)}. Đường chéo để 0
    (bài báo thêm self-edge trọng số d_core(p) cho từng đỉnh, ở đây xử lý ngầm)."""
    n = len(D)
    M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            M[i][j] = M[j][i] = max(core[i], core[j], D[i][j])
    return M


# ------------------------------------------------------------------ Bước 4: Kruskal
def kruskal_mst(M):
    """MST bằng Kruskal + Union-Find. Trả về (edges, log, tổng_số_cạnh_ứng_viên).
    edges: n-1 cạnh (u, v, w). log: quyết định cho từng cạnh được xét."""
    n = len(M)
    cand = sorted((M[i][j], i, j) for i in range(n) for j in range(i + 1, n))
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    edges, log = [], []
    for rank, (w, i, j) in enumerate(cand, 1):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
            edges.append((i, j, w))
            log.append(dict(rank=rank, u=i, v=j, w=w, decision="Chọn",
                            reason="nối hai thành phần khác nhau"))
        else:
            log.append(dict(rank=rank, u=i, v=j, w=w, decision="Loại",
                            reason="tạo chu trình (hai đầu đã cùng thành phần)"))
        if len(edges) == n - 1:
            break
    return edges, log, len(cand)


# ------------------------------------------------------------------ Bước 5
class Node:
    """Nút của phân cấp liên kết đơn. Nút có thể có nhiều hơn 2 con
    khi nhiều cạnh cùng trọng số được xử lý đồng thời."""
    __slots__ = ("children", "size", "eps")

    def __init__(self, children, size, eps):
        self.children, self.size, self.eps = children, size, eps


def single_linkage(n, mst_edges):
    """Dựng phân cấp bottom-up bằng Union-Find; các cạnh cùng trọng số
    được gộp trong MỘT nút (tránh cụm trung gian giả). Tương đương việc
    xóa cạnh giảm dần ở top-down trong bài báo."""
    nodes = [Node([], 1, 0.0) for _ in range(n)]
    parent = list(range(n))
    comp_node = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    edges = sorted(mst_edges, key=lambda e: e[2])
    i = 0
    while i < len(edges):
        j = i
        while j < len(edges) and math.isclose(edges[j][2], edges[i][2], rel_tol=1e-12, abs_tol=1e-15):
            j += 1
        group = edges[i:j]
        old = {}
        for u, v, _ in group:
            for r in (find(u), find(v)):
                old[r] = comp_node[r]
        for u, v, _ in group:
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
        merged = defaultdict(list)
        for r, nid in old.items():
            merged[find(r)].append(nid)
        for root, kids in merged.items():
            nodes.append(Node(kids, sum(nodes[k].size for k in kids), edges[i][2]))
            comp_node[root] = len(nodes) - 1
        i = j
    return nodes, len(nodes) - 1


def node_points(nodes, nid):
    out, stack = [], [nid]
    while stack:
        k = stack.pop()
        if not nodes[k].children:
            out.append(k)
        else:
            stack.extend(nodes[k].children)
    return out


def hierarchy_rows(nodes, n):
    """Các lần hợp nhất (bottom-up) của phân cấp, kèm danh sách điểm của từng nút."""
    rows = []
    for nid in range(n, len(nodes)):
        nd = nodes[nid]
        rows.append(dict(
            node=nid, eps=nd.eps, lam=1.0 / max(nd.eps, EPS_FLOOR),
            child_sizes=[nodes[c].size for c in nd.children],
            size=nd.size, points=sorted(node_points(nodes, nid))))
    return rows


# ------------------------------------------------------------------ Bước 6-7
def condense(nodes, root, n, mcl):
    """Condensed tree. Mỗi cụm lưu 'events' = các lần điểm rời cụm:
       kind='fall'  : điểm rơi khỏi cụm (Shrink hoặc phần nhỏ của Split)
       kind='end'   : toàn bộ điểm còn lại rời cụm khi Disappear
       kind='split' : điểm đi vào cụm con khi Split (tính là rời cụm cha tại λ của lần Split)
    Stability S(C) = sum(count * (λ_rời - λ_sinh)) trên mọi event."""
    clusters = [dict(id=0, parent=None, children=[], birth=0.0, death=None, size=n,
                     stability=0.0, events=[], end=None, points=sorted(node_points(nodes, root)))]
    point_info = [None] * n  # (cụm cuối, λ rời, bị 'rơi' hay không)
    tree_log = []

    stack = [(0, root)]
    while stack:
        cid, nid = stack.pop()
        node = nodes[nid]
        lam = 1.0 / max(node.eps, EPS_FLOOR)
        C = clusters[cid]
        big = [c for c in node.children if nodes[c].size >= mcl]
        small = [c for c in node.children if nodes[c].size < mcl]
        small_pts = sorted(p for c in small for p in node_points(nodes, c))

        if not big:  # DISAPPEAR
            C["events"].append(dict(lam=lam, count=len(small_pts), kind="end", points=small_pts))
            for p in small_pts:
                point_info[p] = (cid, lam, False)
            C["death"], C["end"] = lam, "Disappear"
            tree_log.append(dict(eps=node.eps, lam=lam, cluster=cid, kind="Disappear",
                                 detail=f"mọi thành phần < {mcl} điểm; {len(small_pts)} điểm rời cụm",
                                 new=[], points=small_pts))
            continue

        if small_pts:
            C["events"].append(dict(lam=lam, count=len(small_pts), kind="fall", points=small_pts))
            for p in small_pts:
                point_info[p] = (cid, lam, True)

        if len(big) == 1:  # SHRINK
            tree_log.append(dict(eps=node.eps, lam=lam, cluster=cid, kind="Shrink",
                                 detail=f"{len(small_pts)} điểm rơi khỏi cụm, còn {nodes[big[0]].size} điểm",
                                 new=[], points=small_pts))
            stack.append((cid, big[0]))
        else:  # SPLIT
            C["death"], C["end"] = lam, "Split"
            new_ids = []
            for c in big:
                clusters.append(dict(id=len(clusters), parent=cid, children=[], birth=lam, death=None,
                                     size=nodes[c].size, stability=0.0, events=[], end=None,
                                     points=sorted(node_points(nodes, c))))
                k = len(clusters) - 1
                new_ids.append(k)
                C["children"].append(k)
                C["events"].append(dict(lam=lam, count=nodes[c].size, kind="split",
                                        points=clusters[k]["points"], child=k))
                stack.append((k, c))
            tree_log.append(dict(eps=node.eps, lam=lam, cluster=cid, kind="Split",
                                 detail=f"{len(big)} thành phần ≥ {mcl} điểm; {len(small_pts)} điểm rơi khỏi cụm",
                                 new=new_ids, points=small_pts))

    for C in clusters:
        C["stability"] = sum(e["count"] * (e["lam"] - C["birth"]) for e in C["events"])
    tree_log.sort(key=lambda r: r["lam"])
    return clusters, point_info, tree_log


# ------------------------------------------------------------------ Bước 8
def select_eom(clusters, allow_single_cluster=False):
    """Excess of Mass: duyệt từ lá lên gốc. Ŝ(C) = max{S(C), tổng Ŝ(con)}.
    Hòa (S = tổng Ŝ con) thì chọn cụm cha. Gốc không là ứng viên trừ khi cho phép cụm đơn."""
    m = len(clusters)
    selected = [False] * m
    best = [0.0] * m
    log = []
    for c in range(m - 1, -1, -1):  # con luôn có id lớn hơn cha
        C = clusters[c]
        if not C["children"]:
            best[c], selected[c] = C["stability"], True
            log.append(dict(cluster=c, S=C["stability"], child_sum=None, best=best[c],
                            decision="Lá: được chọn tạm"))
            continue
        child_sum = sum(best[k] for k in C["children"])
        if c == 0 and not allow_single_cluster:
            best[c] = child_sum
            log.append(dict(cluster=c, S=C["stability"], child_sum=child_sum, best=best[c],
                            decision="Gốc: không là ứng viên, giữ các cụm con"))
        elif C["stability"] >= child_sum:
            best[c], selected[c] = C["stability"], True
            stack = list(C["children"])
            while stack:
                k = stack.pop()
                selected[k] = False
                stack.extend(clusters[k]["children"])
            log.append(dict(cluster=c, S=C["stability"], child_sum=child_sum, best=best[c],
                            decision="S ≥ tổng Ŝ con: chọn cụm cha, bỏ hậu duệ"))
        else:
            best[c] = child_sum
            log.append(dict(cluster=c, S=C["stability"], child_sum=child_sum, best=best[c],
                            decision="S < tổng Ŝ con: loại cụm cha, giữ các cụm con"))
    if not clusters[0]["children"] and not allow_single_cluster:
        selected[0] = False  # không có cụm nào tách ra: tất cả là nhiễu
    log.reverse()  # hiển thị theo thứ tự id (gốc trước)
    return selected, best, log


def select_leaf(clusters, allow_single_cluster=False):
    """Chọn toàn bộ cụm lá của condensed tree (cho ra nhiều cụm nhỏ, mịn hơn EOM)."""
    m = len(clusters)
    selected = [not C["children"] for C in clusters]
    best = [0.0] * m
    log = []
    for c in range(m - 1, -1, -1):
        C = clusters[c]
        if not C["children"]:
            best[c] = C["stability"]
            log.append(dict(cluster=c, S=C["stability"], child_sum=None, best=best[c], decision="Lá: được chọn"))
        else:
            best[c] = sum(best[k] for k in C["children"])
            log.append(dict(cluster=c, S=C["stability"], child_sum=best[c], best=best[c],
                            decision="Cụm trong: không chọn (phương pháp leaf)"))
    if not clusters[0]["children"] and not allow_single_cluster:
        selected[0] = False
    log.reverse()
    return selected, best, log


# ------------------------------------------------------------------ Bước 9
def label_points(clusters, point_info, selected, include_fallen=True):
    """include_fallen=True : điểm rơi khỏi cụm được chọn vẫn mang nhãn cụm đó.
    include_fallen=False: chỉ giữ điểm ở lại đến lúc cụm kết thúc, điểm rơi sớm = nhiễu.
    Nhãn đánh số theo điểm nhỏ nhất của cụm (cho ổn định, dễ đọc)."""
    sel_ids = sorted((c for c, s in enumerate(selected) if s), key=lambda c: min(clusters[c]["points"]))
    label_of = {c: i for i, c in enumerate(sel_ids)}
    labels, owner = [], []
    for cid, lam, fell in point_info:
        c = cid
        while c is not None and not selected[c]:
            c = clusters[c]["parent"]
        owner.append(c)
        labels.append(-1 if (c is None or (fell and not include_fallen)) else label_of[c])
    return labels, sel_ids, owner


def probabilities_and_glosh(clusters, point_info, labels, sel_ids):
    """Xác suất thuộc cụm = min(λ_rời, λ_max)/λ_max của cụm được chọn.
    GLOSH(x) = 1 - λ_rời(x)/λ_max(cụm cuối của x), với λ_max lấy trên toàn cây con của cụm đó."""
    lam_max_sel = defaultdict(float)
    for p, (cid, lam, fell) in enumerate(point_info):
        if labels[p] >= 0:
            k = sel_ids[labels[p]]
            lam_max_sel[k] = max(lam_max_sel[k], lam)
    lam_max_sub = defaultdict(float)
    for cid, lam, fell in point_info:
        c = cid
        while c is not None:
            lam_max_sub[c] = max(lam_max_sub[c], lam)
            c = clusters[c]["parent"]
    probs, glosh, lam_max_used = [], [], []
    for p, (cid, lam, fell) in enumerate(point_info):
        if labels[p] >= 0:
            lm = lam_max_sel[sel_ids[labels[p]]]
            probs.append(min(lam, lm) / lm)
        else:
            probs.append(0.0)
        lm = lam_max_sub[cid]
        lam_max_used.append(lm)
        glosh.append(1.0 - lam / lm if lm > 0 else 0.0)
    return probs, glosh, lam_max_used


# ------------------------------------------------------------------ Hàm chính
def hdbscan_star(X, mpts=4, min_cluster_size=None, allow_single_cluster=False,
                 include_fallen=True, dist=euclid, cluster_selection_method="eom"):
    n = len(X)
    mcl = min_cluster_size if min_cluster_size is not None else mpts
    if not (2 <= mpts <= n):
        raise ValueError("Cần 2 <= mpts <= n")
    if mcl < 2:
        raise ValueError("min_cluster_size phải >= 2")

    D = distance_matrix(X, dist)
    core, knn = core_distances(D, mpts)
    M = mutual_reachability_matrix(D, core)
    mst, kruskal_log, n_candidates = kruskal_mst(M)
    assert len(mst) == n - 1, "MST phải có đúng n-1 cạnh"
    nodes, root = single_linkage(n, mst)
    h_rows = hierarchy_rows(nodes, n)
    clusters, point_info, tree_log = condense(nodes, root, n, mcl)
    if cluster_selection_method == "leaf":
        selected, best, eom_log = select_leaf(clusters, allow_single_cluster)
    else:
        selected, best, eom_log = select_eom(clusters, allow_single_cluster)
    labels, sel_ids, owner = label_points(clusters, point_info, selected, include_fallen)
    probs, glosh, lam_max_used = probabilities_and_glosh(clusters, point_info, labels, sel_ids)

    for c in clusters:  # bất biến: λ không giảm khi đi xuống cây
        if c["parent"] is not None:
            assert c["birth"] >= clusters[c["parent"]]["birth"] - 1e-12

    return dict(n=n, mpts=mpts, mcl=mcl, X=X, D=D, core=core, knn=knn, M=M,
                mst=mst, kruskal_log=kruskal_log, n_candidates=n_candidates,
                nodes=nodes, root=root, hierarchy=h_rows,
                clusters=clusters, point_info=point_info, tree_log=tree_log,
                selected=selected, best=best, eom_log=eom_log,
                labels=labels, selected_ids=sel_ids, owner=owner,
                probabilities=probs, glosh=glosh, lam_max_used=lam_max_used)
