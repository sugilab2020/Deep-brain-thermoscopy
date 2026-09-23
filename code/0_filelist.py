import os
import glob
import re
from tkinter import filedialog, Tk
from pathlib import Path

# 数値順にソートする関数
def numerical_sort(value):
    parts = re.split(r'(\d+)', os.path.basename(value))
    return [int(text) if text.isdigit() else text for text in parts]

# フォルダ選択ダイアログ
root = Tk()
root.withdraw()
folder_path = filedialog.askdirectory(title="画像フォルダを選択してください")

# tif/tiffファイルを取得して数値順にソート
filepaths = sorted(
    glob.glob(os.path.join(folder_path, "*.tif")) + glob.glob(os.path.join(folder_path, "*.tiff")),
    key=numerical_sort
)

# 最初のファイルを2回登場させる
if filepaths:
    # first_element = filepaths[0]
    # filepaths = [first_element] + filepaths
    # filepaths.insert(2021, filepaths[2020])
    # filepaths.insert(4041, filepaths[4040])
    filepaths = filepaths[201:]


# xxx の部分（画像ファイルの親フォルダ名）を取得
# xxx_name = os.path.basename(os.path.dirname(filepaths[0]))
path = Path(filepaths[0])
a, b = path.parts[-3:-1]
txt_name = f"{a}_{b}"
output_txt_path = os.path.abspath(os.path.join("..", f"{txt_name}.txt"))
output_dir = os.path.dirname(output_txt_path)

# ../ にある .txt ファイルの一覧取得
txt_files = glob.glob(os.path.join(output_dir, "*.txt"))

if txt_files:
    print("削除対象:")
    for file in txt_files:
        print("  -", os.path.basename(file))

    confirm = input("削除？ (y/n): ").strip().lower()
    if confirm == 'y':
        for file in txt_files:
            try:
                os.remove(file)
                print(f"削除しました: {os.path.basename(file)}")
            except Exception as e:
                print(f"削除失敗: {os.path.basename(file)} - {e}")
    else:
        print("削除をキャンセルしました。")

# ファイルリストを保存
with open("../filelist.txt", "w") as f:
    for path in filepaths:
        f.write(path + "\n")
# 新しく xxx.txt を作成
try:
    with open(output_txt_path, "w") as f:
        f.write(f"{txt_name}\n")
except Exception as e:
    print(f"ファイル作成エラー: {e}")

