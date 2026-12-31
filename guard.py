"""Check public tree against an explicit file list. Never package a directory."""
from pathlib import Path
import subprocess
import sys
import zipfile

FILES = (".github/workflows/ci.yml", ".gitignore", "README.md", "requirements.txt",
         "author.py", "guard.py", "test_author.py")


def verify(names):
    if set(names) != set(FILES):
        raise ValueError("Tracked files do not match the public tool list")
    if any(Path(f).is_symlink() or not Path(f).is_file() for f in FILES):
        raise ValueError("Only regular tool files allowed")


if __name__ == "__main__":
    verify(subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")[:-1])
    if sys.argv[1:] == ["--package"]:
        with zipfile.ZipFile("author-tools.zip", "w", zipfile.ZIP_DEFLATED) as out:
            for f in FILES:
                out.write(f)
