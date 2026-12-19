import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urlsplit

import nbformat
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/course.py"
FIRST = "01-basico/01-introducao/01-example"
SECOND = "01-basico/01-introducao/02-example"
THIRD = "02-avancado/02-criacionais/example/01-third"
RAW = "https://raw.githubusercontent.com/brunocampos01/understanding-the-python-ecosystem/main"
AUTHOR_LINK = '<a href="https://linkedin.com/in/brunocampos01/">brunocampos01</a>'
CONTINUE_LINK = re.compile(r'<a\b[^>]*\bcourse-lesson-continue\b[^>]*>')
RENDERED_CELL = re.compile(r'<div id="[^"]+" class="cell(?: [^"]*)?"[^>]*>')


def notebook(tree, language, slug, title, contents="", code="print(1)", tags=()):
    path = tree / language / (slug + ".ipynb")
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell(f"# {title}\n\n{contents}"),
        nbformat.v4.new_code_cell(
            code, metadata={"tags": list(tags)},
            outputs=[nbformat.v4.new_output("stream", name="stdout", text="saved-output\n")],
        ),
    ])
    nbformat.write(doc, path)
    subprocess.run([sys.executable, "-m", "nbstripout", "--keep-output", str(path)], check=True)
    return path


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def build(tree, site, *languages, asset_ref="main"):
    args = ["build", "--content", tree, "--output", site, "--asset-ref", asset_ref]
    if languages:
        args.extend(["--languages", *languages])
    result = run(*args)
    return result, json.loads((site / "course-report.json").read_text(encoding="utf-8"))


def page(site, slug):
    return (site / slug / "index.html").read_text(encoding="utf-8")


def assert_local_assets(site, asset_base=RAW):
    def check(url):
        assert not urlsplit(url).netloc or url.startswith(asset_base + "/course/"), (file, url)

    class AssetParser(HTMLParser):
        def handle_starttag(self, tag, attributes):
            attrs = dict(attributes)
            for name in ("src", "poster"):
                if value := attrs.get(name):
                    check(value)
            if tag == "link" and attrs.get("rel") in {
                "stylesheet", "preload", "preconnect", "dns-prefetch", "icon",
            }:
                check(attrs.get("href", ""))

    for file in site.rglob("*.html"):
        AssetParser().feed(file.read_text(encoding="utf-8"))
    for file in site.rglob("*.css"):
        for url in re.findall(r"""url\(\s*['"]?([^'")\s]+)""", file.read_text(encoding="utf-8")):
            check(url)


