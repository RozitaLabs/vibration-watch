# Vibration Watch

Which parts of a long sensor recording deserve a closer look? A C++17 feature extractor and a Python screening tool identify sustained increases in vibration and short bursts of impacts.

![Amplitude rises near window 70 and impacts raise the crest factor near window 130](screening.png)

## What the demo catches

The synthetic signal contains 180 seconds at 512 Hz. After 45 healthy seconds, the detector flags **70–94 s** for increased amplitude and **130–139 s** for repeated impulses. Endpoints are exclusive. The second interval has a much larger peak relative to its RMS, a useful distinction when reviewing a recording. [Inspect the window data](windows.txt).

## Run on Linux or macOS

Use Python 3.12 and a C++17 compiler. From the repository root in a virtual environment run

```sh
python3 -m pip install -r requirements.txt
g++ -O2 -Wall -Wextra -std=c++17 features.cpp -o features
python3 -m unittest -v
python3 monitor.py
```

For a single channel of uniformly sampled data, supply a plain text file with one finite number per line. Choose a known healthy baseline in whole windows.

```sh
python3 monitor.py --input recording.txt --window 1024 --baseline 60 --out review
```

Read screening.png and windows.txt in the output directory. Multiply the window index by the window size and divide by the sampling rate to obtain seconds. Any incomplete final window is excluded.

## Method and limits

The C++ process updates the mean and population variance in constant memory using Welford's algorithm. It emits the centered RMS and the absolute centered peak divided by RMS. Python buffers the recording, estimates the median and scaled median absolute deviation for each feature, and flags values more than six robust scale units above the baseline. Consecutive flags form one interval. Tests compare both features with vectorized NumPy calculations.

Speed or load changes can trigger alerts. Flat baselines are rejected. Validate on labeled equipment data before operational use. This tool does not diagnose mechanical faults or control equipment.

AI-assisted portfolio demonstration with simulated signals. No client records are included.
