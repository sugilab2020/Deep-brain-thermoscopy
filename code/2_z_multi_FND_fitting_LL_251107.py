import numpy as np
from tifffile import TiffFile
import matplotlib.pyplot as plt
import time
import os
from scipy.optimize import curve_fit
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import pandas as pd

# WFのみ！！
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#
frame_range_start =  0 # たとえば3周目以降がほしいなら2
frame_range_end = np.loadtxt(f"./num_maxaccum.csv") # 何周目まで解析するか

num_eachspeROI = 1
num_spectrum = 1
# a, b1, b2, c, d, e
initial_guess = [1,  -1000,  -1000, 2864000, 800, 2866000]
# lower_bounds = [0.9, -10000, -10000, 2863000, 0, 2865000]
# upper_bounds = [1.1, 0, 0, 2865000, 50000, 2868000]

plot_ylim=[0.93, 1.00]
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#

# === CSV を読み込む ===
csv_path = "../../temp_0mm5mmROIcompare/idx_min_precision_ROIunder10um_72ROI.csv"  # ← CSVファイル名に変更
df = pd.read_csv(csv_path)

# ✅ CSVの Index 列をそのまま使う
fnd_list = df["Index"].tolist()

num_steps = 260#int(input("num_steps(onoff_all) = "))

frame_range_start = frame_range_start * num_steps
frame_range_end = frame_range_end * num_steps

f = open('../filelist.txt', 'r')
filepaths = f.readlines()
f.close()
# filepaths = filepaths.rstrip('\n')

max_accum = np.loadtxt(f"./num_maxaccum.csv") #まず最大積算で計算して、そのあとそれをもとに1積算からすべて計算する
max_accum = int(max_accum)
filepaths = filepaths[:num_steps*max_accum]

Frequency =  np.loadtxt("Frequency_101_dip_2850_2890.csv")

if max_accum == 30:
    COLS = 6
    ROWS = 5
else:
    COLS = int(input('COLS: '))
    ROWS = int(input('ROWS: '))

num_frame = len(filepaths)


print("--------accumlation "+str(max_accum)+" start--------")
for fnd in fnd_list:
    dir_name = "FND-"+str(fnd)+"/Accumlation-"+str(max_accum)
    start = time.time()
    print("~~~~~~~~~~~~~~~~~~~~~~")
    print(dir_name)
    data = np.loadtxt(f"../{dir_name}/data.csv")
    fitplot_Frequency = np.arange(Frequency[0], Frequency[-1], (Frequency[1] - Frequency[0])/10)

    def fit_model_doublelorentz(x, a, b1, b2, c, d, e):
        term1 = b1 * d **2 / (4 * (x - c) ** 2 + d ** 2)
        term2 = b2 * d **2 / (4 * (x - e) ** 2 + d ** 2)
        return a + term1 + term2

    # フィッティング
    try:
        popt, error = curve_fit(
            fit_model_doublelorentz, Frequency, data,
            p0=initial_guess,
            maxfev = 20000,
            # bounds=(lower_bounds, upper_bounds)
        )
        D = np.atleast_1d((popt[3] + popt[5])/2)
        D = np.atleast_1d(D)

        perr = np.sqrt(np.diag(error))
        D_error = np.atleast_1d((popt[3] + popt[5])/2)
        print("error(K) = " + str(D_error) )
    except:
        popt = np.atleast_1d(np.nan)
        D = np.atleast_1d(np.nan)
        D_error = np.atleast_1d(np.nan)

    np.savetxt("../"+dir_name+"/Fitting_result_LL.csv", popt, delimiter=",")
    np.savetxt("../"+dir_name+"/Fitting_parm_init_LL.csv", initial_guess, delimiter=",")
    # np.savetxt("../"+dir_name+"/Fitting_parm_upper_LL.csv", upper_bounds, delimiter=",")
    # np.savetxt("../"+dir_name+"/Fitting_parm_lower_LL.csv", lower_bounds, delimiter=",")
    np.savetxt("../"+dir_name+"/Fitting_error_LL.csv", D_error, delimiter=",")
    np.savetxt("../"+dir_name+"/D_LL.csv", D, delimiter=",")

    # フィッティング結果のプロット
    # plt.figure(figsize=(6, 6))
    # plt.plot(Frequency, data, 'o', label="Data", markeredgecolor='k', markerfacecolor='k')
    # plt.plot(fitplot_Frequency, fit_model_doublelorentz(fitplot_Frequency, *popt), '-', label="Fit", color="red")
    # plt.xlim([np.min(Frequency), np.max(Frequency)])
    # # plt.ylim([plot_ylim[0],plot_ylim[1]])
    # plt.legend()
    # plt.xlabel("Microwave Frequency (GHz)")
    # plt.ylabel("Fluorescence intensity (A.U.)")
    # plt.savefig("../"+dir_name+"/ODMR_fit_plot.png", format='png', dpi=300)
    # plt.show()
    plt.close('all')
    end = time.time()
    elapsed_time = (end - start) / 60
    print(f"{dir_name} finished,  time(min) = {elapsed_time:.2f}")

