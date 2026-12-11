# Zensical, one build per language, and our own fallback script

The site is built with Zensical, the successor of Material for MkDocs by the same team, which shows the stored outputs of each `.ipynb` without executing it. Each language is a separate build, linked by Zensical's language switcher, and a small script of our own fills every missing Translation with its Original plus a notice, because no candidate offers a fallback that works with notebooks. We chose a beta tool on purpose: v1 is PT-BR only and needs no multilingual features, and Zensical plans to be stable before the first Translation ships.

## Considered Options

- **Material for MkDocs + mkdocs-static-i18n**: the only built-in fallback, but Material is inactive and reaches end of life in May 2027, the i18n plugin is frozen, and its open issue #198 reports it incompatible with mkdocs-jupyter.
- **Quarto**: stable, but multilingual sites need an R package and have no fallback, and its search does no stemming, which is weaker for Portuguese. It is plan B if Zensical's notebook support is still unreleased when the build starts.
- **Jupyter Book 2 / MyST**: no multilingual support and no pt-BR interface.

## Consequences

- The fallback script is ours to maintain.
- Status when we decided (2026-12-11): Zensical 0.1.6 (beta); its notebook support was merged that day and was not in a release yet.
