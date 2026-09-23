import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import curve_fit

# 複数FNDのprecisionを1つのcsvにまとめる、precision vs resiual vs Dなどまとめる
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#
max_accum = 30 #まず最大積算で計算して、そのあとそれをもとに1積算からすべて計算する

#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#
# FND_num_start = int(input('FND_num_start: '))
# FND_num_end = int(input('FND_num_end: '))
# FND_num = FND_num_end - FND_num_start +1

import pandas as pd
# csv_path = "../Dchange/idx_5_10_15um_ROI_396rows.csv"  # ← CSVファイル名に変更
# csv_path = "../../Dchange/idx_precisionTop12_for_Fig3d.csv"
csv_path = "../../Fig3d_5mm/idx_12ROI.csv"
df = pd.read_csv(csv_path)
index_list = df["Index"].tolist()

# 関数
def fit_model(x, a, b1, b2, c, d, e):
    term1 = b1 * d **2 / (4 * (x - c) ** 2 + d ** 2)
    term2 = b2 * d **2 / (4 * (x - e) ** 2 + d ** 2)
    return a + term1 + term2

Frequency =  np.loadtxt("Frequency_101_dip_2850_2890.csv")
fitplot_Frequency = np.arange(Frequency[0], Frequency[-1], (Frequency[1] - Frequency[0])/10)

# for accum in [30]:
SN_allFND = []
for fnd in index_list:
    print(fnd)
    ori_data = np.loadtxt(f"../FND-{fnd}/Accumlation-30/data.csv")
    print(ori_data)
    # try:
    popt = np.loadtxt(f"../FND-{fnd}/Accumlation-30/Fitting_result_LL.csv")
    print(len(popt))
    fit_data = fit_model(Frequency, *popt)
    spec_signal = popt[0] - min(fit_data)
    residuals = ori_data - fit_data
    residuals = np.abs(residuals)
    spec_noise = np.mean(residuals)

    # fit_data_dip = fit_model_doublelorentz(np.arange(popt[3], popt[5],(popt[5]-popt[3])/10 ) , *popt)
    # uppeak = max(fit_data_dip)
    # contrast_dip = uppeak - ((fit_model_doublelorentz(popt[3], *popt)+fit_model_doublelorentz(popt[5], *popt))/2)

    SN = spec_signal / spec_noise
    # except:
    #     SN, spec_signal, spec_noise = np.nan, np.nan, np.nan#, contrast_dip, np.nan
    SN_allFND.append([SN, spec_signal, spec_noise])#, contrast_dip
np.savetxt(f"../allFND_SNR_S_N_Fig3d_12ROI.csv", SN_allFND, delimiter=",", fmt="%.20f")


# uselist_01 = np.array(SN_allFND)>0
# uselist = np.arange(FND_num_start, FND_num_start + FND_num)[uselist_01]
# np.savetxt("../uselist_fromSNR.csv",uselist, fmt='%d')

