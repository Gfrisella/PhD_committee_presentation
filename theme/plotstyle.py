"""Matplotlib style of Guglielmo's decks (from the new_2296 MS deck, the reference look).

    import sys; sys.path.insert(0, "/home/hep/gfrise/.claude/skills/cern-ship-slides/theme")
    from plotstyle import C1, C2, C3, CMAP, save, plot2d
    fig, ax = plt.subplots(figsize=(8, 5))      # draw at the normal size, with a title
    ...
    save(fig, OUT / "rate_vs_p.png")             # writes rate_vs_p.png (quick look) and rate_vs_p.pdf (slide)

Figure sizes (normal size; the slide PDF is 0.55x):
    half width (0.49\\textwidth, two per slide): (8, 6.5) for 2D maps, (8, 5) for 1D
    full width (0.92\\textwidth) with 2-3 bullets under it: (15, 5.5), usually two panels
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

plt.rcParams.update({
    "figure.dpi": 110, "font.size": 14, "axes.titlesize": 15,
    "axes.labelsize": 15, "legend.fontsize": 12,
    "xtick.labelsize": 13, "ytick.labelsize": 13,
})
CMAP = "viridis"
C1, C2 = "#0053a1", "#d55e00"  # CERN blue / vermillion (CVD-safe pair): first and second series
C3 = "0.2"                     # dark grey: ratios, a third reference line


def save(fig, fname):
    """Save as PNG (quick look) and PDF (vector, for slides) at ~half size with readable fonts."""
    fname = str(fname)
    if not fname.endswith(".png"):
        fname += ".png"
    fig.savefig(fname)
    fig.set_size_inches(fig.get_size_inches() * 0.55)
    with plt.rc_context({"font.size": 8}):
        for ax in fig.axes:
            ax.title.set_fontsize(8.5)
            ax.xaxis.label.set_fontsize(8); ax.yaxis.label.set_fontsize(8)
            ax.tick_params(labelsize=7)
            if ax.get_legend():
                for t in ax.get_legend().get_texts():
                    t.set_fontsize(7)
            for t in ax.texts:
                t.set_fontsize(5.5)
        fig.tight_layout(pad=0.3)
    fig.savefig(fname[:-4] + ".pdf")
    plt.close(fig)


def plot2d(H, xe, ye, xlabel, ylabel, title, zlabel, fname, equal=False, xlim=None, ylim=None):
    """2D histogram, log colour scale (viridis), empty bins white. Weighted maps: zlabel 'Rate [kHz]'."""
    fig, ax = plt.subplots(figsize=(8, 6.5))
    Hm = np.ma.masked_where(H <= 0, H)
    pcm = ax.pcolormesh(xe, ye, Hm.T, norm=LogNorm(), cmap=CMAP, shading="flat")
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title)
    if equal:
        ax.set_aspect("equal")
    if xlim:
        ax.set_xlim(xlim)
    if ylim:
        ax.set_ylim(ylim)
    fig.colorbar(pcm, ax=ax, label=zlabel)
    fig.tight_layout()
    save(fig, fname)
