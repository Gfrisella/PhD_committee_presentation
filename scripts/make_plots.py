#!/usr/bin/env python3
"""Bar charts for the committee beamer deck, in the reference plot style (theme/plotstyle.py).

Numbers are the ones quoted in the shield note (Section/Conclusion.tex, Analysis.tex) and in the
veto deck (Study_on_Veto_System/Presentation_Combinatorial/bt_beamer/sections 02-05).
Writes plots/<name>.png and plots/<name>.pdf.
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(B, 'theme'))
from plotstyle import C1, C2, C3, save  # noqa: E402

OUT = os.path.join(B, 'plots'); os.makedirs(OUT, exist_ok=True)


def hbar(ax, labels, vals, col=C1, log=True, fmt=None, lim=None):
    y = np.arange(len(labels))[::-1]
    v = np.abs(vals)
    ax.barh(y, v, color=[('none' if x < 0 else col) for x in vals], edgecolor=col, hatch=[('///' if x < 0 else '') for x in vals])
    ax.set_yticks(y); ax.set_yticklabels(labels)
    if log:
        ax.set_xscale('log')
    for yi, x in zip(y, vals):
        t = fmt(abs(x)) if fmt else f'{abs(x):.3g}'
        ax.text(abs(x) * (1.15 if log else 1.01), yi, ('< ' if x < 0 else '') + t, va='center', fontsize=11, color='0.25')
    if lim:
        ax.set_xlim(*lim)
    ax.grid(alpha=0.3, axis='x')


def sci(x):
    if x == 0: return '0'
    e = int(np.floor(np.log10(x)))
    if -2 <= e <= 2: return f'{x:.3g}'
    return rf'${x / 10**e:.3g}\times10^{{{e}}}$'  # more than 3 digits: a x 10^n


# 1. TRY 2026 vs reference
fig, axs = plt.subplots(1, 2, figsize=(15, 5.5))
ax = axs[0]
lab = ['μ at DSST1', 'bouncing μ']
x = np.arange(2)
ax.bar(x - 0.2, [59, 22.1], 0.4, yerr=[5, 3.4], color=C3, alpha=.55, label='reference TRY (2025)', capsize=4)
ax.bar(x + 0.2, [16, 1.5], 0.4, yerr=[3, 0.6], color=C1, label='TRY 2026', capsize=4)
for xi, v in zip(x - 0.2, [59, 22.1]): ax.text(xi, v + 6, f'{v:g}', ha='center', color='0.3', fontsize=12)
for xi, v in zip(x + 0.2, [16, 1.5]): ax.text(xi, v + 4, f'{v:g}', ha='center', color=C1, fontsize=12)
ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel('rate [kHz]'); ax.legend(frameon=True); ax.grid(alpha=0.3, axis='y')
ax.set_title('Muons reaching DSST1: reference vs TRY 2026')
ax = axs[1]
cats = ['low 0–40 GeV', 'mid 40–200 GeV', 'high 200–400 GeV']
ax.bar(cats, [1, 10, 5], yerr=[1, 2, 2], color=C1, capsize=4)
for i, v in enumerate([1, 10, 5]): ax.text(i, v + 2.4, f'{v} kHz', ha='center', color=C1, fontsize=12)
ax.set_ylabel('rate [kHz]'); ax.set_ylim(0, 15); ax.grid(alpha=0.3, axis='y'); ax.set_title('TRY 2026: rate at DSST1 by initial momentum')
fig.tight_layout(); save(fig, os.path.join(OUT, 'try2026_rates.png'))

# 2. muon and neutrino interactions per 15 years
MU = [('helium', 1.3e6, 8830, 1267), ('vessel walls', 2.2e7, 1680, 110), ('air around vessel', 5.6e6, 223, -64), ('air upstream', 3.5e5, 12.5, 1.2), ('UBT planes', 3.1e6, 2030, 272), ('MS7 iron (last 50 cm)', 1.4e13, 0, 1.49e4)]
NU = [('helium', 2.9e4, 380, 3.1), ('vessel walls', 5.8e4, 9.9, 0.02), ('air around', 5.0e4, 0.6, -0.04), ('air upstream', 6518, 1.7, 0.04), ('UBT planes', 6.5e4, 183, 2.7), ('MS7 iron', 2.0e7, 820, 9.5)]
for name, D, ttl in [('mu_inel', MU, 'μ inelastic'), ('nu_inel', NU, 'ν inelastic')]:
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.5), sharey=True)
    hbar(axs[0], [d[0] for d in D], [d[1] for d in D], col=C3, fmt=sci, lim=(1e3, 2e8) if name == 'nu_inel' else (1e5, 1e15))
    axs[0].set_title(f'{ttl}: interactions in 15 years'); axs[0].set_xlabel('interactions / 15 y')
    hbar(axs[1], [d[0] for d in D], [d[3] for d in D], col=C1, fmt=sci, lim=(1e-2, 2e4) if name == 'nu_inel' else (1e-2, 3e5))
    axs[1].set_title(f'{ttl}: after pair cuts and IP < 10 cm, before tagging'); axs[1].set_xlabel('events / 15 y')
    fig.tight_layout(); save(fig, os.path.join(OUT, name + '.png'))

# 3. MS7 K_L
fig, ax = plt.subplots(figsize=(8, 5))
hbar(ax, ['$K_L$', '$K^\\pm$ in flight', '$K_S$, $\\Lambda$, $\\Xi^0$'], [1.27e4, 2.1e3, 49], col=C1, fmt=sci, lim=(10, 1e5))
ax.set_title('MS7 interactions: V0 decays left (IP < 10 cm), no tagging'); ax.set_xlabel('events / 15 y')
fig.tight_layout(); save(fig, os.path.join(OUT, 'ms7_v0.png'))

# 4. combinatorial cut flow (per spill)
CUT = [('SST1 acceptance (tracks)', 3.19e4), ('good tracks', 6.3e3), ('all pairs', 2.1e7), ('opposite charge', 1.0e7), ('DOCA < 1 cm', 1.9e5),
       ('vertex in vessel', 2960), ('IP < 2.5 m', 2310), ('IP < 10 cm', 121), (r'±200 ps ($\times 4\times10^{-10}$)', 4.8e-8)]
fig, ax = plt.subplots(figsize=(15, 5.5))
cols = [C3, C3] + [C1] * 7
ax.bar(range(len(CUT)), [c[1] for c in CUT], color=cols)
ax.set_yscale('log'); ax.set_ylim(1e-9, 1e9)
ax.set_xticks(range(len(CUT))); ax.set_xticklabels([c[0] for c in CUT], rotation=20, ha='right')
for i, (_, v) in enumerate(CUT): ax.text(i, v * 2.5, sci(v), ha='center', fontsize=11, color='0.25')
ax.set_ylabel('per spill'); ax.grid(alpha=0.3, axis='y'); ax.set_title('Combinatorial μμ: tracks (grey) and pairs (blue) per spill after each cut')
fig.tight_layout(); save(fig, os.path.join(OUT, 'comb_cutflow.png'))

# 5. pair types per 15 years before tagging
PT = [('rock track × μ', 110, 108, 42), ('MS7 μ int. × μ', 39.6, 38.8, 4.4), ('μ × μ', 14.3, 13.9, 0.73), ('MS7 μ × MS7 μ', 1.24, 0.89, 0.024),
      ('MS7 ν int. × μ', 3.1e-3, 3.1e-3, 2.5e-4), ('vessel ν × μ', 4.5e-5, 4.4e-5, 4.0e-6), ('vessel μ × μ', 5.3e-6, 5e-6, 5e-7)]
fig, ax = plt.subplots(figsize=(15, 5.5))
y = np.arange(len(PT))[::-1]
ax.barh(y + 0.2, [p[2] for p in PT], 0.38, color=C3, alpha=.6, label='IP < 2.5 m')
ax.barh(y - 0.2, [p[3] for p in PT], 0.38, color=C1, label='IP < 10 cm')
for yi, p in zip(y, PT): ax.text(p[3] * 1.3, yi - 0.2, sci(p[3]), va='center', fontsize=11, color=C1)
ax.set_xscale('log'); ax.set_xlim(1e-7, 1e3); ax.set_yticks(y); ax.set_yticklabels([p[0] for p in PT])
ax.set_xlabel('pairs / 15 y (±200 ps, before tagging)'); ax.legend(frameon=True, loc='lower right'); ax.grid(alpha=0.3, axis='x')
ax.set_title('Combinatorial pair types: total 47 (IP < 10 cm), 162 (IP < 2.5 m)')
fig.tight_layout(); save(fig, os.path.join(OUT, 'pair_types.png'))

# 6. veto designs
D = ['R1\nUBT only', 'R2\nfull budget', 'Z1′\noptimised']
fig, axs = plt.subplots(1, 2, figsize=(15, 5.5))
axs[0].bar(D, [60, 4.3, 3.9], yerr=[20, 1.4, 1.3], color=[C3, C3, C1], capsize=4); axs[0].set_yscale('log'); axs[0].set_ylim(1, 200)
for i, v in enumerate([60, 4.3, 3.9]): axs[0].text(i, v * 1.6, f'{v:g}', ha='center', fontsize=12)
axs[0].set_ylabel('background events / 15 y'); axs[0].set_title('Background left after full selection (preliminary)'); axs[0].grid(alpha=0.3, axis='y')
axs[1].bar(D, [30, 100, 71], color=[C3, C3, C1])
for i, (v, s) in enumerate(zip([30, 100, 71], [3.86, 6.13, 3.04])): axs[1].text(i, v + 3, f'{v} %\nsignal lost {s} %', ha='center', fontsize=11)
axs[1].set_ylim(0, 130); axs[1].set_ylabel('cost [% of budget]'); axs[1].set_title('Cost and signal loss'); axs[1].grid(alpha=0.3, axis='y')
fig.tight_layout(); save(fig, os.path.join(OUT, 'veto_designs.png'))
print('plots in', OUT, sorted(os.listdir(OUT)))
