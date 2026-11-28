#!/usr/bin/env python3
"""Build the manuscript from lightweight saved evidence, without simulations."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def run(command,env,log=None):
    if log:
        with (ROOT/log).open('w') as f:
            subprocess.run(command,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    else:subprocess.run(command,cwd=ROOT,env=env,check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-assets",action="store_true",help="Regenerate figures and tables from saved data before compiling")
    args=parser.parse_args()
    env=os.environ.copy()
    if not shutil.which('pdflatex') or not shutil.which('bibtex'):
        raise SystemExit('Install a TeX Live distribution with pdfLaTeX and BibTeX.')
    minimal_runtime=False
    found=subprocess.run(['kpsewhich','article.cls'],capture_output=True,text=True,env=env)
    # Some minimal Linux images contain TeX files but omit their lookup database
    # and format. This local fallback changes no system configuration.
    if not found.stdout.strip() and Path('/usr/share/texlive/texmf-dist').exists():
        minimal_runtime=True
        base=Path('/usr/share/texlive/texmf-dist')
        env['TEXMF']=str(base);env['TEXMFCNF']=str(base/'web2c')
        if not (ROOT/'pdflatex.fmt').exists():
            run(['pdftex','-ini','-etex','-interaction=nonstopmode','-halt-on-error',
                 '-jobname=pdflatex','-progname=pdflatex',r'\pdfoutput=1 \input latex.ltx'],env,'format-build.log')
        if not (ROOT/'pdftex.map').exists():
            maps=base/'fonts/map/dvips/amsfonts'
            (ROOT/'pdftex.map').write_text('\n'.join((maps/f).read_text() for f in
                                        ('cm.map','cmextra.map','latxfont.map','symbols.map')))
    if args.refresh_assets:
        run([sys.executable,'build_assets.py'],env)
    command=['pdflatex','-interaction=nonstopmode','-halt-on-error','main.tex']
    if minimal_runtime:
        # Minimal runtime lacks Type 1 text-companion bullet fonts.
        command=['pdflatex','-jobname=main','-interaction=nonstopmode','-halt-on-error',
                 r'\AtBeginDocument{\renewcommand{\labelitemi}{\(\bullet\)}}\input{main.tex}']
    run(command,env,'build-pass1.log');run(['bibtex','main'],env,'build-bibtex.log')
    run(command,env,'build-pass2.log');run(command,env,'build-pass3.log')
    log=(ROOT/'main.log').read_text()
    forbidden=('Overfull \\hbox','Overfull \\vbox','There were undefined references',
               'There were undefined citations','Fatal error')
    if any(item in log for item in forbidden):
        raise SystemExit('Review main.log: unresolved layout/reference error.')
    shutil.copyfile(ROOT/'main.pdf',ROOT/'DPDRF_working_draft.pdf')
    print('Built DPDRF_working_draft.pdf.')


if __name__=='__main__':main()
