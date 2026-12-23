"""Sinh dataset mẫu (cố định, seed=42) và ghi vào ../Data/sample_dataset.csv.
Gồm: cụm dày, cụm thưa, cụm hình cung (trăng khuyết), cụm kéo dài, và nhiễu rải rác."""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
parts = []

# Cụm 1: dày, tròn
parts.append(rng.normal([2.5, 2.5], 0.35, size=(40, 2)))
# Cụm 2: thưa, tròn
parts.append(rng.normal([12.0, 11.0], 1.2, size=(30, 2)))
# Cụm 3: hình cung (nửa vòng tròn), mật độ vừa
t = rng.uniform(0, np.pi, 45)
parts.append(np.c_[9 + 3.2 * np.cos(t), 3 + 3.2 * np.sin(t)] + rng.normal(0, 0.18, (45, 2)))
# Cụm 4: kéo dài theo đường chéo, mật độ vừa
u = rng.uniform(0, 1, 30)
parts.append(np.c_[1.5 + 5 * u, 9 + 3.5 * u] + rng.normal(0, 0.2, (30, 2)))
# Nhiễu rải rác
parts.append(rng.uniform([0, 0], [16, 15], size=(18, 2)))

pts = np.vstack(parts)
df = pd.DataFrame({"PointID": range(1, len(pts) + 1), "X": pts[:, 0].round(2), "Y": pts[:, 1].round(2)})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "sample_dataset.csv")
df.to_csv(out, index=False)
print(f"Đã ghi {len(df)} điểm vào {os.path.normpath(out)}")
