"""Screen vibration data using a fixed healthy calibration period."""
import argparse
from pathlib import Path
import subprocess

import numpy as np


def simulate():
    rng = np.random.default_rng(17)
    t = np.arange(180 * 512) / 512
    x = np.sin(2*np.pi*27*t) + rng.normal(0, .12, len(t))
    x[(t >= 70) & (t < 94)] *= 1.55
    x[130*512:139*512:128] += 4
    return x


def extract(samples, size):
    binary = Path(__file__).resolve().with_name('features')
    data = ''.join(f'{s:.17g}\n' for s in samples)
    raw = subprocess.run([str(binary), str(size)], input=data, text=True,
                         check=True, capture_output=True)
    return np.fromstring(raw.stdout, sep=' ').reshape(-1, 3)


def detect(features, baseline, limit=6):
    if not 5 <= baseline < len(features) or not np.isfinite(features).all():
        raise ValueError('Need five or more healthy windows and at least one test window')
    ref = features[:baseline, 1:]
    center = np.median(ref, axis=0)
    scale = 1.4826 * np.median(abs(ref-center), axis=0)
    if np.any(scale <= 1e-12):
        raise ValueError('Calibration has insufficient variability')
    flags = (features[:, 1:] - center) > limit * scale
    flags[:baseline] = False
    return flags


def events(mask):
    edges = np.flatnonzero(np.diff(np.r_[0, mask, 0]))
    return list(zip(edges[::2].tolist(), edges[1::2].tolist()))


def report(f, flags, baseline, out):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 1, figsize=(11, 5.7), sharex=True)
    fig.subplots_adjust(left=.09, right=.96, top=.79, bottom=.14, hspace=.38)
    fig.text(.09,.91,'Vibration screening',size=23,weight='bold',color='#142943')
    fig.text(.09,.847,'Green band = calibration      /      Red points = above threshold',color='#456177')
    for j, (ax, title) in enumerate(zip(axes, ['AC RMS  ·  input units','Crest factor  ·  ratio'])):
        ax.axvspan(0,baseline, color='#ddf4eb')
        ax.plot(f[:,0],f[:,j+1],color='#285680',lw=1.6)
        active = flags[:,j]
        ax.scatter(f[active,0], f[active,j+1],color='#d44832',s=15,zorder=4)
        ax.set_title(title,loc='left',fontsize=11)
        ax.spines[:].set_visible(False)
        ax.grid(axis='y',alpha=.25)
        ax.set_xlim(0,len(f))
    axes[-1].set_xlabel('Window index')
    fig.savefig(out/'screening.png',dpi=145)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--window', type=int, default=512)
    parser.add_argument('--baseline', type=int, default=45)
    parser.add_argument('--out',type=Path,default=Path('results'))
    args = parser.parse_args()
    x = np.loadtxt(args.input, ndmin=1) if args.input else simulate()
    if x.ndim != 1 or not np.isfinite(x).all() or args.window < 2:
        parser.error('Expected one finite channel and window >= 2')
    f = extract(x, args.window)
    flags = detect(f, args.baseline)
    args.out.mkdir(exist_ok=True, parents=True)
    np.savetxt(args.out/'windows.txt',np.column_stack([f,flags]),
               fmt='%d %.8f %.8f %d %d',header='window rms crest high_rms high_crest')
    print('Trailing samples:', len(x) % args.window)
    print('Review intervals [start, stop):', events(flags.any(axis=1)))
    report(f,flags,args.baseline,args.out)