def test_multilingual_course(tmp_path):
    tree, site = tmp_path / "content", tmp_path / "site"
    first = notebook(tree, "pt-BR", FIRST, "Primeira aula",
                     "[Próxima](02-example.ipynb) e $x^2$.\n\n```mermaid\nflowchart LR\n  A --> B\n```",
                     "raise RuntimeError('never executed by the build')")
    second = notebook(tree, "pt-BR", SECOND, "Segunda aula")
    figure = Path(THIRD).parent / "figure.svg"
    image = f"course/pt-BR/{figure.as_posix()}"
    notebook(tree, "pt-BR", THIRD, "Terceira aula", f"![Figura]({RAW}/{image})")
    (tree / "pt-BR" / figure).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
    current = notebook(tree, "en", FIRST, "First lesson")
    outdated = notebook(tree, "en", SECOND, "Second lesson")
    assert run("stamp", first, current).returncode == 0
    assert run("stamp", second, outdated).returncode == 0
    contents = nbformat.read(first, as_version=4)
    contents.cells[-1].outputs[0].text = "different saved-output\n"
    nbformat.write(contents, first)
    contents = nbformat.read(second, as_version=4)
    contents.cells[-1].source = "value = 2"
    contents.cells[-1].outputs = [nbformat.v4.new_output(
        "display_data", data={"text/plain": "Executada sem saída."}, metadata={"course_no_output": True},
    )]
    nbformat.write(contents, second)

    revision = "0123456789abcdef0123456789abcdef01234567"
    result, problems = build(tree, site, "pt-BR", "en", "es-419", asset_ref=revision)
    assert result.returncode == 0, result.stdout + result.stderr
    assert [(p["code"], p["path"], p["severity"]) for p in problems] == [
        ("outdated-translation", SECOND + ".ipynb", "info"),
    ]
    original = page(site, FIRST)
    translated = page(site, f"en/{FIRST}")
    fallback = page(site, f"en/{THIRD}")
    spanish = page(site, f"es/{FIRST}")
    assert 'lang="pt-BR"' in original
    assert 'lang="en"' in translated
    assert 'lang="es-419"' in spanish
    for document in (original, translated, spanish):
        assert re.search(r'<body\b[^>]*\bclass="[^"]*\bquarto-dark\b', document)
        assert 'data-mode="light"' in document
    for homepage, locale, lesson, credit in (
        ("", "pt-BR", original, "Feito por"),
        ("en", "en", translated, "Made by"),
        ("es", "es-419", spanish, "Hecho por"),
    ):
        home = page(site, homepage)
        assert f"{credit} {AUTHOR_LINK}" in home
        assert f"{credit} {AUTHOR_LINK}" in lesson
        assert 'id="course-print"' in home
        assert 'src="course-home.js"' in home
        assert (site / homepage / "course-home.js").is_file()
        header = home.split("</header>", 1)[0]
        assert 'href="/understanding-the-python-ecosystem/es/"' in header
        assert f'lang="{locale}" hreflang="{locale}" aria-current="page"' in header
        assert 'class="navbar-toggler"' not in header
        prefix = homepage + "/" if homepage else ""
        assert f'action="/understanding-the-python-ecosystem/{prefix}busca/"' in header
        assert 'aria-controls="course-search-suggestions"' in header
        assert f'src="/understanding-the-python-ecosystem/{prefix}course-search.js"' in header
        search = page(site, prefix + "busca")
        assert "<title>index " not in search
        assert 'type="search"' in search
        assert 'name="scope" value="lessons"' in search
        assert 'name="scope" value="content"' in search
        assert search.count("course-search.js") == 1
        index_path = site / homepage / "course-search-index.json"
        docs = json.loads(index_path.read_text(encoding="utf-8"))
        assert [entry["route"] for entry in docs] == [FIRST + "/", SECOND + "/", THIRD + "/"]
        assert docs[0]["language"] == ("en" if locale == "en" else "pt-BR")
        assert docs[0]["title"] == ("First lesson" if locale == "en" else "Primeira aula")
        contents = [fragment for doc in docs for fragment in doc["fragments"]]
        assert any(fragment["anchor"] and "print(1)" in fragment["text"] for fragment in contents)
        assert all("saved-output" not in fragment["text"] and "Colab" not in fragment["text"] for fragment in contents)
        assert "quarto-reader-toggle" in header
        assert 'src="course-cover.webp"' in home
        assert "favicon.png" in home
        assert (site / homepage / "favicon.png").is_file()
        assert 'https://github.com/brunocampos01/teoria-da-computacao' in home
        assert f'href="/understanding-the-python-ecosystem/{homepage + "/" if homepage else ""}{FIRST}/"' in home
        assert "🐍" in lesson
    assert "Las lecciones que aún no se han traducido" in page(site, "es")
    assert "Ejecutada sin salida." in page(site, f"es/{SECOND}")
    assert "<math " in original
    assert "mermaid" in original and "flowchart LR" in original
    assert "saved-output" in original
    assert original.index("Primeira aula</span>") < original.index("Segunda aula</span>")
    assert f"/understanding-the-python-ecosystem/{SECOND}/" in original
    assert "First lesson" in translated
    assert "translation may be outdated" not in translated
    assert "translation may be outdated" in page(site, f"en/{SECOND}")
    assert "reading the original in Portuguese" in fallback
    assert "todavía no se ha traducido" in spanish
    assert f"/understanding-the-python-ecosystem/en/{FIRST}/" in original.split("</header>", 1)[0]
    assert f"/understanding-the-python-ecosystem/en/{FIRST}/" not in original.split("<main", 1)[1]
    assert f"/understanding-the-python-ecosystem/es/{THIRD}/" in fallback
    assert f"/blob/main/course/pt-BR/{THIRD}.ipynb" in fallback
    assert f"/blob/main/course/en/{FIRST}.ipynb" in translated
    assert f"/blob/main/course/pt-BR/{FIRST}.ipynb" in original
    for document, href, label in (
        (original, f"/understanding-the-python-ecosystem/{SECOND}/", "Próxima aula"),
        (translated, f"/understanding-the-python-ecosystem/en/{SECOND}/", "Next lesson"),
        (spanish, f"/understanding-the-python-ecosystem/es/{SECOND}/", "Siguiente lección"),
    ):
        continuation = CONTINUE_LINK.search(document)
        assert continuation and f'href="{href}"' in continuation[0]
        assert 'rel="next"' in continuation[0]
        assert document[continuation.end():].startswith(f"{label}</a>")
        assert document.count('class="btn btn-primary course-colab"') == 1
    last_link = CONTINUE_LINK.search(fallback)
    assert last_link and 'href="/understanding-the-python-ecosystem/en/"' in last_link[0]
    assert 'rel="next"' not in last_link[0]
    preview_assets = RAW.removesuffix("main") + revision
    assert f"{preview_assets}/{image}" in fallback
    assert_local_assets(site, preview_assets)


def test_problem_report(tmp_path):
    tree, site = tmp_path / "content", tmp_path / "site"
    bad_path = "01-basico/01-introducao/Bad_Slug"
    assets = "\n\n".join([
        "[Missing lesson](no-lesson.ipynb)",
        "[Missing companion](example.csv)",
        "![External](https://example.org/image.png)",
        f"![Missing]({RAW}/course/pt-BR/no-image.png)",
    ])
    notebook(tree, "pt-BR", FIRST, "Tagged SyntaxError", code="if", tags=["raises-exception"])
    broken = notebook(tree, "pt-BR", bad_path, "Broken", assets, "if")
    contents = nbformat.read(broken, as_version=4)
    contents.cells[-1].execution_count = 3
    contents.cells[-1].outputs = []
    nbformat.write(contents, broken)
    notebook(tree, "en", FIRST, "Missing stamp")
    result, problems = build(tree, site, "pt-BR", "en")
    assert result.returncode == 1
    assert {(p["code"], p["path"]) for p in problems} == {
        *((code, bad_path + ".ipynb") for code in (
            "bad-slug", "broken-lesson-link", "compile", "external-image",
            "missing-companion", "missing-image", "missing-output", "unnormalized",
        )),
        ("missing-hash", FIRST + ".ipynb"),
    }


