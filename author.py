"""Local build only. Run only on trusted sources, including notebook code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
CSV = {
    "EXP02": "market reconciliation_pp thb_decimal metrics ledger sensitivity rolling cycles",
    "EXP04": "forecast grid dcf signals ledger sensitivity",
    "EXP05": "reconcile thb ledger summary windows sensitivity salary",
    "EXP08": "returns ledger summary sequence windows sensitivity stress",
    "EXP12": "predictions metrics errors sensitivity ratios scores extraction checks",
    "EXP11": "market episodes summary ledger windows risk sensitivity sequence",
    "EXP10": "ledger trades equity summary costs sensitivity attribution calendar",
    "EXP09": "indicators ledger trades equity summary sizing costs ruin sensitivity",
}


def replay(nb, work):
    import pandas as pd
    from IPython.core.interactiveshell import InteractiveShell
    os.chdir(work)
    os.environ["MPLBACKEND"] = "Agg"
    ip = InteractiveShell.instance()
    for cell in json.loads(nb.read_text(encoding="utf8"))["cells"]:
        if cell["cell_type"] == "code":
            ip.run_cell("".join(cell["source"]), store_history=False).raise_error()
    output = work / (nb.stem + "_output")
    found = {p.name for p in output.glob("*.csv")}
    expected = {s + ".csv" for s in CSV[nb.stem].split()}
    if found != expected:
        raise ValueError(f"Unexpected or missing CSVs: {found ^ expected}")
    for name in sorted(expected):
        pd.testing.assert_frame_equal(pd.read_csv(output / name), pd.read_csv(nb.parent / name),
                                      check_exact=False, rtol=1e-9, atol=1e-10)
        print("PASS", name)


def outside(source, dest):
    for p in [source, dest]:
        if p.is_relative_to(HERE) or HERE.is_relative_to(p):
            raise ValueError("Keep source and output separate from the public tools directory")
    if dest.is_relative_to(source) or source.is_relative_to(dest):
        raise ValueError("Use separate input and output directories")


def build(source, dest, demo=False):
    outside(source, dest)
    if os.environ.get("GITHUB_ACTIONS") and not demo:
        raise RuntimeError("Private build disabled on Actions")
    if dest.exists():
        raise FileExistsError("Select a new output path")
    if not (source / "main.tex").is_file():
        raise FileNotFoundError("main.tex")
    dest.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        root = Path(tmp)
        src, result = root / "src", root / "delivery"
        result.mkdir()
        with zipfile.ZipFile(result / "overleaf.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(source.rglob("*")):
                rel = f.relative_to(source)
                if any(part.startswith(".") for part in rel.parts):
                    continue
                if f.is_symlink():
                    raise ValueError("Symlink in input")
                if f.is_file() and (f.suffix.lower() in {".tex",".bib",".png",".jpg",".pdf",".ttf",".otf",".sty",".cls",".csv",".ipynb",".md",".txt"} or f.name=="latexmkrc"):
                    z.write(f, rel)
        with zipfile.ZipFile(result / "overleaf.zip") as z:
            z.extractall(src)
        if not demo:
            for name in CSV:
                work = root / name
                work.mkdir()
                subprocess.run([sys.executable, __file__, "--replay",
                                src / name.lower() / (name + ".ipynb"), work], check=True)
        docs = [src / "main.tex"]
        if not demo:
            docs += [src / "master.tex", *sorted(src.glob("chapter[0-9][0-9].tex"))]
        for doc in docs:
            for _ in range(2):
                proc = subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error",
                                       "-interaction=nonstopmode", doc.name], cwd=src,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                if proc.returncode:
                    raise RuntimeError(proc.stdout.decode(errors="replace")[-1500:])
            log = doc.with_suffix(".log").read_text(errors="replace")
            bad = re.search(r"Missing character:|Overfull .[hv]box|undefined references|undefined citations|has been referenced but does not exist|name\{.*\} has been referenced", log)
            if bad:
                raise ValueError(doc.name + ": " + log[bad.start():bad.start()+180])
            pdf = doc.with_suffix(".pdf")
            shutil.copy(pdf, result)
            print("PASS", pdf.name, pdf.stat().st_size)
        hashes = [hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.name for f in sorted(result.iterdir())]
        (result / "SHA256SUMS").write_text("\n".join(hashes)+"\n", encoding="utf8")
        result.rename(dest)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("source", type=Path)
    args.add_argument("output", type=Path)
    args.add_argument("--replay", action="store_true", help=argparse.SUPPRESS)
    opt = args.parse_args()
    if opt.replay:
        replay(opt.source.resolve(), opt.output.resolve())
    else:
        build(opt.source.resolve(), opt.output.resolve())
