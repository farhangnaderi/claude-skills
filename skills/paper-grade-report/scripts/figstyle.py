"""Paper figure style: serif (STIX) text matching Times-like papers, Okabe-Ito colorblind-safe palette,
IEEE column widths, vector output (PDF for LaTeX, SVG with text as paths for the web page).

    import sys; sys.path.insert(0, '<skill>/scripts'); from figstyle import plt, C, COL1, COL2, save, equation_svg
    fig, ax = plt.subplots(figsize=(COL1, 2.2)); ...; save(fig, 'fig2_step_cost', 'figures')
"""
import os

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix',
    'font.size': 8.5, 'axes.titlesize': 8.5, 'axes.labelsize': 8.5, 'legend.fontsize': 7.5,
    'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6,
    'ytick.major.width': 0.6, 'lines.linewidth': 1.2, 'axes.spines.top': False, 'axes.spines.right': False,
    'savefig.bbox': 'tight', 'savefig.pad_inches': 0.02, 'svg.fonttype': 'path', 'pdf.fonttype': 42,
    'axes.grid': True, 'grid.linewidth': 0.4, 'grid.alpha': 0.35})

# Okabe-Ito
C = {'blue': '#0072B2', 'orange': '#E69F00', 'green': '#009E73', 'verm': '#D55E00', 'sky': '#56B4E9',
     'purple': '#CC79A7', 'yellow': '#F0E442', 'grey': '#9A9A9A', 'light': '#C8C8C8', 'ink': '#1A1A1A'}
COL1, COL2 = 3.45, 7.1          # single / double column width in inches (IEEE two-column)


def save(fig, name, out_dir='figures'):
    """Write <out_dir>/<name>.pdf and .svg and close the figure."""
    os.makedirs(out_dir, exist_ok=True)
    for ext in ('pdf', 'svg'):
        fig.savefig(os.path.join(out_dir, f'{name}.{ext}'))
    plt.close(fig)


def equation_svg(mathtext, path, fontsize=11):
    """Render a matplotlib mathtext string ('$...$') to a tight transparent SVG (for the HTML version)."""
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, mathtext, fontsize=fontsize)
    fig.savefig(path, bbox_inches='tight', pad_inches=0.03, transparent=True)
    plt.close(fig)
