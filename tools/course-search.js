const header = document.querySelector(".course-header-search");
const root = new URL("../", header.action);
const locale = document.documentElement.lang;
let indexRequest;

function loadIndex() {
  indexRequest ??= fetch(new URL("course-search-index.json", root))
    .then(response => {
      if (!response.ok) throw new Error("Search index unavailable");
      return response.json();
    })
    .then(data => {
      for (const lesson of data) {
        lesson.title = lesson.title.normalize("NFC");
        lesson.normalized = fold(lesson.title);
        for (const fragment of lesson.fragments) {
          fragment.text = fragment.text.normalize("NFC");
          fragment.normalized = fold(fragment.text);
        }
      }
      return data;
    });
  return indexRequest;
}

function fold(text) {
  return text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
}

function score(text, query, terms) {
  if (!terms.every(term => text.includes(term))) return 0;
  if (text === query) return 4;
  if (text.startsWith(query)) return 3;
  if (text.includes(query)) return 2;
  return 1;
}

function highlight(element, text, terms) {
  const normalized = fold(text);
  let cursor = 0;
  while (cursor < text.length) {
    let start = text.length;
    let end = start;
    for (const term of terms) {
      const position = normalized.indexOf(term, cursor);
      if (position >= 0 && (position < start || position === start && position + term.length > end)) {
        start = position;
        end = start + term.length;
      }
    }
    element.append(text.slice(cursor, start));
    if (start === text.length) break;
    const mark = document.createElement("mark");
    mark.textContent = text.slice(start, end);
    element.append(mark);
    cursor = end;
  }
}

function excerpt(fragment, query, terms) {
  const phrase = fragment.normalized.indexOf(query);
  const match = phrase >= 0 ? phrase : fragment.normalized.indexOf(terms[0]);
  const start = Math.max(0, match - 58);
  const end = Math.min(fragment.text.length, start + Math.max(180, query.length + 70));
  return (start ? "…" : "") + fragment.text.slice(start, end).trim() +
    (end < fragment.text.length ? "…" : "");
}

function resultItem(lesson, fragment, query, terms, labels) {
  const item = document.createElement("li");
  const context = document.createElement("p");
  context.className = "course-search-context";
  context.textContent = lesson.topics.join(" â€º ");
  if (fragment?.section) {
    const sectionName = document.createElement("span");
    sectionName.lang = lesson.language;
    sectionName.textContent = fragment.section;
    context.append(" â€º ", sectionName);
  }
  if (lesson.language !== locale) context.append(" Â· ", labels.fallback);

  const link = document.createElement("a");
  const url = new URL(lesson.route, root);
  if (fragment?.anchor) url.hash = encodeURIComponent(fragment.anchor);
  link.href = url.href;
  link.lang = lesson.language;
  highlight(link, lesson.title, terms);
  item.append(context, link);
  if (fragment) {
    const preview = document.createElement("p");
    preview.lang = lesson.language;
    highlight(preview, excerpt(fragment, query, terms), terms);
    item.append(preview);
  }
  return item;
}

function show(section, matches, query, terms, labels) {
  const pageSize = 12;
  section.hidden = matches.length === 0;
  const list = section.querySelector("ul");
  list.replaceChildren();
  section.querySelector("button")?.remove();
  if (section.hidden) return;

  function append(start) {
    for (const {lesson, fragment} of matches.slice(start, start + pageSize)) {
      list.append(resultItem(lesson, fragment, query, terms, labels));
    }
  }

  append(0);
  if (matches.length <= pageSize) return;
  const more = document.createElement("button");
  more.type = "button";
  more.className = "btn btn-outline-primary";
  more.textContent = labels.more;
  more.addEventListener("click", () => {
    const start = list.children.length;
    append(start);
    list.children[start].querySelector("a").focus();
    if (list.children.length === matches.length) more.remove();
  });
  section.append(more);
}

function findMatches(index, query, scope = "all") {
  const terms = [...new Set(query.split(" ").filter(Boolean))];
  const lessons = [];
  const content = [];
  if (index && terms.length) {
    for (const lesson of index) {
      if (scope !== "content") {
        const rank = score(lesson.normalized, query, terms);
        if (rank) lessons.push({lesson, rank});
      }
      if (scope !== "lessons") {
        let best;
        let rank = 0;
        for (const fragment of lesson.fragments) {
          const match = score(fragment.normalized, query, terms);
          if (match > rank) {
            best = fragment;
            rank = match;
          }
        }
        if (best) content.push({lesson, fragment: best, rank});
      }
    }
  }
  const order = (a, b) => b.rank - a.rank;
  return {terms, lessons: lessons.sort(order), content: content.sort(order)};
}

function normalizedQuery(value) {
  return fold(value.trim().replace(/\s+/g, " "));
}

