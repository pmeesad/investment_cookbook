import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
import author
import guard


class Tests(unittest.TestCase):
    def test_allowlist(self):
        guard.verify(guard.FILES)
        with self.assertRaises(ValueError):
            guard.verify([*guard.FILES, "notes.tex"])

    def test_paths(self):
        with self.assertRaises(ValueError):
            author.outside(author.HERE / "private", author.HERE / "out")

    def test_compile(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/"src", Path(d)/"out"
            src.mkdir()
            (src/".env").write_text("synthetic")
            (src/"main.tex").write_text(r"""\documentclass{article}
\usepackage{fontspec}
\IfFontExistsTF{Noto Sans Thai}{\setmainfont[Script=Thai]{Noto Sans Thai}}{\setmainfont[Script=Thai]{Garuda}}
\begin{document}\pagestyle{empty}ทดสอบระบบ\end{document}""", encoding="utf8")
            author.build(src, out, demo=True)
            self.assertTrue((out/"main.pdf").read_bytes().startswith(b"%PDF"))
            with zipfile.ZipFile(out/"overleaf.zip") as z:
                self.assertEqual(z.namelist(), ["main.tex"])
            (src/"main.tex").write_text(r"\undefinedcommand")
            with self.assertRaises(RuntimeError):
                author.build(src, Path(d)/"bad", demo=True)
            self.assertFalse((Path(d)/"bad").exists())

    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            nb = root / "EXP09.ipynb"
            code = """from pathlib import Path
out = Path('EXP09_output')
out.mkdir(exist_ok=True)
for s in %r:
    (out/(s+'.csv')).write_text('value\\n1\\n')
""" % author.CSV["EXP09"].split()
            nb.write_text(json.dumps({"cells":[{"cell_type":"code","source":[code]}]}))
            for s in author.CSV["EXP09"].split():
                (root/(s+".csv")).write_text("value\n1\n")
            cmd = [sys.executable, author.__file__, "--replay", nb, root]
            subprocess.run(cmd, check=True)
            (root/"ruin.csv").write_text("value\n2\n")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_replay_exp10(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            nb = root / "EXP10.ipynb"
            code = """from pathlib import Path
out = Path('EXP10_output')
out.mkdir(exist_ok=True)
for s in %r:
    (out/(s+'.csv')).write_text('value\\n1\\n')
""" % author.CSV["EXP10"].split()
            nb.write_text(json.dumps({"cells":[{"cell_type":"code","source":[code]}]}))
            for s in author.CSV["EXP10"].split():
                (root/(s+".csv")).write_text("value\n1\n")
            cmd = [sys.executable, author.__file__, "--replay", nb, root]
            subprocess.run(cmd, check=True)
            (root/"calendar.csv").write_text("value\n2\n")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_replay_exp11(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            nb = root / "EXP11.ipynb"
            code = """from pathlib import Path
out = Path('EXP11_output')
out.mkdir(exist_ok=True)
for s in %r:
    (out/(s+'.csv')).write_text('value\\n1\\n')
""" % author.CSV["EXP11"].split()
            nb.write_text(json.dumps({"cells":[{"cell_type":"code","source":[code]}]}))
            for s in author.CSV["EXP11"].split():
                (root/(s+".csv")).write_text("value\n1\n")
            cmd = [sys.executable, author.__file__, "--replay", nb, root]
            subprocess.run(cmd, check=True)
            (root/"episodes.csv").write_text("value\n2\n")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_replay_exp12(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            nb = root / "EXP12.ipynb"
            code = """from pathlib import Path
out = Path('EXP12_output')
out.mkdir(exist_ok=True)
for s in %r:
    (out/(s+'.csv')).write_text('value\\n1\\n')
""" % author.CSV["EXP12"].split()
            nb.write_text(json.dumps({"cells":[{"cell_type":"code","source":[code]}]}))
            for s in author.CSV["EXP12"].split():
                (root/(s+".csv")).write_text("value\n1\n")
            cmd = [sys.executable, author.__file__, "--replay", nb, root]
            subprocess.run(cmd, check=True)
            (root/"scores.csv").write_text("value\n2\n")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