@pytest.mark.slow
def test_real_course(tmp_path):
    tree = ROOT / "course"
    site = Path(os.environ.get("COURSE_TEST_SITE", tmp_path / "site"))
    asset_ref = os.environ.get("COURSE_ASSET_REF", "main")
    result, problems = build(tree, site, asset_ref=asset_ref)
    assert result.returncode == 0, result.stdout + result.stderr
    assert all(problem["severity"] == "info" for problem in problems)
    lessons = sorted(path.relative_to(tree / "pt-BR") for path in (tree / "pt-BR").rglob("*.ipynb"))
    next_lessons = dict(zip(lessons, lessons[1:]))
    for source in lessons:
        slug = source.with_suffix("").as_posix()
        portuguese_page = page(site, slug)
        english_page = page(site, f"en/{slug}")
        spanish_page = page(site, f"es/{slug}")
        assert f'href="/understanding-the-python-ecosystem/en/{slug}/"' in portuguese_page
        assert f'href="/understanding-the-python-ecosystem/es/{slug}/"' in portuguese_page
        assert 'lang="en"' in english_page
        assert 'lang="es-419"' in spanish_page
        next_lesson = next_lessons.get(source)
        next_slug = next_lesson.with_suffix("").as_posix() + "/" if next_lesson else ""
        documents = (
            ("", "pt-BR", portuguese_page),
            ("en/", "en", english_page),
            ("es/", "es-419", spanish_page),
        )
        for prefix, locale, document in documents:
            assert "/discussions/categories/q-a" in document
            assert AUTHOR_LINK in document
            continuation = CONTINUE_LINK.search(document)
            assert continuation and f'href="/understanding-the-python-ecosystem/{prefix}{next_slug}"' in continuation[0]
            assert ('rel="next"' in continuation[0]) == bool(next_lesson)
            assert document.count('class="btn btn-primary course-colab"') == 1
            lesson_content = document.split("</main>", 1)[0]
            rendered_cells = RENDERED_CELL.split(lesson_content)[1:]
            notebook_path = tree / locale / source
            if not notebook_path.is_file():
                notebook_path = tree / "pt-BR" / source
            github = "brunocampos01/understanding-the-python-ecosystem"
            assert f"https://colab.research.google.com/github/{github}/blob/main/{notebook_path.relative_to(ROOT).as_posix()}" in document
            for license_file in ("LICENSE", "LICENSE-CODE"):
                assert f"https://github.com/{github}/blob/main/course/{license_file}" in document
            notebook = nbformat.read(notebook_path, as_version=4)
            assert len(rendered_cells) == sum(cell.cell_type == "code" for cell in notebook.cells), (prefix, slug)
            for number, cell in enumerate(rendered_cells, 1):
                assert 'class="cell-output ' in cell, (prefix, slug, number)
        translated = (tree / "en" / source).is_file()
        spanish_translated = (tree / "es-419" / source).is_file()
        if source.parts[0] == "01-basico" or source.parts[:2] == ("02-avancado", "08-ecossistema-python"):
            assert translated, f"Missing English translation: {source}"
            assert spanish_translated, f"Missing Spanish translation: {source}"
        if translated:
            assert "reading the original in Portuguese" not in english_page
            assert f"/blob/main/course/en/{source.as_posix()}" in english_page
        else:
            assert "reading the original in Portuguese" in english_page
            assert f"/blob/main/course/pt-BR/{source.as_posix()}" in english_page
        if spanish_translated:
            assert "Estás leyendo el original en portugués" not in spanish_page
            assert f"/blob/main/course/es-419/{source.as_posix()}" in spanish_page
        else:
            assert "Estás leyendo el original en portugués" in spanish_page
            assert f"/blob/main/course/pt-BR/{source.as_posix()}" in spanish_page
    assert_local_assets(site, RAW.removesuffix("main") + quote(asset_ref))


def test_tracking_dry_run(tmp_path):
    script = ROOT / "tools/track_translations.py"
    report = tmp_path / "course-report.json"
    report.write_text(json.dumps([
        {"code": "outdated-translation", "language": "en", "path": FIRST + ".ipynb"},
    ]), encoding="utf-8")
    command = [sys.executable, "-X", "utf8", str(script), str(report)]
    current = subprocess.check_output(command, text=True, encoding="utf-8")
    assert f"/blob/main/course/en/{FIRST}.ipynb" in current
    assert f"/blob/main/course/pt-BR/{FIRST}.ipynb" in current
    report.write_text("[]", encoding="utf-8")
    assert "Close the tracking issue" in subprocess.check_output(command, text=True, encoding="utf-8")
