"""Rebuild the data products used by the Quarto report."""
import csv
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.strain import average, pick, sensitivity, simulate

OUT = ROOT / 'results'
FIG = ROOT / 'reports' / 'figures'
INK, TEAL, RED, GRAY = '#142f46', '#007a78', '#c54521', '#637789'
mpl.rcParams.update({'font.size': 11, 'text.color': INK, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.edgecolor': '#bccad3',
                     'axes.spines.top': False, 'axes.spines.right': False})


def table(name, rows):
    with (OUT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def canvas(title, tag):
    fig = plt.figure(figsize=(9, 4.3), dpi=150)
    ax = fig.add_axes([.095, .16, .875, .65])
    fig.text(.04, .9, title, size=16, weight='bold')
    fig.text(.97, .91, tag, color=TEAL, weight='bold', ha='right', size=10)
    return fig, ax


def save(fig, name):
    fig.savefig(FIG / (name + '.png'), metadata={'Software': 'strain demo'})
    plt.close(fig)


def generate(*, interactive=False):
    FIG.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    c = json.loads((ROOT / 'config/115.json').read_text())
    x, t, clean, y = simulate(c)
    i = int(np.argmin(abs(t - c['center_s'])))
    n = c['samples']
    truth = c['peak_spacing_m']
    profiles = {k: average(y, i, k) for k in c['windows']}
    picks, stats, trials = [], [], []
    for k, error in sensitivity(c, x, clean, i).items():
        l, r = pick(x, profiles[k])
        spacing = int(x[r] - x[l])
        picks.append(dict(samples=k, span_s=(k-1)*c['dt_s'], left_m=int(x[l]),
                          right_m=int(x[r]), spacing_m=spacing, error_m=spacing-truth))
        stats.append(dict(samples=k, mae_m=round(float(abs(error).mean()), 3),
                          p90_m=float(np.quantile(abs(error), .9))))
        trials.extend(dict(trial=j, samples=k, error_m=int(e)) for j,e in enumerate(error, 1))
    table('picks.csv', picks)
    table('sensitivity.csv', stats)
    table('trials.csv', trials)
    table('profiles.csv', [dict(x_m=int(xx), **{f'n{k}': round(float(p[j]), 4)
                            for k,p in profiles.items()}) for j,xx in enumerate(x)])
    chosen = c['windows'].index(n)
    summary = dict(**picks[chosen], truth_m=truth, trials=c['trials'],
                   mae_m=stats[chosen]['mae_m'], baseline_mae_m=stats[0]['mae_m'])
    (OUT/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')

    fig, ax = canvas('Two strain lobes emerge near 60 s', '01    /    SYNTHETIC RECORD')
    ax.set_position([.095, .16, .745, .65])
    cmap = LinearSegmentedColormap.from_list('strain', ['#173856','#5d9abb','#faf9f4','#f6b372','#aa3424'])
    im = ax.imshow(y, extent=[x[0]-c['dx_m']/2, x[-1]+c['dx_m']/2,
                             t[-1]+c['dt_s']/2, t[0]-c['dt_s']/2],
                   vmin=-120, vmax=120, aspect='auto', cmap=cmap, interpolation='nearest')
    ax.axhline(t[i], ls='--', lw=1.2, color=INK)
    ax.set(xlabel='Position along fiber (m)', ylabel='Time (s)', xticks=np.arange(-150,151,50))
    cb = fig.colorbar(im, cax=fig.add_axes([.87,.16,.017,.65]), ticks=[-120,-60,0,60,120])
    cb.set_label('Strain (nε)')
    save(fig,'record')

    fig, ax = canvas('Where are the two maxima?', f'02    /    N = {n}')
    p = profiles[n]
    ids = list(pick(x, p))
    ax.grid(axis='y', color='#e3eaf0')
    ax.plot(x, profiles[1], color='#b6c4cf', lw=1.2, label='Single sample', zorder=2)
    ax.plot(x, p, color=TEAL, lw=1.7, label='Selected profile', zorder=3)
    for xx in [-truth/2,truth/2]:
        ax.axvline(xx,ymax=.84,color=INK,ls='--',lw=1,label='True centers' if xx<0 else None)
    ax.scatter(x[ids],p[ids],c=RED, s=60, edgecolor='white', zorder=4, label='Picks')
    for j in ids:
        ax.annotate(f'{x[j]:+d} m',(x[j],p[j]),xytext=(0,11),textcoords='offset points',
                    ha='center',color=RED,weight='bold')
    ax.set(xlim=(-150,150),ylim=(-90,165), xlabel='Position along fiber (m)',ylabel='Strain (nε)')
    ax.legend(loc='upper center',ncol=4,frameon=False,fontsize=9)
    save(fig,'profile')

    fig, ax = canvas('Averaging reduces spacing error', f'03    /    {c["trials"]} TRIALS')
    spans = [row['span_s'] for row in picks]
    for key, color, label in [('p90_m',GRAY,'90th percentile'),('mae_m',TEAL,'Mean')]:
        vals = [s[key] for s in stats]
        ax.plot(spans, vals,'o-',color=color,label=label,lw=2)
        ax.scatter(spans[chosen], vals[chosen], s=115, facecolor='white',edgecolor=RED,lw=2,zorder=5)
    ax.set(xlabel='Time from first to last sample (s)',ylabel='Absolute spacing error (m)',
           xticks=spans,ylim=(0,18),yticks=range(0,19,3))
    ax.grid(axis='y',color='#e3eaf0')
    ax.legend(frameon=False)
    save(fig,'sensitivity')
    if interactive:
        from explorer import export_html
        export_html(ROOT/'reports/window.html', x, profiles, picks, chosen, truth)
    return summary


if __name__ == '__main__':
    print(json.dumps(generate(), indent=2))
