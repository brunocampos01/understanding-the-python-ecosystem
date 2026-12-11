# The Course lives in its own repository

The Course started as a folder (`curso_basico_python_brunocampos01/`) inside `understanding-the-python-ecosystem`, an English repository about the Python ecosystem. We decided to move it to its own repository, `curso-de-python`, published at `https://brunocampos01.github.io/curso-de-python/`, because the two projects serve different audiences (beginners learning the language, in PT-BR, English and Latin American Spanish, vs. developers who want to understand the ecosystem) and the site needs its own build, dependencies, CI, issues and Pages URL.

## Considered Options

- **Publish from the subfolder** with GitHub Actions: less setup, but it mixes two projects, their issues and their tooling, and the Course would share a Pages URL with the ecosystem docs.

## Consequences

- The 116 stars and 20 forks of the old repository do not move. Its README will link to the new site, and a stub `README.md` will stay where the folder was, so old deep links still land somewhere useful.
- The history of the folder moves with it (`git filter-repo --subdirectory-filter`).
