"""Execute lessons in clean kernels and save results for the course website."""

import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import nbformat
from nbclient import NotebookClient

from course import LANGUAGES, ROOT, no_output_result, read_notebook


def execute(path, language, kernel):
    notebook = read_notebook(path)
    answers = notebook.metadata.get("course_inputs", [])
    if answers:
        setup = nbformat.v4.new_code_cell(f"""
_lesson_answers = iter({answers!r})

def input(prompt=""):
    answer = next(_lesson_answers)
    print(prompt + answer)
    return answer
""")
        if notebook.nbformat_minor < 5:
            setup.pop("id", None)
        notebook.cells.insert(0, setup)

    with TemporaryDirectory(prefix="python-lesson-") as directory:
        workspace = Path(directory)
        for name in notebook.metadata.get("course_companions", []):
            relative = Path(name)
            companion = (path.parent / relative).resolve()
            if relative.anchor or ".." in relative.parts or not companion.is_relative_to(path.parent.resolve()):
                raise ValueError(f"Invalid companion path: {name}")
            destination = workspace / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(companion, destination)
        NotebookClient(
            notebook, kernel_name=kernel, timeout=60, allow_errors=True, record_timing=False,
            resources={"metadata": {"path": directory}},
        ).execute()

    if answers:
        notebook.cells.pop(0)

    for number, cell in enumerate(notebook.cells, 1):
        if cell.cell_type != "code" or not cell.source.strip():
            continue
        errors = [output for output in cell.outputs if output.output_type == "error"]
        expected = "raises-exception" in cell.metadata.get("tags", [])
        if errors and not expected:
            error = errors[0]
            raise ValueError(f"Cell {number}: {error.ename}: {error.evalue}")
        if expected and not errors:
            raise ValueError(f"Cell {number}: expected an exception")
        if not cell.outputs:
            cell.outputs = [no_output_result(language)]
    return notebook


def save(path, notebook):
    with NamedTemporaryFile(dir=path.parent, suffix=".ipynb", delete=False) as staged:
        result = Path(staged.name)
    try:
        nbformat.write(notebook, result)
        subprocess.run([sys.executable, "-m", "nbstripout", "--keep-output", "--", str(result)], check=True)
        result.replace(path)
    finally:
        result.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--kernel", default="python3")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()

    course = ROOT / "course"
    paths = set()
    for path in args.paths:
        path = path.resolve()
        if not path.is_relative_to(course) or not path.exists():
            parser.error(f"Expected a file or directory under {course}: {path}")
        paths.update(path.rglob("*.ipynb") if path.is_dir() else [path])
    if not paths or args.jobs < 1:
        parser.error("Select at least one notebook and one worker")

    def run(path):
        try:
            language = path.relative_to(course).parts[0]
            if language not in LANGUAGES or path.suffix != ".ipynb":
                raise ValueError("Expected a course notebook")
            save(path, execute(path, language, args.kernel))
        except Exception as error:
            return f"{path.relative_to(ROOT)}: {error}"
        return None

    errors = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for error in pool.map(run, sorted(paths)):
            if error:
                errors.append(error)
                print(error, file=sys.stderr)
    print(f"Saved execution results for {len(paths) - len(errors)} notebooks.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