function setupSuggestions(form) {
  const input = form.elements.q;
  const panel = form.querySelector("#course-search-suggestions");
  const status = panel.querySelector("[role=status]");
  const results = panel.querySelector("div");
  const labels = form.dataset;
  let generation = 0;
  let timer;

  function close() {
    ++generation;
    clearTimeout(timer);
    panel.hidden = true;
    results.replaceChildren();
  }

  async function suggest() {
    close();
    const query = normalizedQuery(input.value);
    if (!query) return;
    const current = generation;
    panel.hidden = false;
    status.classList.remove("visually-hidden");
    status.textContent = labels.loading;
    try {
      const index = await loadIndex();
      if (generation !== current) return;
      const {terms, lessons, content} = findMatches(index, query);
      const count = Math.min(3, lessons.length) + Math.min(3, content.length);
      status.textContent = count ? count === 1 ? labels.one : labels.total.replace("{count}", count) : labels.empty;
      status.classList.toggle("visually-hidden", count > 0);
      for (const [name, matches] of [[labels.lessons, lessons], [labels.content, content]]) {
        if (!matches.length) continue;
        const heading = document.createElement("p");
        heading.className = "course-suggestion-heading";
        heading.textContent = name;
        const list = document.createElement("ul");
        for (const {lesson, fragment} of matches.slice(0, 3)) {
          const item = resultItem(lesson, fragment, query, terms, labels);
          list.append(item);
        }
        results.append(heading, list);
      }
    } catch {
      if (generation === current) status.textContent = labels.error;
    }
  }

  input.addEventListener("input", event => {
    close();
    if (!event.isComposing) timer = setTimeout(suggest, 100);
  });
  input.addEventListener("compositionend", suggest);
  input.addEventListener("click", () => {
    if (panel.hidden) suggest();
  });
  form.addEventListener("focusout", event => {
    if (!form.contains(event.relatedTarget)) close();
  });
  form.addEventListener("keydown", event => {
    if (event.key === "Escape" && !panel.hidden) {
      event.preventDefault();
      input.focus();
      close();
    }
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      const links = [...results.querySelectorAll("a")];
      if (!links.length) return;
      event.preventDefault();
      const position = links.indexOf(document.activeElement);
      const next = event.key === "ArrowDown" ? links[position + 1] : links[position - 1];
      (next ?? input).focus();
    }
  });
}

function setupSearchPage(search) {
  const form = search.querySelector("form");
  const input = form.elements.q;
  const status = document.querySelector("#course-search-status");
  const lessonSection = document.querySelector("#course-search-lessons");
  const contentSection = document.querySelector("#course-search-content");
  const formatCount = new Intl.NumberFormat(locale);
  const labels = search.dataset;

  function saveQuery() {
    const url = new URL(location.href);
    const query = input.value.trim();
    if (query) url.searchParams.set("q", query);
    else url.searchParams.delete("q");
    if (form.elements.scope.value !== "all") url.searchParams.set("scope", form.elements.scope.value);
    else url.searchParams.delete("scope");
    history.replaceState(null, "", url);
    for (const item of document.querySelectorAll("#quarto-header .dropdown-item[hreflang]")) {
      const alternate = new URL(item.href);
      alternate.search = url.search;
      item.href = alternate.href;
    }
  }

  let index;
  let failed = false;
  let pending;

  function update() {
    saveQuery();
    const query = normalizedQuery(input.value);
    const {terms, lessons, content} = findMatches(index, query, form.elements.scope.value);
    show(lessonSection, lessons, query, terms, labels);
    show(contentSection, content, query, terms, labels);

    const total = lessons.length + content.length;
    if (failed) status.textContent = labels.error;
    else if (!terms.length) status.textContent = labels.begin;
    else if (!index) status.textContent = labels.loading;
    else if (!total) status.textContent = labels.empty;
    else status.textContent = total === 1 ? labels.one : labels.total.replace("{count}", formatCount.format(total));
  }

  function scheduleUpdate() {
    clearTimeout(pending);
    pending = setTimeout(update, 120);
  }

  const initial = new URLSearchParams(location.search);
  input.value = (initial.get("q") ?? "").slice(0, input.maxLength);
  const scope = initial.get("scope");
  if (scope === "lessons" || scope === "content") form.elements.scope.value = scope;

  input.addEventListener("input", event => {
    if (!event.isComposing) scheduleUpdate();
  });
  input.addEventListener("compositionend", scheduleUpdate);
  form.addEventListener("change", update);
  form.addEventListener("submit", event => {
    event.preventDefault();
    update();
  });
  update();

  loadIndex()
    .then(data => { index = data; })
    .catch(() => { failed = true; })
    .finally(update);
}

setupSuggestions(header);
const search = document.querySelector(".course-search-page");
if (search) setupSearchPage(search);
