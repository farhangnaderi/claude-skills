"""One content definition -> paper.tex (two-column, IEEE-like) + paper.html (paper-sheet web page, inline SVG figures).

Text uses a small LaTeX subset that is converted for the web page:
  \\emph{} \\textbf{} \\texttt{} \\cite{key,key} Fig.~\\ref{fig:key} Table~\\ref{tab:key} Section~\\ref{sec:label}
  $inline math$ (Greek, sub/superscripts, \\hat, \\mathrm, \\times, \\le, \\to ...)  \\, \\% \\_ -- --- ``quotes''
Display equations: ('eq', latex_body, matplotlib_mathtext) - LaTeX gets the body, the page gets an SVG of the mathtext.

    import sys; sys.path.insert(0, '<skill>/scripts')
    from paper_builder import Paper
    P = Paper(title, abstract, fig_dir='figures')
    P.fig('arch', 'fig1_architecture', 'Caption ...', wide=True)          # figures/fig1_architecture.{pdf,svg}
    P.table('setup', 'Caption.', ['Item', 'Value'], rows, spec='p{0.17\\\\textwidth}X', wide=True)
    P.ref('ppo', 'J. Schulman et al., ``Proximal policy optimization algorithms,'' arXiv:1707.06347, 2017.')
    P.section('Introduction', 'sec:intro', [('p', '...'), ('list', ['...']), ('fig', 'arch')])
    P.write('.')      # -> ./paper.tex, ./paper.html
Figures and tables are numbered in order of appearance in both outputs. Tables whose spec contains X use tabularx
(LaTeX) and wrapping cells (HTML); use that for text-heavy tables so nothing overflows the page.
"""
import html as _html
import os
import re

ROMAN = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV'.split()
SYM = {'\\mu': 'μ', '\\sigma': 'σ', '\\epsilon': 'ε', '\\varepsilon': 'ε', '\\theta': 'θ', '\\pi': 'π', '\\lambda': 'λ',
       '\\gamma': 'γ', '\\alpha': 'α', '\\beta': 'β', '\\delta': 'δ', '\\Delta': 'Δ', '\\tau': 'τ', '\\omega': 'ω',
       '\\times': '×', '\\leq': '≤', '\\le': '≤', '\\geq': '≥', '\\ge': '≥', '\\approx': '≈', '\\to': '→', '\\sim': '∼',
       '\\|': '‖', '\\lfloor': '⌊', '\\rfloor': '⌋', '\\log': 'log', '\\exp': 'exp', '\\cdot': '·', '\\int': '∫',
       '\\sum': 'Σ', '\\pm': '±', '\\infty': '∞', '\\mathcal{N}': '𝒩', '\\,': '\u2009', '\\circ': '°', '\\%': '%'}

