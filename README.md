# Deep-brain-thermoscopy
Code for "Deep brain thermoscopy"  
Python scripts for calculating FND ODMR spectra from TIFF images, fitting the spectra, and estimating temperature precision and signal-to-noise ratio (SNR).

## 1. Requirements

Python 3.12 is recommended. Install Python from [python.org](https://www.python.org/downloads/) with pip and Tkinter.

The following direct dependencies are pinned in `requirements.txt`:

| Package | Version | Purpose |
| --- | --- | --- |
| [NumPy](https://pypi.org/project/numpy/1.26.4/) | 1.26.4 | Numerical calculations |
| [tifffile](https://pypi.org/project/tifffile/2024.9.20/) | 2024.9.20 | TIFF image reading |
| [Matplotlib](https://pypi.org/project/matplotlib/3.9.2/) | 3.9.2 | Plotting |
| [OpenCV](https://pypi.org/project/opencv-python/4.10.0.84/) | 4.10.0.84 | Image processing |
| [SciPy](https://pypi.org/project/scipy/1.14.1/) | 1.14.1 | Curve fitting and image processing |
| [Pillow](https://pypi.org/project/pillow/11.3.0/) | 11.3.0 | Image processing |
| [pandas](https://pypi.org/project/pandas/2.2.3/) | 2.2.3 | CSV data handling |
| [natsort](https://pypi.org/project/natsort/8.4.0/) | 8.4.0 | Natural sorting of file names |

All eight pinned packages were installed and imported successfully using Python 3.12.16 on Linux. These are reference dependency versions, not a confirmed record of the original experimental environment.

## 2. Installation

**Step 1.** Check that Python and pip are installed.

```bash
python --version
python -m pip --version
```

If the `python` command is unavailable, use `python3` (macOS/Linux) or `py -3.12` (Windows) in the commands below.

**Step 2.** Download the repository using Git.

```bash
git clone https://github.com/sugilab2020/Deep-brain-thermoscopy.git
cd Deep-brain-thermoscopy
```

**Step 3.** From the repository root, install all required packages.

```bash
python -m pip install -r requirements.txt
```

**Step 4.** Verify the installation.

```bash
python -c "import numpy, tifffile, matplotlib, cv2, scipy, PIL, pandas, natsort, tkinter; print('Installation successful')"
python -m pip check
```

## 3. Running the analysis

Run the following commands in order from the repository root. All analysis scripts should be executed from the `code` directory.

### Step 1. Generate the image file list

```bash
cd code
python 0_filelist.py
```

Select the TIFF image folder in the dialog. 

### Step 2. Set the number of accumulations

For 30 accumulations, create the configuration file as follows:

```bash
python -c "from pathlib import Path; Path('num_maxaccum.csv').write_text('30', encoding='utf-8')"
```

The script `1_record_multiROI.py` contains the accumulation and FND output-directory setup routines.

### Step 3. Calculate ODMR spectra

```bash
python 2_multi_FND_130frame_under650fps.py
```

Example input for an analysis with 10 FND masks:

```text
FND_num_start: 1
FND_num_end: 10
```

The script processes the ROI masks in the mask folder. It calculates the ON/OFF fluorescence ratio and averages the spectra over 30 accumulations (202 frames per accumulation). The resulting spectra are saved as `FND-<number>/Accumlation-30/data.csv`.

For temperature-condition data, use `2_multi_FND_130frame_under650fps_temp.py` with `filelist_temp.txt` in the repository root.

### Step 4. Fit the ODMR spectra

```bash
python 2_z_multi_FND_fitting_LL_251107.py
```

Lorentzian fitting produces `Fitting_result_LL.csv` and `D_LL.csv` for each selected FND.

### Step 5. Estimate temperature precision

```bash
python 3_multi_FND_montecalro_2FittingFunctions_251106_temp_251110.py
```

Enter the starting and ending FND numbers. The script performs 300 Monte Carlo trials and saves the estimated temperature standard deviation in `accum-30_temperature_SD_50.csv`.

### Step 6. Calculate SNR

```bash
python 4_spectrumSNR.py
```

SNR, signal and noise values are saved as `allFND_SNR_S_N_Fig3d_12ROI.csv`.
