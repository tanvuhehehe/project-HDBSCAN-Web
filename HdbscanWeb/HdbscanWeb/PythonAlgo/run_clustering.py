"""Cầu nối giữa ASP.NET Core và các thuật toán phân cụm.

Giao thức đơn giản: đọc 1 đối tượng JSON từ stdin, ghi 1 đối tượng JSON ra stdout.
  Vào : {"points":[{"id","x","y"}], "hdbscan":{...}, "dbscan":{...}}
  Ra  : {"ok":true, "hdbscan":{...}, "dbscan":{...}}  hoặc {"ok":false, "error":"..."}

HDBSCAN: dùng file cài đặt hdbscan_core.py (viết từ đầu theo bài báo).
DBSCAN : dùng scikit-learn.
"""
import json
import sys
import time

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

from hdbscan_core import hdbscan_star, euclid, manhattan, chebyshev

DIST = {"euclidean": euclid, "manhattan": manhattan, "chebyshev": chebyshev}


def stat_row(name, label, sub, n_total):
    """Thống kê một cụm: số điểm, tỷ lệ, trung bình, min, max, độ lệch chuẩn (tổng thể, ddof=0)."""
    row = {"name": name, "label": label, "count": int(len(sub)), "ratio": len(sub) / n_total}
    for col in ("x", "y"):
        if len(sub) == 0:
            for k in ("mean", "min", "max", "std"):
                row[f"{k}_{col}"] = None
        else:
            row[f"mean_{col}"] = float(sub[col].mean())
            row[f"min_{col}"] = float(sub[col].min())
            row[f"max_{col}"] = float(sub[col].max())
            row[f"std_{col}"] = float(sub[col].std(ddof=0))
    return row


def summarize(name, params, df, labels, elapsed_ms):
    df = df.copy()
    df["label"] = labels
    n = len(df)
    n_noise = int((df["label"] == -1).sum())
    cluster_ids = sorted(int(l) for l in df["label"].unique() if l != -1)
    stats = [stat_row(f"Cluster {c}", c, df[df["label"] == c], n) for c in cluster_ids]
    stats.append(stat_row("Noise", -1, df[df["label"] == -1], n))
    return {
        "name": name,
        "params": {k: str(v) for k, v in params.items()},
        "total_points": n,
        "n_clusters": len(cluster_ids),
        "n_noise": n_noise,
        "clustered_ratio": (n - n_noise) / n,
        "noise_ratio": n_noise / n,
        "time_ms": elapsed_ms,
        "points": [{"id": int(r.id), "x": float(r.x), "y": float(r.y), "label": int(r.label)}
                   for r in df.itertuples()],
        "cluster_stats": stats,
    }


def quick_summary(labels, elapsed_ms):
    """Tóm tắt gọn một lần chạy (dùng cho phần quét nhiều mức mpts)."""
    labels = np.asarray(labels)
    n = len(labels)
    n_noise = int((labels == -1).sum())
    return {
        "n_clusters": int(len(set(labels.tolist()) - {-1})),
        "n_noise": n_noise,
        "noise_ratio": n_noise / n,
        "clustered_ratio": (n - n_noise) / n,
        "time_ms": elapsed_ms,
    }


def run_sweep(coords, h, d, values):
    """Chạy cả hai thuật toán ở NHIỀU mức mpts.
    HDBSCAN: min_samples = mpts (min_cluster_size, metric, cách chọn cụm giữ nguyên như cấu hình).
    DBSCAN : min_samples = mpts (eps, metric giữ nguyên như cấu hình)."""
    arr = np.array(coords)
    rows = []
    for m in values:
        m = int(m)
        if m < 2 or m > len(coords):
            continue
        t0 = time.perf_counter()
        res = hdbscan_star(coords, mpts=m, min_cluster_size=int(h["min_cluster_size"]),
                           dist=DIST[h["metric"]], cluster_selection_method=h["cluster_selection_method"])
        t_h = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        d_lab = DBSCAN(eps=float(d["eps"]), min_samples=m, metric=d["metric"]).fit_predict(arr)
        t_d = (time.perf_counter() - t0) * 1000
        rows.append({"mpts": m,
                     "hdbscan": quick_summary(res["labels"], t_h),
                     "dbscan": quick_summary(d_lab, t_d)})
    return rows


def align_labels(ref, other):
    """Đánh số lại nhãn của 'other' cho khớp với 'ref' (cụm trùng nhiều điểm nhất lấy cùng số),
    để hai biểu đồ dùng màu nhất quán. Chỉ đổi tên nhãn, không đổi kết quả phân cụm."""
    ref, other = np.asarray(ref), np.asarray(other)
    mapping, used = {}, set()
    ids = sorted((l for l in set(other) if l != -1), key=lambda l: -(other == l).sum())
    for l in ids:
        members = ref[other == l]
        members = members[members != -1]
        best = None
        if len(members):
            vals, cnts = np.unique(members, return_counts=True)
            for v in vals[np.argsort(-cnts)]:
                if int(v) not in used:
                    best = int(v)
                    break
        if best is not None:
            mapping[l] = best
            used.add(best)
    nxt = (max(used) + 1) if used else 0
    ref_max = int(ref.max()) + 1 if len(ref) else 0
    nxt = max(nxt, ref_max)
    for l in ids:
        if l not in mapping:
            mapping[l] = nxt
            nxt += 1
    return np.array([-1 if l == -1 else mapping[l] for l in other])


def main():
    req = json.load(sys.stdin)
    df = pd.DataFrame(req["points"])
    if len(df) < 3:
        raise ValueError("Cần ít nhất 3 điểm dữ liệu để chạy thuật toán.")
    coords = list(zip(df["x"].astype(float), df["y"].astype(float)))

    # ---------------- HDBSCAN (cài đặt riêng) ----------------
    h = req["hdbscan"]
    if h["metric"] not in DIST:
        raise ValueError("Metric HDBSCAN không hợp lệ.")
    if h["min_samples"] > len(df):
        raise ValueError(f"HDBSCAN: min_samples ({h['min_samples']}) lớn hơn số điểm ({len(df)}).")
    t0 = time.perf_counter()
    res = hdbscan_star(coords, mpts=int(h["min_samples"]), min_cluster_size=int(h["min_cluster_size"]),
                       dist=DIST[h["metric"]], cluster_selection_method=h["cluster_selection_method"])
    t_h = (time.perf_counter() - t0) * 1000
    h_labels = np.array(res["labels"])

    # ---------------- DBSCAN (scikit-learn) ----------------
    d = req["dbscan"]
    if d["metric"] not in DIST:
        raise ValueError("Metric DBSCAN không hợp lệ.")
    t0 = time.perf_counter()
    d_labels = DBSCAN(eps=float(d["eps"]), min_samples=int(d["min_samples"]),
                      metric=d["metric"]).fit_predict(np.array(coords))
    t_d = (time.perf_counter() - t0) * 1000
    d_labels = align_labels(h_labels, d_labels)

    out = {
        "ok": True,
        "hdbscan": summarize("HDBSCAN", h, df, h_labels, t_h),
        "dbscan": summarize("DBSCAN", d, df, d_labels, t_d),
        "sweep": [],
    }
    sw = req.get("sweep")
    if sw and sw.get("mpts_values"):
        out["sweep"] = run_sweep(coords, h, d, list(sw["mpts_values"])[:40])
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        main()
    except Exception as ex:  # mọi lỗi đều trả về JSON để web hiển thị
        print(json.dumps({"ok": False, "error": str(ex)}, ensure_ascii=False))
