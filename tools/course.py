"""Validate the Course and render its saved notebook outputs with Quarto."""

import argparse
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit

import nbformat
import yaml

from course_home import render_home, section_title
from course_search import SEARCH, header_search, lesson_fragments, search_page


ROOT = Path(__file__).resolve().parents[1]
REPO = "brunocampos01/understanding-the-python-ecosystem"
GITHUB = f"https://github.com/{REPO}"
AUTHOR_LINKEDIN = "https://linkedin.com/in/brunocampos01/"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
SITE_PLACEHOLDER = "https://course-address.invalid"
CURRENT_ROUTE = "course-current-page-placeholder/"
ORIGINAL = "pt-BR"
LANGUAGES = {
    ORIGINAL: {
        "prefix": "", "name": "Português", "title": "Curso de Python",
        "colab": "Abrir no Colab", "text": "Texto", "code": "Código",
        "next_lesson": "Próxima aula", "course_home": "Voltar ao início do curso",
        "no_output": "Executada sem saída.",
        "made_by": "Feito por",
        "language_menu": "Idiomas do curso", "sidebar_toggle": "Mostrar ou ocultar o menu de aulas",
        "questions": "Dúvidas", "category": "q-a",
    },
    "en": {
        "prefix": "en/", "name": "English", "title": "Python Course",
        "colab": "Open in Colab", "text": "Text", "code": "Code",
        "next_lesson": "Next lesson", "course_home": "Back to the course home",
        "no_output": "Executed without output.",
        "made_by": "Made by",
        "language_menu": "Course languages", "sidebar_toggle": "Show or hide the lesson menu",
        "questions": "Questions", "category": "q-a",
        "fallback": "This lesson hasn't been translated yet. You're reading the original in Portuguese.",
        "outdated": "This translation may be outdated.",
        "original": "See the original.",
    },
    "es-419": {
        "prefix": "es/", "name": "Español", "title": "Curso de Python",
        "colab": "Abrir en Colab", "text": "Texto", "code": "Código",
        "next_lesson": "Siguiente lección", "course_home": "Volver al inicio del curso",
        "no_output": "Ejecutada sin salida.",
        "made_by": "Hecho por",
        "language_menu": "Idiomas del curso", "sidebar_toggle": "Mostrar u ocultar el menú de lecciones",
        "questions": "Preguntas", "category": "q-a",
        "fallback": "Esta lección todavía no se ha traducido. Estás leyendo el original en portugués.",
        "outdated": "Es posible que esta traducción esté desactualizada.",
        "original": "Ver el original.",
    },
}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)\s*$", re.MULTILINE)
LINK = re.compile(r'(!?\[[^\]\n]*\]\(<?)([^\s)>]+)(>?[^)\n]*\))')
IMAGE = re.compile(r'''(<img\b[^>]*?\bsrc\s*=\s*["'])([^"']+)(["'])''', re.I)
MERMAID = re.compile(r"^(`{3,})mermaid[ \t]*$", re.MULTILINE)
PUBLISHED = (ORIGINAL, "en", "es-419")


