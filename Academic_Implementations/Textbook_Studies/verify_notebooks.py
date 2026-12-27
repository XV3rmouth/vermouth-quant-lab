import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
BOOKS = (
    "Machine_Learning_for_Asset_Managers",
    "Hands_On_Machine_Learning_2nd_Edition",
    "Machine_Learning_Through_Linear_Algebra_and_Statistics",
)


def notebook_sources():
    for book in BOOKS:
        for path in sorted((ROOT / book).glob("Chapter_*/*.ipynb")):
            notebook = json.loads(path.read_text(encoding="utf-8"))
            blocks = []
            for index, cell in enumerate(notebook["cells"], 1):
                if cell["cell_type"] != "code":
                    continue
                source = cell["source"]
                source = "".join(source) if isinstance(source, list) else source
                compile(source, f"{path.name}:cell {index}", "exec")
                if cell.get("outputs") or cell.get("execution_count") is not None:
                    raise ValueError(f"Stored output in {path.name}:cell {index}")
                blocks.append(source)
            yield path, "\n\n".join(blocks)


def main():
    parser = argparse.ArgumentParser(description="Verify the selected educational notebooks")
    parser.add_argument("--syntax-only", action="store_true")
    args = parser.parse_args()
    sources = list(notebook_sources())
    if not sources:
        raise SystemExit("No notebooks found")
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    for index, (path, source) in enumerate(sources, 1):
        relative = path.relative_to(ROOT)
        if not args.syntax_only:
            subprocess.run([sys.executable, "-"], input=source, text=True,
                           encoding="utf-8", cwd=path.parent, env=env,
                           check=True, timeout=300)
        print(f"[{index}/{len(sources)}] {relative}: "
              f"{'syntax and cleared outputs' if args.syntax_only else 'execution'} passed",
              flush=True)
    print(f"Verified {len(sources)} notebooks", flush=True)


if __name__ == "__main__":
    main()
