import numpy as np
from tifffile import TiffFile
import matplotlib.pyplot as plt
import cv2
import os
import re
from matplotlib.widgets import RectangleSelector
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt, maximum_filter, gaussian_filter
import os

# =========================================================
# 設定
# =========================================================
num_eachspeROI = 1
num_spectrum = 1
# =========================================================

# ---- 入力 ----
FND_num_start = int(input('FND_num_start: '))
FND_num_end = int(input('FND_num_end: '))
FND_num = FND_num_end - FND_num_start + 1

# ---- ファイルリスト ----
with open('../filelist.txt', 'r') as f:
    filepaths = [line.strip() for line in f if line.strip()]
if len(filepaths) == 0:
    raise RuntimeError("../filelist.txt にファイルパスがありません。")

# ---- num_maxaccum ----
if FND_num_start == 1:
    num_maxaccum = int(input("max accum = "))
    np.savetxt(f"./num_maxaccum.csv", [num_maxaccum], fmt='%.0f')
else:
    num_maxaccum = int(np.loadtxt(f"./num_maxaccum.csv"))

# ---- RawImageを1回だけ読み込み ----
with TiffFile(filepaths[0]) as tif:
    RawImage = np.asarray(tif.asarray(out="memmap"))


# =========================================================
# 既存ROIデータの読み込み  # <<< 追加
# =========================================================
# rect_dict = {}
# for i in range(1, FND_num_start):  # startより前のFNDを読み込む
#     fnd_dir = os.path.join("..", f"FND-{i}", f"Accumlation-{num_maxaccum}")
#     csv_path = os.path.join(fnd_dir, "rect_AllspeAllROI.csv")
#     if os.path.exists(csv_path):
#         data = np.loadtxt(csv_path, delimiter=",", dtype=int)
#         if data.ndim == 1 and len(data) == 4:
#             data = data.reshape(1, 4)
#         rect_dict[i] = [tuple(row) for row in data]
#         print(f"既存ROI読み込み: FND-{i} ({len(data)}個)")

fnd = 1
for DIST_LIMIT in range(1,13664):
    save_dir = os.path.join("..", f"FND-{fnd}", f"Accumlation-{num_maxaccum}")
    os.makedirs(save_dir, exist_ok=True)
    fnd += 1

# =========================================================
# 終了後まとめ
# =========================================================
print("\n✅ 保存されたFND一覧:")
for fnd in sorted(rect_dict.keys()):
    print(f"  FND-{fnd} : {len(rect_dict[fnd])} ROI")
print("\nAllROI_plot_startframe.png も最新状態で保存済み。")
