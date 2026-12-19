"""Build a search index from the lesson text and code published by Quarto."""

from html import escape
from html.parser import HTMLParser


SEARCH = {
    "pt-BR": {
        "title": "Busca no curso", "query": "Termo de busca",
        "placeholder": "Ex.: listas, geradores, print()",
        "scope": "Pesquisar em", "all": "Tudo", "lessons": "Aulas", "content": "Conteúdo das aulas",
        "begin": "Digite o título de uma aula, um conceito ou um trecho de código.",
        "empty": "Nenhum resultado. Tente outro termo ou filtro.",
        "loading": "Carregando a busca…", "error": "A busca não carregou. Recarregue a página para tentar de novo.",
        "more": "Mostrar mais resultados", "total": "{count} resultados", "one": "1 resultado",
        "fallback": "Aula em português",
    },
    "en": {
        "title": "Search the course", "query": "Search term",
        "placeholder": "e.g. lists, generators, print()",
        "scope": "Search in", "all": "All", "lessons": "Lessons", "content": "Lesson content",
        "begin": "Enter a lesson title, concept, or piece of code.",
        "empty": "No results. Try another term or filter.",
        "loading": "Loading search…", "error": "Search could not load. Reload the page to try again.",
        "more": "Show more results", "total": "{count} results", "one": "1 result",
        "fallback": "Lesson in Portuguese",
    },
    "es-419": {
        "title": "Buscar en el curso", "query": "Término de búsqueda",
        "placeholder": "Ej.: listas, generadores, print()",
        "scope": "Buscar en", "all": "Todo", "lessons": "Lecciones", "content": "Contenido de las lecciones",
        "begin": "Escribe el título de una lección, un concepto o un fragmento de código.",
        "empty": "No hay resultados. Prueba con otro término o filtro.",
        "loading": "Cargando la búsqueda…", "error": "La búsqueda no se pudo cargar. Recarga la página para reintentar.",
        "more": "Mostrar más resultados", "total": "{count} resultados", "one": "1 resultado",
        "fallback": "Lección en portugués",
    },
}

VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
BLOCKS = frozenset("br dd div dt h1 h2 h3 h4 h5 h6 li p pre td th tr".split())
HEADINGS = frozenset("h2 h3 h4 h5 h6".split())
OMIT_CLASSES = frozenset(("cell-output", "course-colab", "course-lesson-navigation", "course-translation-notice"))


class LessonText(HTMLParser):
    def __init__(self):
        super().__init__()
        first = {"anchor": "", "heading": [], "text": []}
        self.fragments = [first]
        self.stack = [("", first, False)]

    def handle_starttag(self, tag, attributes):
        _, fragment, heading = self.stack[-1]
        attrs = dict(attributes)
        classes = set((attrs.get("class") or "").split())
        if tag in {"header", "script", "style", "button", "svg"} or classes & OMIT_CLASSES:
            fragment = None
        elif fragment is not None:
            anchor = attrs.get("id")
            if anchor and (tag == "section" or "cell" in classes):
                fragment = {"anchor": anchor, "heading": [], "text": []}
                self.fragments.append(fragment)
            heading = heading or tag in HEADINGS
            if tag in BLOCKS:
                fragment["text"].append(" ")
        if tag not in VOID:
            self.stack.append((tag, fragment, heading))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for index in range(len(self.stack) - 1, 0, -1):
            name, fragment, _ = self.stack[index]
            if name == tag:
                if fragment is not None and tag in BLOCKS:
                    fragment["text"].append(" ")
                del self.stack[index:]
                break

    def handle_data(self, data):
        _, fragment, heading = self.stack[-1]
        if fragment is not None:
            fragment["text"].append(data)
            if heading:
                fragment["heading"].append(data)


def lesson_fragments(document):
    main = document.partition("<main ")[2].partition(">")[2].partition("</main>")[0]
    parser = LessonText()
    parser.feed(main)
    parser.close()
    fragments = []
    for entry in parser.fragments:
        text = " ".join("".join(entry["text"]).split())
        if text:
            fragments.append({
                "anchor": entry["anchor"], "section": "".join(entry["heading"]).strip(), "text": text,
            })
    return fragments


def search_page(language):
    labels = SEARCH[language]
    filters = []
    for scope in ("all", "lessons", "content"):
        checked = " checked" if scope == "all" else ""
        filters.append(
            f'<label><input type="radio" name="scope" value="{scope}"{checked}>'
            f'<span>{escape(labels[scope])}</span></label>'
        )
    messages = " ".join(
        f'data-{name}="{escape(labels[name])}"'
        for name in ("begin", "empty", "loading", "error", "more", "total", "one", "fallback")
    )
    return f'''---
title: "{labels["title"]}"
sidebar: false
---

```{{=html}}
<div class="course-search-page" {messages}>
  <form role="search" id="course-search-form">
    <label for="course-search-query">{escape(labels["query"])}</label>
    <input id="course-search-query" name="q" class="form-control" type="search"
      maxlength="160" enterkeyhint="search" autocomplete="off" placeholder="{escape(labels["placeholder"])}" autofocus>
    <fieldset class="course-search-filters">
      <legend class="visually-hidden">{escape(labels["scope"])}</legend>
      {" ".join(filters)}
    </fieldset>
  </form>
  <p id="course-search-status" role="status">{escape(labels["begin"])}</p>
  <section id="course-search-lessons" aria-labelledby="course-search-lessons-title" hidden>
    <h2 id="course-search-lessons-title" class="no-anchor">{escape(labels["lessons"])}</h2>
    <ul></ul>
  </section>
  <section id="course-search-content" aria-labelledby="course-search-content-title" hidden>
    <h2 id="course-search-content-title" class="no-anchor">{escape(labels["content"])}</h2>
    <ul></ul>
  </section>
</div>
```
'''


def header_search(language, root):
    labels = SEARCH[language]
    messages = " ".join(
        f'data-{name}="{escape(labels[name])}"'
        for name in ("empty", "loading", "error", "lessons", "content", "fallback", "total", "one")
    )
    return f'''
<form class="course-header-search" role="search" aria-label="{escape(labels["title"])}" action="{root}busca/" {messages}>
  <div class="course-header-search-field">
    <input name="q" type="search" class="form-control" maxlength="160" required
      aria-label="{escape(labels["title"])}" aria-controls="course-search-suggestions"
      placeholder="{escape(labels["query"])}" autocomplete="off" enterkeyhint="search">
    <button type="submit" aria-label="{escape(labels["title"])}"><i class="bi bi-search" aria-hidden="true"></i></button>
  </div>
  <div id="course-search-suggestions" hidden>
    <p role="status"></p>
    <div></div>
  </div>
</form>
<script src="{root}course-search.js" defer></script>'''