CSS = '''
/* A printed paper: one reading column, figures/tables in the column, captions below figures and above tables.
   Deliberately light-only - the page is a paper sheet on a grey desk. */
:root { --desk: #e9eaec; --paper: #ffffff; --ink: #161616; --soft: #4a4a4a; --rule: #bdbdbd; --link: #0b4f8a;
  --serif: "STIX Two Text", "STIXGeneral", "Times New Roman", Times, serif; --mono: "Source Code Pro", ui-monospace, Menlo, monospace; color-scheme: light; }
body { background: var(--desk); color: var(--ink); font-family: var(--serif); }
.sheet { max-width: 780px; margin: 24px auto; background: var(--paper); box-shadow: 0 1px 4px rgba(0,0,0,.12);
  padding-block: 56px 64px; padding-left: max(16px, min(64px, 6vw), env(safe-area-inset-left, 0px)); padding-right: max(16px, min(64px, 6vw), env(safe-area-inset-right, 0px)); }
@media (max-width: 820px) { .sheet { margin: 0; box-shadow: none; } }
header { text-align: center; margin-bottom: 26px; }
h1 { font-size: clamp(20px, 3.2vw, 26px); line-height: 1.25; font-weight: 600; margin: 0 0 12px; text-wrap: balance; }
.byline { font-size: 15px; color: var(--soft); }
.abstract { font-size: 14.5px; line-height: 1.5; text-align: justify; hyphens: auto; margin: 22px 0 8px; }
.abstract b { font-style: italic; font-weight: 600; }
p, li { font-size: 16px; line-height: 1.55; text-align: justify; hyphens: auto; }
p { margin: 0 0 10px; text-indent: 1.2em; }
h3 + p, h2 + p, figure + p, .eq + p { text-indent: 0; }
section { min-width: 0; }
h2 { font-size: 16px; font-weight: 400; font-variant: small-caps; letter-spacing: .04em; text-align: center; margin: 30px 0 12px; }
h3 { font-size: 16px; font-weight: 400; font-style: italic; margin: 18px 0 6px; }
ul { margin: 4px 0 12px; padding-left: 22px; } li { margin-bottom: 4px; }
a { color: var(--link); text-decoration: none; } a:hover { text-decoration: underline; }
code { font-family: var(--mono); font-size: .86em; }
.m { font-style: italic; white-space: nowrap; } .m sub, .m sup { font-size: .72em; }
.eq { display: flex; align-items: center; justify-content: center; gap: 18px; margin: 10px 0 12px; overflow-x: auto; }
.eq svg { max-width: calc(100% - 40px); height: auto; }
.eqn { font-size: 15px; }
figure { margin: 18px 0; min-width: 0; break-inside: avoid; }
figure.fig svg { display: block; width: 100%; height: auto; max-width: 100%; }
figure.fig:not(.wide) svg { max-width: 470px; margin: 0 auto; }
figcaption { font-size: 13.5px; line-height: 1.42; text-align: justify; hyphens: auto; }
figure.fig figcaption { margin-top: 6px; }
.lab { font-weight: 600; }
figure.tab figcaption { text-align: center; margin-bottom: 6px; }
figure.tab .lab { font-weight: 400; font-variant: small-caps; letter-spacing: .05em; }
.scroll { overflow-x: auto; }
table { border-collapse: collapse; margin: 0 auto; font-size: 13.5px; border-top: 1.2px solid var(--ink); border-bottom: 1.2px solid var(--ink); }
th { font-weight: 600; border-bottom: .7px solid var(--ink); }
th, td { padding: 3px 9px; text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums lining-nums; vertical-align: top; }
th:first-child, td:first-child { text-align: left; }
tr.tot td { border-top: .7px solid var(--ink); }
table.textual td, table.textual th { text-align: left; white-space: normal; }
table.textual td:first-child { white-space: nowrap; font-weight: 600; }
.refs { font-size: 13.5px; padding-left: 26px; } .refs li { font-size: 13.5px; text-align: left; margin-bottom: 4px; }
.src { margin-top: 26px; border-top: 1px solid var(--rule); padding-top: 14px; font-size: 14px; color: var(--soft); }
.src p { font-size: 14px; text-indent: 0; }
button { font: 600 13px var(--serif); background: var(--ink); color: var(--paper); border: 0; padding: 6px 14px; cursor: pointer; }
button:focus-visible { outline: 2px solid var(--link); outline-offset: 2px; }
pre { max-height: 300px; overflow: auto; background: #f6f6f4; border: 1px solid var(--rule); padding: 10px; font: 11.5px/1.45 var(--mono); white-space: pre; }
@media print { body { background: #fff; } .sheet { box-shadow: none; margin: 0; max-width: none; padding: 0; } .src { display: none; }
  p, li { font-size: 10.5pt; } h2, h3 { font-size: 10.5pt; } figcaption, table { font-size: 9pt; } .abstract { font-size: 9.5pt; }
  h2, h3 { break-after: avoid; } figure.fig:not(.wide) svg { max-width: 62%; } }
'''

PREAMBLE = r'''\documentclass[10pt,twocolumn,letterpaper]{article}
\usepackage[margin=0.75in,columnsep=0.25in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\usepackage{amsmath,amssymb,graphicx,booktabs,tabularx,array,xcolor}
\usepackage[font=footnotesize,labelfont=bf,labelsep=period]{caption}
\usepackage[hidelinks]{hyperref}
\usepackage{titlesec}
\titleformat{\section}{\normalfont\scshape\centering}{\Roman{section}.}{0.5em}{}
\titleformat{\subsection}{\normalfont\itshape}{\Alph{subsection}.}{0.5em}{}
\renewcommand{\thesection}{\Roman{section}}
\renewcommand{\thetable}{\Roman{table}}
'''


