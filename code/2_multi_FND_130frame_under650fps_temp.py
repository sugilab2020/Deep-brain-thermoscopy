import numpy as np
from tifffile import TiffFile
import matplotlib.pyplot as plt
import time
import os
from scipy.optimize import curve_fit
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import cv2
import tifffile
import multiprocessing as mp

import time 

# for fnd in range(FND_num_start,FND_num_start+FND_num,10):

def process_fnd(fnd):
    findex,path = fnd
    if os.path.isfile("FND-"+str(findex)+"/Accumlation-30/data.csv"):
        Frequency_step = 202   # onoffこみ

        frame_range_start =  0 # たとえば3周目以降がほしいなら2
        frame_range_end = np.loadtxt(f"./num_maxaccum.csv") # 何周目まで解析するか

        num_eachspeROI = 1
        num_spectrum = 1
        # a, b1, b2, c, d, e
        initial_guess = [1,  -1000,  -1000, 2864000, 800, 2875000]
        lower_bounds = [0.9, -100000, -100000, 2862000, 0, 2870000]
        upper_bounds = [1.1, 0, 0, 2868000, 50000, 2878000]

        plot_ylim=[0.99, 1.00]
        #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#

        num_steps = 202#onoff 込み

        frame_range_start = frame_range_start * num_steps
        frame_range_end = frame_range_end * num_steps

        # Frequency = np.linspace(Frequency_start_kHz, Frequency_end_kHz, num = ((Frequency_step//2)))
        # idx = np.loadtxt("sampling_idx_401to130.csv", dtype=int)
        # Frequency = Frequency[idx]
        Frequency = np.loadtxt("Frequency_101_dip_2850_2890.csv")
        # print(Frequency)
        # print("start = ", Frequency_start_kHz/1000000 ,"end = ",Frequency_end_kHz/1000000,"steps = ",len(Frequency))
        # fitplot_Frequency = np.arange(1, 130, (Frequency[1] - Frequency[0])/10)

        f = open('../filelist_temp.txt', 'r')
        filepaths = f.readlines()
        f.close()
        # filepaths = filepaths.rstrip('\n')

        max_accum = np.loadtxt(f"./num_maxaccum.csv") #まず最大積算で計算して、そのあとそれをもとに1積算からすべて計算する
        max_accum = int(max_accum)
        filepaths = filepaths[:num_steps*max_accum]

        num_frame = len(filepaths)

        # s = time.time()
        dir_name = "FND-"+str(findex)+"/Accumlation-"+str(30)
        os.makedirs(f"../{dir_name}",exist_ok=True)
        # start = time.time()
        # print("~~~~~~~~~~~~~~~~~~~~~~")
        # print(dir_name)

        Luminances_AllspeAllROI = np.zeros((num_frame, num_spectrum * num_eachspeROI))
        loaded = np.load(path)
        mask_packed = loaded['mask']
        mask_unpacked = np.unpackbits(mask_packed, axis=1)
        mask = mask_unpacked[:, :2900]

        # ==== シフト量を設定 ====
        shift_up    = 0     # 上にずらすピクセル数（0ならずらさない）
        shift_down  = 14     # 下にずらすピクセル数#13
        shift_left  = 0     # 左にずらすピクセル数
        shift_right = 6     # 右にずらすピクセル数
        # =======================

        # シフト量を roll 用に変換（下方向と右方向は正の値、上と左は負）
        shift_y = shift_down - shift_up    # axis=0（y方向）
        shift_x = shift_right - shift_left # axis=1（x方向）

        # マスクシフト
        mask = np.roll(mask, shift=(shift_y, shift_x), axis=(0, 1))

        # ==== 回り込み部分を 0 に埋める処理 ====
        # 上にずらした場合 → 上側をゼロ
        if shift_up > 0:
            mask[:shift_up, :] = 0

        # 下にずらした場合 → 下側をゼロ
        if shift_down > 0:
            mask[-shift_down:, :] = 0

        # 左にずらした場合 → 左側をゼロ
        if shift_left > 0:
            mask[:, :shift_left] = 0

        # 右にずらした場合 → 右側をゼロ
        if shift_right > 0:
            mask[:, -shift_right:] = 0
        idx = mask==1
        mask_idx_flat = np.flatnonzero(idx.ravel())
        for i in range(num_frame):
            # print(i)
            with TiffFile(filepaths[i].rstrip('\n')) as tif:
                mmap = tif.asarray(out="memmap")
                RawImage = np.asarray(mmap)#.copy()  # 必要に応じてスライス
            flat = RawImage.ravel() 
            Luminances_AllspeAllROI[i, 0] = flat.take(mask_idx_flat).mean()

        # print("end;",time.time() -s )
        # print("Luminances_AllspeAllROI size =  ",Luminances_AllspeAllROI.shape )
        # Luminances_AllspeAllROI[0] = np.nan
        ONOFF_reshape = Luminances_AllspeAllROI.reshape(-1,num_steps)
        # print("ONOFF_reshape size =  ",ONOFF_reshape.shape)

        ONOFF_ROImeaned = ONOFF_reshape.copy()
        # ONOFF_ROImeaned = ONOFF_ROImeaned[:,indices]
        ONOFF_ROImeaned = ONOFF_ROImeaned[:,::2]/ONOFF_ROImeaned[:,1::2]
        # print("ONOFF_ROImeaned size =  ", ONOFF_ROImeaned.shape)
        data = np.mean(ONOFF_ROImeaned,0)

        # CSVファイルに保存
        np.savetxt("../"+dir_name+"/Luminances_Allspe_AllROI.csv", Luminances_AllspeAllROI, delimiter=",", fmt='%12.8f')
        # np.savetxt("../"+dir_name+"/ONOFF_eachROI.csv", ONOFF_eachROI, delimiter=",", fmt='%12.8f')
        np.savetxt("../"+dir_name+"/ONOFF_ROImeaned.csv", ONOFF_ROImeaned, delimiter=",", fmt='%12.8f')
        np.savetxt("../"+dir_name+"/data.csv", data, delimiter=",", fmt='%12.8f')
        np.savetxt("../"+dir_name+"/ONOFF_reshape.csv", ONOFF_reshape, delimiter=",", fmt='%12.8f')
        # np.savetxt("../"+dir_name+"/rect_AllspeAllROI.csv", rect_AllspeAllROI, delimiter=",")
        np.savetxt("../"+dir_name+"/Frequency.csv", Frequency, delimiter=",")
        np.savetxt("../"+dir_name+"/plot_ylim.csv", plot_ylim, delimiter=",")
        # print("end;",time.time() -s )
        print(path)
    else:
        print("skip")