def source_hash(notebook):
    cells = [[cell.cell_type, cell.source] for cell in notebook.cells]
    source = json.dumps(cells, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def no_output_result(language):
    return nbformat.v4.new_output(
        "display_data", data={"text/plain": LANGUAGES[language]["no_output"]},
        metadata={"course_no_output": True},
    )


def read_notebook(path):
    errors = {}
    notebook = nbformat.read(path, as_version=4, capture_validation_error=errors)
    if "ValidationError" in errors:
        raise ValueError(errors["ValidationError"].message)
    return notebook


def notebook_title(notebook):
    for cell in notebook.cells:
        if cell.cell_type == "markdown" and (heading := HEADING.search(cell.source)):
            return heading.group(1)
    raise ValueError("the notebook has no Markdown heading")


def route(path):
    return path.with_suffix("").as_posix() + "/"


def notebook_url(language, path):
    return f"course/{language}/{quote(path.as_posix())}"


class CourseBuild:
    def __init__(self, content, output, languages, base_path, asset_ref="main"):
        self.content = content
        self.output = output
        self.languages = languages
        self.base_path = "/" + base_path.strip("/") + "/" if base_path.strip("/") else "/"
        self.asset_base = f"https://raw.githubusercontent.com/{REPO}/{quote(asset_ref)}/"
        self.names = json.loads((ROOT / "tools/names.json").read_text(encoding="utf-8"))
        self.projects = json.loads((ROOT / "tools/academic-projects.json").read_text(encoding="utf-8"))
        self.problems = []

    def problem(self, code, language, path, detail, severity="error"):
        self.problems.append({
            "code": code, "language": language, "path": path.as_posix(),
            "detail": detail, "severity": severity,
        })

    def address(self, language, path=""):
        # Quarto resolves root-relative links inside its own language project.
        # Keep cross-project links intact until the language builds are combined.
        return SITE_PLACEHOLDER + self.base_path + LANGUAGES[language]["prefix"] + path

    def read_tree(self, language):
        tree = {}
        directory = self.content / language
        for file in sorted(directory.rglob("*.ipynb")):
            path = file.relative_to(directory)
            if any(not SLUG.fullmatch(part) for part in path.with_suffix("").parts):
                self.problem("bad-slug", language, path, "Use lowercase ASCII slugs with hyphens.")
            try:
                notebook = read_notebook(file)
                notebook_title(notebook)
            except (ValueError, nbformat.reader.NotJSONError) as error:
                self.problem("render", language, path, str(error))
                continue
            tree[path] = notebook
            for number, cell in enumerate(notebook.cells, 1):
                if cell.cell_type != "code" or not cell.source.strip():
                    continue
                expected = "raises-exception" in cell.metadata.get("tags", [])
                if not expected:
                    try:
                        compile(cell.source, str(path), "exec")
                    except SyntaxError as error:
                        self.problem("compile", language, path, f"Cell {number}: {error.msg}")
                if not cell.outputs:
                    self.problem("missing-output", language, path, f"Cell {number}: save the execution result.")
                if not expected and any(output.output_type == "error" for output in cell.outputs):
                    self.problem("unexpected-output-error", language, path, f"Cell {number}: unexpected exception.")
            for name in notebook.metadata.get("course_companions", []):
                if not self.asset_exists(language, (path.parent / name).as_posix()):
                    self.problem("missing-companion", language, path, name)
        files = list(tree)
        for offset in range(0, len(files), 24):
            batch = files[offset:offset + 24]
            normalized = subprocess.run(
                [sys.executable, "-m", "nbstripout", "--keep-output", "--verify", "--",
                 *[str(path) for path in batch]],
                cwd=directory, capture_output=True, text=True, encoding="utf-8",
            )
            unnormalized = "Dry run: would have stripped "
            for line in normalized.stdout.splitlines():
                if line.startswith(unnormalized):
                    path = Path(line.removeprefix(unnormalized))
                    self.problem("unnormalized", language, path, "Run nbstripout --keep-output.")
            if normalized.returncode and unnormalized not in normalized.stdout:
                self.problem("unnormalized", language, batch[0], normalized.stderr.strip())
        return tree

    def asset_exists(self, language, relative):
        folder = (self.content / language).resolve()
        file = (folder / unquote(relative)).resolve()
        return file.is_relative_to(folder) and file.is_file()

    def image_target(self, target, language, path):
        if not target.startswith(RAW + "course/"):
            self.problem("external-image", language, path, target)
            if not urlsplit(target).scheme and not self.asset_exists(
                language, (path.parent / target).as_posix()
            ):
                self.problem("missing-image", language, path, target)
            return target
        asset_language, _, relative = urlsplit(target).path.split("/course/", 1)[1].partition("/")
        if asset_language not in LANGUAGES or not self.asset_exists(asset_language, relative):
            self.problem("missing-image", language, path, target)
        return self.asset_base + target.removeprefix(RAW)

    def link_target(self, target, language, source_language, path, originals):
        if target.startswith(RAW + "course/"):
            asset_language, _, relative = urlsplit(target).path.split("/course/", 1)[1].partition("/")
            if asset_language not in LANGUAGES or not self.asset_exists(asset_language, relative):
                self.problem("missing-companion", source_language, path, target)
            return self.asset_base + target.removeprefix(RAW)
        link = urlsplit(target)
        if link.scheme or link.netloc or not link.path:
            return target
        relative = posixpath.normpath((path.parent / unquote(link.path)).as_posix())
        if relative.endswith(".ipynb"):
            lesson = Path(relative)
            if lesson not in originals:
                self.problem("broken-lesson-link", source_language, path, target)
            return self.address(language, route(lesson)) + ("#" + link.fragment if link.fragment else "")
        if self.asset_exists(source_language, relative):
            return self.asset_base + notebook_url(source_language, Path(relative))
        self.problem("missing-companion", source_language, path, target)
        return target

    def section_label(self, language, slug):
        title = self.names[language].get(slug, re.sub(r"^\d+-", "", slug).replace("-", " ").title())
        return section_title(slug, title)

    def sidebar(self, titles, language, prefix=PurePosixPath(), depth=0):
        items = []
        for name in sorted({path.parts[depth] for path in titles}):
            path = prefix / name
            children = {p: title for p, title in titles.items() if p.parts[depth] == name}
            if path.suffix == ".ipynb":
                items.append({"text": titles[Path(path)], "href": route(path) + "index.ipynb"})
            else:
                items.append({"section": self.section_label(language, name),
                              "contents": self.sidebar(children, language, path, depth + 1)})
        return items

    def footer(self, labels):
        return (
            f'{labels["made_by"]} [brunocampos01]({AUTHOR_LINKEDIN}) · '
            f'{labels["text"]}: [CC BY-SA 4.0]({GITHUB}/blob/main/course/LICENSE) · '
            f'{labels["code"]}: [MIT]({GITHUB}/blob/main/course/LICENSE-CODE) · '
            f'[GitHub]({GITHUB}) · [{labels["questions"]}]({GITHUB}/discussions/categories/{labels["category"]})'
        )

    def stage_lesson(self, project, language, path, notebook, originals, source_language, notice, next_path):
        title = notebook_title(notebook)
        titled = False
        for cell in notebook.cells:
            if cell.cell_type == "code":
                cell.outputs = [
                    no_output_result(language) if output.get("metadata", {}).get("course_no_output") else output
                    for output in cell.outputs
                ]
            if cell.cell_type != "markdown":
                continue
            if not titled and HEADING.search(cell.source):
                cell.source = HEADING.sub("", cell.source, count=1).lstrip("\n")
                titled = True

            def replace_link(match):
                opening, target, closing = match.groups()
                if opening.startswith("!"):
                    target = self.image_target(target, source_language, path)
                else:
                    target = self.link_target(target, language, source_language, path, originals)
                return opening + target + closing

            cell.source = LINK.sub(replace_link, cell.source)
            cell.source = IMAGE.sub(
                lambda m: m[1] + self.image_target(m[2], source_language, path) + m[3], cell.source
            )
            cell.source = MERMAID.sub(r"\1{mermaid}", cell.source)
        labels = LANGUAGES[language]
        colab = "https://colab.research.google.com/github/" + REPO + "/blob/main/" + notebook_url(
            source_language, path
        )
        page = {"title": title}
        metadata = "---\n" + yaml.safe_dump(page, allow_unicode=True) + "---"
        opening = (
            '```{=html}\n'
            f'<a class="btn btn-primary course-colab" href="{escape(colab)}">{labels["colab"]}</a>\n'
            '```'
        )
        if notice:
            opening += f"\n\n::: {{.callout-note .course-translation-notice appearance=\"simple\"}}\n{notice}\n:::"
        notebook.cells[:0] = [nbformat.v4.new_markdown_cell(metadata), nbformat.v4.new_markdown_cell(opening)]
        if next_path is None:
            destination_label = labels["course_home"]
            destination_url = self.address(language)
            next_relation = ""
        else:
            destination_label = labels["next_lesson"]
            destination_url = self.address(language, route(next_path))
            next_relation = ' rel="next"'
        navigation = (
            '<div class="course-lesson-navigation">\n'
            f'<a class="btn btn-outline-primary course-lesson-continue" href="{escape(destination_url)}"'
            f'{next_relation}>{destination_label}</a>\n'
            '</div>'
        )
        notebook.cells.append(nbformat.v4.new_markdown_cell(navigation))
        destination = project / path.with_suffix("") / "index.ipynb"
        destination.parent.mkdir(parents=True, exist_ok=True)
        nbformat.write(notebook, destination)

    def render(self, language, originals, translations):
        from copy import deepcopy

        labels = LANGUAGES[language]
        with tempfile.TemporaryDirectory(prefix="curso-python-") as temporary:
            project = Path(temporary)
            titles = {}
            search_index = {}
            lesson_paths = sorted(originals)
            next_lessons = dict(zip(lesson_paths, lesson_paths[1:]))
            for path in lesson_paths:
                original = originals[path]
                source_language = ORIGINAL
                notebook = original
                notice = ""
                if language != ORIGINAL:
                    if path in translations:
                        notebook = translations[path]
                        source_language = language
                        recorded = notebook.metadata.get("original_hash")
                        if not recorded:
                            self.problem("missing-hash", language, path, "Stamp this Translation.")
                        elif recorded != source_hash(original):
                            self.problem("outdated-translation", language, path, "Original changed.", "info")
                            href = self.address(ORIGINAL, route(path))
                            notice = f'{labels["outdated"]} [{labels["original"]}]({href})'
                    else:
                        notice = labels["fallback"]
                titles[path] = notebook_title(notebook)
                search_index[path.with_suffix("") / "index.html"] = {
                    "route": route(path), "title": titles[path], "language": source_language,
                    "topics": [self.section_label(language, name) for name in path.parts[:-1]],
                }
                self.stage_lesson(
                    project, language, path, deepcopy(notebook), originals, source_language, notice,
                    next_lessons.get(path),
                )
            navbar = {"tools": [{
                "icon": "search", "text": SEARCH[language]["title"], "href": self.address(language, "busca/"),
            }]}
            if len(self.languages) > 1:
                navbar["collapse"] = False
                navbar["right"] = [{
                    "text": labels["name"], "icon": "translate", "aria-label": labels["language_menu"],
                    "menu": [{"text": LANGUAGES[locale]["name"], "href": self.address(locale, CURRENT_ROUTE)}
                             for locale in self.languages],
                }]
            settings = {
                "project": {"type": "website", "output-dir": "_site",
                            "resources": ["course-home.js", "course-search.js", "course-cover.webp", "favicon.png"]},
                "lang": language,
                "language": {
                    "toggle-reader-mode": labels["sidebar_toggle"],
                    "toggle-sidebar": labels["sidebar_toggle"],
                },
                "execute": {"enabled": False},
                "format": {"html": {
                    "theme": {"dark": ["course-layout.scss", "course-dark.scss"], "light": "course-layout.scss"},
                    "css": "course.css", "html-math-method": "mathml", "code-copy": True,
                }},
                "website": {
                    "title": labels["title"],
                    "favicon": "favicon.png",
                    "reader-mode": True,
                    "navbar": navbar,
                    "search": False,
                    "sidebar": {"style": "docked", "collapse-level": 2,
                                "contents": self.sidebar(titles, language)},
                    "page-footer": self.footer(labels),
                },
            }
            (project / "_quarto.yml").write_text(
                yaml.safe_dump(settings, allow_unicode=True, sort_keys=False), encoding="utf-8",
            )
            first_lessons = {}
            for path in originals:
                first_lessons.setdefault(path.parts[0], path)
            modules = [(self.section_label(language, name), self.address(language, route(path)))
                       for name, path in first_lessons.items()]
            home_content = render_home(
                language, modules, self.projects, GITHUB.rsplit("/", 1)[0],
            )
            homepage = f'---\ntitle: {labels["title"]}\n---\n\n```{{=html}}\n{home_content}\n```\n'
            (project / "index.qmd").write_text(homepage, encoding="utf-8")
            search_directory = project / "busca"
            search_directory.mkdir()
            (search_directory / "index.qmd").write_text(search_page(language), encoding="utf-8")
            for asset in ("course.css", "course-layout.scss", "course-dark.scss", "course-home.js", "course-search.js",
                          "assets/course-cover.webp", "assets/favicon.png"):
                source = ROOT / "tools" / asset
                shutil.copyfile(source, project / source.name)
            command = os.environ.get("QUARTO", "quarto")
            process = subprocess.run(
                [command, "render"], cwd=project, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
            )
            if process.returncode:
                self.problem("render", language, Path("."), process.stderr.strip() or process.stdout.strip())
            built = project / "_site"
            for path in originals:
                if not (built / path.with_suffix("") / "index.html").is_file():
                    self.problem("render", language, path, "Quarto did not produce a page.")
            if built.exists():
                for document in built.rglob("*.html"):
                    content = document.read_text(encoding="utf-8")
                    relative = document.relative_to(built)
                    if relative in search_index:
                        search_index[relative]["fragments"] = lesson_fragments(content)
                    if SITE_PLACEHOLDER in content:
                        search_link = re.escape(self.address(language, "busca/"))
                        content = re.sub(
                            rf'<a href="{search_link}"[^>]*class="quarto-navigation-tool[^"]*"[^>]*>.*?</a>',
                            lambda _: header_search(language, self.base_path + labels["prefix"]),
                            content,
                            count=1,
                            flags=re.DOTALL,
                        )
                        for locale in self.languages:
                            href = self.address(locale, CURRENT_ROUTE)
                            link = f'<a class="dropdown-item" href="{href}"'
                            current = ' aria-current="page"' if locale == language else ""
                            content = content.replace(link, f'{link} lang="{locale}" hreflang="{locale}"{current}')
                        location = relative.parent
                        page_route = location.as_posix() + "/" if location.parts else ""
                        content = content.replace(CURRENT_ROUTE, page_route).replace(SITE_PLACEHOLDER, "")
                        document.write_text(content, encoding="utf-8")
                (built / "course-search-index.json").write_text(
                    json.dumps(list(search_index.values()), ensure_ascii=False, separators=(",", ":")),
                    encoding="utf-8",
                )
                destination = self.output / labels["prefix"]
                shutil.copytree(built, destination, dirs_exist_ok=True)

    def build(self):
        originals = self.read_tree(ORIGINAL)
        if not originals:
            self.problem("empty-course", ORIGINAL, Path("."), "No Original Lessons were found.")
        for language in self.languages:
            translations = {} if language == ORIGINAL else self.read_tree(language)
            for path in translations.keys() - originals.keys():
                self.problem("missing-original", language, path, "There is no matching Original.")
            if originals:
                try:
                    self.render(language, originals, translations)
                except OSError as error:
                    self.problem("render", language, Path("."), str(error))
        self.problems.sort(key=lambda item: (item["language"], item["path"], item["code"], item["detail"]))
        self.output.mkdir(parents=True, exist_ok=True)
        report = self.output / "course-report.json"
        report.write_text(json.dumps(self.problems, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for problem in self.problems:
            detail = problem["detail"]
            print(f'{problem["severity"]} {problem["language"]}/{problem["path"]} [{problem["code"]}] {detail}')
        status = sum(item["severity"] == "error" for item in self.problems)
        print(f"{status} build errors. Report: {report}")
        return bool(status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    build = actions.add_parser("build")
    build.add_argument("--content", type=Path, default=ROOT / "course")
    build.add_argument("--output", type=Path, default=ROOT / "site")
    build.add_argument("--languages", nargs="+", choices=LANGUAGES, default=PUBLISHED)
    build.add_argument("--base-path", default="/understanding-the-python-ecosystem/")
    build.add_argument("--asset-ref", default="main", help="Git ref for assets linked by the rendered pages.")
    stamp = actions.add_parser("stamp")
    stamp.add_argument("original", type=Path)
    stamp.add_argument("translation", type=Path)
    args = parser.parse_args()
    if args.action == "stamp":
        notebook = read_notebook(args.translation)
        notebook.metadata.original_hash = source_hash(read_notebook(args.original))
        nbformat.write(notebook, args.translation)
        return
    return CourseBuild(
        args.content, args.output, tuple(dict.fromkeys(args.languages)), args.base_path, args.asset_ref,
    ).build()


if __name__ == "__main__":
    raise SystemExit(main())