class Paper:
    def __init__(self, title, abstract, authors='Author names', date='Technical report', fig_dir='figures', page_title=None,
                 twocolumn=True):
        self.twocolumn = twocolumn
        self.title, self.abstract, self.authors, self.date, self.fig_dir = title, abstract, authors, date, fig_dir
        self.page_title = page_title or ' '.join(title.split(':')[0].split()[:4])
        self.figs, self.tabs, self.refs, self.secs = {}, {}, [], []

    # ---- content
    def fig(self, key, stem, caption, wide=False):
        self.figs[key] = (stem, wide, caption)

    def table(self, key, caption, header, rows, spec=None, wide=False):
        self.tabs[key] = (wide, caption, spec or ('l' + 'r' * (len(header) - 1)), header, rows)

    def ref(self, key, text):
        self.refs.append((key, text))

    def section(self, title, label, blocks):
        self.secs.append((title, label, blocks))

    # ---- numbering by order of appearance
    def _numbers(self):
        order = [b for _, _, bl in self.secs for b in bl]
        self.FN = {b[1]: i + 1 for i, b in enumerate([b for b in order if b[0] == 'fig'])}
        self.TN = {b[1]: i + 1 for i, b in enumerate([b for b in order if b[0] == 'tab'])}
        self.EN = {id(b): i + 1 for i, b in enumerate([b for b in order if b[0] == 'eq'])}
        self.RIDX = {k: i + 1 for i, (k, _) in enumerate(self.refs)}
        self.SN = {lab: ROMAN[i] for i, (_, lab, _) in enumerate(self.secs)}

    # ---- LaTeX
    def _t_tab(self, key):
        wide, cap, spec, hdr, rows = self.tabs[key]
        env, x = ('table*' if (wide and self.twocolumn) else 'table'), 'X' in spec
        s = [f'\\begin{{{env}}}[t]\\centering\\footnotesize', f'\\caption{{{cap}}}\\label{{tab:{key}}}',
             (f'\\begin{{tabularx}}{{\\textwidth}}{{{spec}}}' if x else f'\\begin{{tabular}}{{{spec}}}'), '\\toprule',
             ' & '.join(f'\\textbf{{{h}}}' for h in hdr) + ' \\\\', '\\midrule']
        for r in rows:
            if str(r[0]) == 'Total':
                s.append('\\midrule')
            s.append(' & '.join(str(c) for c in r) + ' \\\\')
        s += ['\\bottomrule', '\\end{tabularx}' if x else '\\end{tabular}', f'\\end{{{env}}}']
        return '\n'.join(s)

    def _t_fig(self, key):
        stem, wide, cap = self.figs[key]
        env = 'figure*' if (wide and self.twocolumn) else 'figure'
        w = '\\textwidth' if wide or not self.twocolumn else '0.62\\textwidth'
        return f'\\begin{{{env}}}[t]\\centering\\includegraphics[width={w}]{{{self.fig_dir}/{stem}.pdf}}\n\\caption{{{cap}}}\\label{{fig:{key}}}\n\\end{{{env}}}'

    def tex(self):
        pre = PREAMBLE if self.twocolumn else PREAMBLE.replace('[10pt,twocolumn,letterpaper]', '[11pt,letterpaper]').replace('[margin=0.75in,columnsep=0.25in]', '[margin=1in]')
        out = [pre + f'\\title{{\\Large\\bfseries {self.title}}}\n\\author{{{self.authors}}}\n\\date{{{self.date}}}\n\\begin{{document}}\n'
               + ('\\twocolumn[\\begin{@twocolumnfalse}\\maketitle\n\\begin{abstract}\\noindent ' + self.abstract +
                  '\\end{abstract}\\vspace{1.2em}\n\\end{@twocolumnfalse}]\n' if self.twocolumn else
                  '\\maketitle\n\\begin{abstract}\\noindent ' + self.abstract + '\\end{abstract}\n')]
        for title, lab, blocks in self.secs:
            out.append(f'\\section{{{title}}}\\label{{{lab}}}')
            for b in blocks:
                k = b[0]
                if k == 'p':
                    out.append(b[1] + '\n')
                elif k == 'h':
                    out.append(f'\\subsection{{{b[1]}}}')
                elif k == 'list':
                    out.append('\\begin{itemize}\\setlength\\itemsep{0.1em}\n' + '\n'.join(f'\\item {i}' for i in b[1]) + '\n\\end{itemize}')
                elif k == 'eq':
                    out.append(f'\\begin{{equation}}\n{b[1]}\n\\end{{equation}}')
                elif k == 'fig':
                    out.append(self._t_fig(b[1]))
                elif k == 'tab':
                    out.append(self._t_tab(b[1]))
        if self.refs:
            out.append('\\begin{thebibliography}{9}\\footnotesize\n' + '\n'.join(f'\\bibitem{{{k}}} {v}' for k, v in self.refs) + '\n\\end{thebibliography}')
        out.append('\\end{document}\n')
        return '\n'.join(out)

    # ---- HTML
    @staticmethod
    def _math(m):
        s = re.sub(r'_\\mathrm\{([^}]*)\}', r'_{\1}', m)
        s = re.sub(r'\\mathrm\{([^}]*)\}', r'\1', s)
        s = re.sub(r'\\(?:text|mathit|mathbf)\{([^}]*)\}', r'\1', s)
        s = re.sub(r'\\hat\s*\{?([A-Za-z])\}?', '\\1\u0302', s)
        s = s.replace('\\lfloor ', '\\lfloor')
        for k in sorted(SYM, key=len, reverse=True):
            s = s.replace(k, SYM[k])
        s = re.sub(r'\^\{([^}]*)\}', r'<sup>\1</sup>', s); s = re.sub(r'\^(\S)', r'<sup>\1</sup>', s)
        s = re.sub(r'_\{([^}]*)\}', r'<sub>\1</sub>', s); s = re.sub(r'_(\w)', r'<sub>\1</sub>', s)
        s = s.replace('{', '').replace('}', '').replace('\\!', '').replace('\\', '')
        return f'<span class="m">{s}</span>'

    def h(self, s):
        s = s.replace('``', '“').replace("''", '”').replace('---', '—').replace('--', '–').replace('~', '\u00a0')
        s = s.replace('\\,', '\u202f').replace('\\%', '%').replace('\\_', '_').replace('\\ ', ' ').replace('\\&', '&')
        for a, b in (("\\'s", 'ś'), ("\\'e", 'é'), ("\\'a", 'á'), ("\\'o", 'ó'), ('\\"o', 'ö'), ('\\"u', 'ü'), ('\\"a', 'ä'), ("\\'", '’')):
            s = s.replace(a, b)
        out = []
        for p in re.split(r'(\$[^$]*\$)', s):
            if len(p) > 1 and p[0] == '$' and p[-1] == '$':
                out.append(self._math(p[1:-1])); continue
            p = _html.escape(p, quote=False)
            p = re.sub(r'\\texttt\{([^}]*)\}', r'<code>\1</code>', p)
            p = re.sub(r'\\emph\{([^}]*)\}', r'<em>\1</em>', p)
            p = re.sub(r'\\textbf\{([^}]*)\}', r'<strong>\1</strong>', p)
            p = re.sub(r'\\textit\{([^}]*)\}', r'<em>\1</em>', p)
            p = re.sub(r'\\cite\{([^}]*)\}', lambda m: '[' + ', '.join(str(self.RIDX[k.strip()]) for k in m.group(1).split(',')) + ']', p)
            p = re.sub(r'Fig\.\u00a0\\ref\{fig:([\w-]+)\}', lambda m: f'<a href="#fig-{m.group(1)}">Fig.\u00a0{self.FN[m.group(1)]}</a>', p)
            p = re.sub(r'Table\u00a0\\ref\{tab:([\w-]+)\}', lambda m: f'<a href="#tab-{m.group(1)}">Table\u00a0{ROMAN[self.TN[m.group(1)] - 1]}</a>', p)
            p = re.sub(r'Section\u00a0\\ref\{([\w:-]+)\}', lambda m: 'Section\u00a0' + self.SN[m.group(1)], p)
            p = re.sub(r'\\ref\{([\w:-]+)\}', lambda m: self.SN.get(m.group(1), '?'), p)
            out.append(p)
        return ''.join(out)

    def _svg(self, path, keep_size=False):
        s = open(path, encoding='utf-8').read()
        s = s[s.index('<svg'):]
        if not keep_size:
            s = re.sub(r'<svg([^>]*?) width="[^"]*" height="[^"]*"', r'<svg\1', s, count=1)
        return s

    def _eq_svg(self, n, mathtext):
        path = os.path.join(self.fig_dir, f'eq_{n}.svg')
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.rcParams.update({'mathtext.fontset': 'stix', 'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'svg.fonttype': 'path'})
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, mathtext if mathtext.startswith('$') else f'${mathtext}$', fontsize=11)
        fig.savefig(path, bbox_inches='tight', pad_inches=0.03, transparent=True)
        plt.close(fig)
        return self._svg(path, keep_size=True)

    def _h_tab(self, key):
        wide, cap, spec, hdr, rows = self.tabs[key]
        th = ''.join(f'<th>{self.h(x)}</th>' for x in hdr)
        body = ''.join('<tr' + (' class="tot"' if str(r[0]) == 'Total' else '') + '>' + ''.join(f'<td>{self.h(str(c))}</td>' for c in r) + '</tr>' for r in rows)
        return (f'<figure class="tab" id="tab-{key}"><figcaption><span class="lab">Table {ROMAN[self.TN[key] - 1]}</span><br>{self.h(cap)}</figcaption>'
                f'<div class="scroll"><table class="{"textual" if "X" in spec else ""}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div></figure>')

    def _h_fig(self, key):
        stem, wide, cap = self.figs[key]
        return (f'<figure class="fig{" wide" if wide else ""}" id="fig-{key}">{self._svg(os.path.join(self.fig_dir, stem + ".svg"))}'
                f'<figcaption><span class="lab">Fig. {self.FN[key]}.</span> {self.h(cap)}</figcaption></figure>')

    def html(self, tex_source=None):
        body = []
        for i, (title, lab, blocks) in enumerate(self.secs):
            body.append(f'<section><h2><span class="num">{ROMAN[i]}.</span> {self.h(title)}</h2>')
            sub = 0
            for b in blocks:
                k = b[0]
                if k == 'p':
                    body.append(f'<p>{self.h(b[1])}</p>')
                elif k == 'h':
                    body.append(f'<h3>{"ABCDEFGHIJ"[sub]}. {self.h(b[1])}</h3>'); sub += 1
                elif k == 'list':
                    body.append('<ul>' + ''.join(f'<li>{self.h(x)}</li>' for x in b[1]) + '</ul>')
                elif k == 'eq':
                    n = self.EN[id(b)]
                    body.append(f'<div class="eq">{self._eq_svg(n, b[2])}<span class="eqn">({n})</span></div>')
                elif k == 'fig':
                    body.append(self._h_fig(b[1]))
                elif k == 'tab':
                    body.append(self._h_tab(b[1]))
            body.append('</section>')
        refs = ''.join(f'<li value="{i + 1}">{self.h(v)}</li>' for i, (_, v) in enumerate(self.refs))
        src = ''
        if tex_source:
            src = ('<div class="src" id="latex"><p>LaTeX source of this paper (two-column). Figures are referenced as '
                   f'<code>{self.fig_dir}/*.pdf</code>.</p><p><button id="copytex" type="button">Copy LaTeX</button> '
                   '<span id="copied" aria-live="polite"></span></p><pre id="tex">' + _html.escape(tex_source) + '</pre></div>'
                   '<script>document.getElementById("copytex").addEventListener("click",function(){var t=document.getElementById("tex"),'
                   's=document.getElementById("copied");function sel(){var r=document.createRange();r.selectNodeContents(t);var w=window.getSelection();'
                   'w.removeAllRanges();w.addRange(r);s.textContent="Selected. Press Ctrl+C to copy.";}try{navigator.clipboard.writeText(t.textContent)'
                   '.then(function(){s.textContent="Copied.";},sel);}catch(e){sel();}});</script>')
        return (f'<title>{_html.escape(self.page_title)}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
                '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=STIX+Two+Text:ital,wght@0,400;0,600;1,400&family=Source+Code+Pro:wght@400;500&display=swap">\n'
                f'<style>{CSS}</style>\n<article class="sheet">\n<header><h1>{self.h(self.title)}</h1><div class="byline">{self.h(self.authors)} · {self.h(self.date)}</div>\n'
                f'<div class="abstract"><b>Abstract</b>—{self.h(self.abstract)}</div></header>\n' + ''.join(body) +
                (f'<section><h2>References</h2><ol class="refs">{refs}</ol></section>' if self.refs else '') + src + '\n</article>\n')

    def write(self, out_dir='.', tex_name='paper.tex', html_name='paper.html'):
        self._numbers()
        t = self.tex()
        open(os.path.join(out_dir, tex_name), 'w', encoding='utf-8').write(t)
        open(os.path.join(out_dir, html_name), 'w', encoding='utf-8').write(self.html(t))
        leftover = re.findall(r'\{f[0-9]\(|\\,|\\ref\{', re.sub(r'<pre id="tex">.*?</pre>', '', open(os.path.join(out_dir, html_name), encoding='utf-8').read(), flags=re.S))
        if leftover:
            print('WARNING: unconverted markup in HTML (unformatted f-string or LaTeX):', set(leftover))
        return os.path.join(out_dir, tex_name), os.path.join(out_dir, html_name)