if __name__ == "__main__":
    # WFのみ！！
    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~#
    # Frequency_start_kHz = 2850000
    # Frequency_end_kHz = 2890000
    Frequency_step = 202   # onoffこみ

    # FND_num_start = int(input('FND_num_start: '))
    # FND_num_end = int(input('FND_num_end: '))
    # FND_num = FND_num_end - FND_num_start +1

    num_steps = 202#onoff 込み

    Frequency = np.loadtxt("Frequency_101_dip_2850_2890.csv")
    print(Frequency)

    f = open('../filelist_temp.txt', 'r')
    filepaths = f.readlines()
    f.close()

    max_accum = np.loadtxt(f"./num_maxaccum.csv") #まず最大積算で計算して、そのあとそれをもとに1積算からすべて計算する
    max_accum = int(max_accum)
    filepaths = filepaths[:num_steps*max_accum]

    ss = time.time()
    # fnd_list = list(range(FND_num_start, FND_num_start + FND_num-1))
    # import glob
    # from natsort import natsorted
    # paths = natsorted(glob.glob("../../peak_radius_masks_th110/*.npz"))
    # # print(paths)
    # fnd_list = [(i+1,p) for i,p in enumerate(paths)]#[51:63]
    # with mp.Pool(processes=60) as pool:#mp.cpu_count() - 1
    #     pool.map(process_fnd, fnd_list)
    # print(time.time() -ss)

    import pandas as pd
    import multiprocessing as mp
    from natsort import natsorted
    import time
    import os

    FND_num_start = int(input('FND_num_start: '))
    FND_num_end = int(input('FND_num_end: '))
    FND_num = FND_num_end - FND_num_start +1
    fnd_list = list(range(FND_num_start, FND_num_start + FND_num-1))
    import glob
    from natsort import natsorted
    paths = natsorted(glob.glob("../../peak_radius_masks/*.npz"))
    # print(paths)
    fnd_list = [(i+1,p) for i,p in enumerate(paths)]
    
    # 並列処理
    with mp.Pool(processes=60) as pool:#mp.cpu_count() - 1
        pool.map(process_fnd, fnd_list)
    # for fnd in [1]:
    #     process_fnd(fnd)

    print("Total time:", time.time() - ss)