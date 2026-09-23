import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
import sys


# 関数
def fit_model(x, a, b1, b2, c, d, e):
    term1 = b1 * d **2 / (4 * (x - c) ** 2 + d ** 2)
    term2 = b2 * d **2 / (4 * (x - e) ** 2 + d ** 2)
    return a + term1 + term2

def fit_model_simplified(x, a,  amp_G,  c_L, c_G, c_R, w_L, w_G):
    # 左右ローレンツは必ず谷
    lorentz_L = -0.01 * w_L**2 / (4*(x - c_L)**2 + w_L**2)
    lorentz_R = -0.01 * w_L**2 / (4*(x - c_R)**2 + w_L**2)
    # 中央ガウスは必ず山
    gauss_M   = np.abs(amp_G) * np.exp(-0.5*((x - c_G)/w_G)**2)
    return a + lorentz_L + gauss_M + lorentz_R

initial_guess_doublelorentz = [1,  -1000,  -1000, 2864000, 800, 2866000]
p0 = [0.01,
      0.005, 
      2863000, 2870000, 2877000, 
      17000, 3000]
lower_bounds = [0,
                0.001,
                2860000, 2865000, 2873000,
                1,1]
upper_bounds = [0.012,
               0.01,
               2866000, 2875000, 2880000,
               40000,6000]

def process_fnd(fnd):
    if os.path.exists(f"../FND-{fnd}/Accumlation-all_MonteCarlo_LGL_and_LL/accum-30_temperature_SD_50.csv"):
        print(f"skip")
        return
    if not os.path.exists(f"../FND-{fnd}/Accumlation-30/Frequency.csv"):
        # print(f"FND-{fnd}: ")
        return
    max_accum = 30
    Frequency =  np.loadtxt("Frequency_101_dip_2850_2890.csv")
    temperature_SD_all_accum = []

    if not os.path.exists("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL"):
        os.mkdir("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL")
    for accum in [30]:
        data_original = np.loadtxt("../FND-"+str(fnd)+"/Accumlation-30/data.csv")
        data_norm = (data_original - data_original.min()) / (data_original.max() - data_original.min())*0.01
        popt_LGL, _ = curve_fit(
            fit_model_simplified,
            Frequency, data_norm,
            p0=p0,
            maxfev=30000,
            bounds=(lower_bounds, upper_bounds)
        )

        fitted_values = fit_model_simplified(Frequency, *popt_LGL)
        residuals = data_norm - fitted_values

        mean_residual = 0#np.mean(residuals)
        std_residual = np.std(np.abs(residuals))
        np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_residual_mean_std.csv", [mean_residual,std_residual], delimiter='\t')
        D_value_all = []
        for i in range(300):
            # ノイズデータの生成とプロット
            a = np.random.normal(
            loc=mean_residual,   # 平均
            scale=std_residual,  # 標準偏差
            size=Frequency.size  # 出力配列のサイズ
            )

            random_ONOFF = fitted_values + a
            random_ONOFF = random_ONOFF / 0.01 * (data_original.max() - data_original.min()) + data_original.min()

            try:
                popt, _ = curve_fit(
                fit_model, Frequency, random_ONOFF,
                maxfev=30000,
                p0=initial_guess_doublelorentz
                )

                y_fit = fit_model(Frequency, *popt)
                residuals = random_ONOFF - y_fit
                ss_res = np.sum(residuals**2)
                ss_tot = np.sum((random_ONOFF - np.mean(random_ONOFF))**2)
                r_squared = 1 - (ss_res / ss_tot)

                if  r_squared>0.9:
                    D_value_all.append((popt[3] + popt[5]) / 2)
                else:
                    D_value_all.append(np.nan)
            except:
                D_value_all.append(np.nan)
                popt = np.atleast_1d(np.nan)
                continue

        D_value_SD = np.std(D_value_all)
        temperature_SD = D_value_SD / 50
        temperature_SD = np.atleast_1d(temperature_SD)
        np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_D_value_all.csv", D_value_all, fmt="%.2f")
        np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_temperature_SD_50.csv", temperature_SD, fmt="%.2f")
        np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_exsample_random_ONOFF.csv", random_ONOFF)
        np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_exsample_random_popt.csv",popt)
        print("../FND-"+str(fnd))
        # plt.figure(figsize=(8, 6))
        # plt.hist(D_value_all, bins=20, color='blue', edgecolor='black')
        # # plt.title("simulation D all")
        # plt.savefig("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_D_value_all.png", format='png', dpi=300)
        # plt.close('all')

    np.savetxt("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum_1-"+str(max_accum)+"_precision.csv", temperature_SD_all_accum, delimiter='\t')





import multiprocessing as mp
if __name__ == "__main__":
    # 複数fndでモンテカルロ
    
    FND_num_start = int(input('FND_num_start: '))
    FND_num_end = int(input('FND_num_end: '))
    FND_num = FND_num_end - FND_num_start +1


    fnd_list = list(range(FND_num_start, FND_num_start + FND_num))
    with mp.Pool(processes=mp.cpu_count() - 1) as pool:#
        pool.map(process_fnd, fnd_list)
    # for fnd in range(FND_num_start,FND_num_end+1):
    #     process_fnd(fnd)



# 

                # if i<1:
                #     plt.figure(figsize=(6, 6))
                #     plt.plot(Frequency, data_norm, 'o', label="Data", markeredgecolor='k', markerfacecolor='k')
                #     plt.plot(Frequency, fit_model_simplified(Frequency, *popt_LGL), '-', label="Fit Model", color="red")
                #     plt.xlim([np.min(Frequency), np.max(Frequency)])
                #     # plt.ylim([plot_ylim[0],plot_ylim[1]])
                #     plt.savefig("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_originalODMR.png", format='png', dpi=300)

                #     plt.figure(figsize=(6, 6))
                #     plt.plot(Frequency, random_ONOFF, 'o', label="Data", markeredgecolor='k', markerfacecolor='k')
                #     plt.plot(Frequency, fit_model(Frequency, *popt), '-', label="Fit Model", color="red")
                #     plt.xlim([np.min(Frequency), np.max(Frequency)])
                #     # plt.ylim([plot_ylim[0],plot_ylim[1]])
                #     plt.savefig("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_randomODMR_example.png", format='png', dpi=300)

                #     plt.figure(figsize=(6, 6))
                #     plt.plot(Frequency, random_ONOFF, 'o', label="random", markeredgecolor='k', markerfacecolor='k')
                #     plt.plot(Frequency, data_original, 'o', label="original", markeredgecolor='r', markerfacecolor='r')
                #     plt.xlim([np.min(Frequency), np.max(Frequency)])
                #     plt.legend()
                #     # plt.ylim([plot_ylim[0],plot_ylim[1]])
                #     plt.savefig("../FND-"+str(fnd)+"/Accumlation-all_MonteCarlo_LGL_and_LL/accum-"+str(accum)+"_ori_random_ODMR.png", format='png', dpi=300)
                # print(r_squared)