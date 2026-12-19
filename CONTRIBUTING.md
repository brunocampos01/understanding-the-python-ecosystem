# Contributing

For ecosystem examples, run `python -m unittest discover -v`. The steps below cover the course.

Open an issue before writing a new Lesson so we can agree on its scope. Send
small fixes directly as pull requests. Apply fixes to the Brazilian Portuguese
Original in `course/pt-BR` and report any affected Translations in the PR.
The author reviews contributions. CI must pass before a PR can merge.

## Build and check

Install Python 3.13 and Quarto 1.11.9. With Python 3.13 active, run these commands
from the repository root.

```sh
python -m pip install -r requirements-dev.txt
pre-commit install
python tools/course.py build
python -m pytest tests/test_course.py
```

The build writes to `site/` by default and reports problems in
`site/course-report.json`. It renders saved outputs without executing code.
Run each notebook in a clean Python 3.13 kernel before committing. Keep the
saved outputs, tag a cell that intentionally raises an exception with
`raises-exception`, and run `pre-commit run --all-files` to normalize notebooks
with `nbstripout --keep-output`. For an interactive example, save a real run
using sample input and ensure its prompt and response appear in the output.

With Jupyter and a Python 3.13 kernel installed, run
`python tools/save_outputs.py path/to/lesson.ipynb` to refresh the results.
The command records a status for code cells that run without producing output.
For lessons that call `input()`, set the notebook's `course_inputs` metadata to
the sample responses in order. The build validates saved outputs without
starting a kernel.

The workflow builds the site on every PR and on `main`. On `main`, it publishes
when GitHub Pages is enabled with GitHub Actions as the source. While Pages is
disabled, the workflow provides the site in the `production-site` artifact.
GitHub Pages is available on GitHub Free for this public repository.

## Write a Lesson

Use [the Lesson template](templates/lesson.ipynb). Start with a heading, give
enough context to follow each example, and keep the examples short. Put the
notebook in its Module and Topic using a lowercase, ASCII, hyphenated slug and a
number prefix. The slug becomes the Lesson's permanent URL.

Keep each image and companion file beside its Lesson. Reference images through
`https://raw.githubusercontent.com/brunocampos01/understanding-the-python-ecosystem/main/` and the
repository path so they also load in GitHub and Colab. Credit licensed third-party
work in the Lesson. If a Lesson reads an existing companion file, list its name
in the notebook's `course_companions` metadata and use the first code cell to
download it from the same repository URL if it is absent.

Exercises go in the last notebook of each Topic. Present the prompts first,
followed by a solutions section with runnable code and saved outputs. The normal
Course CI checks both parts.

## Translate a Lesson

Mirror the Original's path under `course/en` or `course/es-419`. Translate
prose, comments, strings, and identifiers. Keep the code's structure, adapt
examples when necessary, and run the entire notebook again so the outputs match.
Redraw images with language-specific text as `.drawio.svg`.

```sh
python tools/course.py stamp course/pt-BR/01-basico/03-listas/02-append.ipynb course/en/01-basico/03-listas/02-append.ipynb
pre-commit run --all-files
python tools/course.py build --languages pt-BR en es-419 --output preview
python tools/track_translations.py preview/course-report.json
```

Stamp after comparing the Translation with the current Original. The stamp is
based on cell types and sources. Output-only changes leave it valid. English and
Spanish publication requires author review. Latin American Spanish additionally
requires a fluent reviewer.

See the [glossary](GLOSSARY.md), [architecture decisions](docs/adr/), and
[Code of Conduct](CODE_OF_CONDUCT.md).
