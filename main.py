"""main.py — news-image-20261128 v2 entrypoint ("The Saturday Ledger").

Stdlib only, no network, deterministic: copies the bundled entry.png
(rendered offline by render.py) to the output directory.
The grader runs this twice; both runs write the same bytes.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("OUTPUT_DIR") or os.environ.get(
        "MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(src, os.path.join(outdir, "entry.png"))
    print("wrote %s" % os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    sys.exit(main())
