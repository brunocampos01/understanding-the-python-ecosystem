from html import escape


SECTION_ICONS = {
    "01-basico": "🐍", "02-avancado": "⚙️", "03-orientacao-a-objeto": "🧱",
    "04-padroes-de-projeto": "🧩", "05-estruturas-de-dados": "🌳",
    "01-introducao": "👋", "02-estruturas-e-lacos": "🔁", "03-listas": "📋",
    "04-funcoes": "🛠️", "05-strings": "🔤", "06-arquivos": "📁",
    "07-dicionarios": "📖", "08-excecoes": "⚠️", "09-conjuntos": "🔢",
    "01-topicos-avancados": "🔍", "02-armazenamento-de-dados": "💾", "03-iteracoes": "🔄",
    "04-pytest": "🧪", "05-ferramentas-de-sistema": "💻", "06-execucao-paralela": "⚡",
    "07-internet": "🌐", "02-criacionais": "🏗️", "03-estruturais": "🏛️",
    "08-ecossistema-python": "🧰",
    "04-comportamentais": "🔗", "01-listas-vetores-e-matrizes": "🔲",
    "02-pilhas": "📚", "03-filas": "🚶", "04-arvore-binaria-de-busca": "🌲",
    "05-bibliotecas-python": "📦",
}

HOME = {
    "pt-BR": {
        "start": "Comece pelo básico",
        "cover_alt": "Ilustração de uma cobra azul e dourada em volta de um caderno de programação",
        "intro": "Aprenda Python com exemplos curtos, saídas salvas e exercícios. Abra as aulas no Colab quando quiser rodar os notebooks.",
        "first_lesson": "Abrir a primeira aula", "modules": "Explore os módulos",
        "demo": "Experimente print()", "name": "Seu nome", "run": "Rodar a simulação",
        "greeting": "Olá", "example_name": "Ana", "output": "Saída",
        "academic": "Projetos acadêmicos", "show_projects": "Ver os repositórios de estudo",
        "academic_intro": "Aulas, exercícios e projetos universitários de Bruno Campos.",
    },
    "en": {
        "start": "Start with the basics",
        "cover_alt": "Illustration of a blue and gold snake curled around a programming notebook",
        "intro": "Learn Python through short examples, saved outputs, and exercises. Open lessons in Colab whenever you want to run the notebooks.",
        "first_lesson": "Open the first lesson", "modules": "Explore the modules",
        "demo": "Try print()", "name": "Your name", "run": "Run the simulation",
        "greeting": "Hello", "example_name": "Sam", "output": "Output",
        "academic": "Academic Projects", "show_projects": "See the study repositories",
        "academic_intro": "University coursework, exercises, and projects by Bruno Campos.",
    },
    "es-419": {
        "start": "Empieza por lo básico",
        "cover_alt": "Ilustración de una serpiente azul y dorada alrededor de un cuaderno de programación",
        "intro": "Aprende Python con ejemplos breves, resultados guardados y ejercicios. Abre las lecciones en Colab cuando quieras ejecutar los cuadernos.",
        "first_lesson": "Abrir la primera lección", "modules": "Explora los módulos",
        "demo": "Prueba print()", "name": "Tu nombre", "run": "Ejecutar la simulación",
        "greeting": "Hola", "example_name": "Ana", "output": "Resultado",
        "academic": "Proyectos académicos", "show_projects": "Ver los repositorios de estudio",
        "academic_intro": "Clases, ejercicios y proyectos universitarios de Bruno Campos.",
        "notice": "Las lecciones que aún no se han traducido se muestran en portugués con un aviso.",
    },
}


def section_title(slug, title):
    return f"{SECTION_ICONS.get(slug, '📂')} {title}"


def render_home(language, modules, projects, author_github):
    labels = HOME[language]
    first_lesson = escape(modules[0][1])
    parts = ['<div class="course-home">']
    if "notice" in labels:
        parts.append(f'<p class="course-preview">{labels["notice"]}</p>')

    name = labels["example_name"]
    greeting = labels["greeting"]
    message = f"{greeting}, {name}!"
    parts.append(f'''
    <div class="course-start">
      <section class="course-start-copy" aria-labelledby="course-start-title">
        <h2 id="course-start-title">{labels["start"]}</h2>
        <p>{labels["intro"]}</p>
        <a class="btn btn-primary" href="{first_lesson}">{labels["first_lesson"]}</a>
        <img class="course-cover" src="course-cover.webp" width="960" height="640" alt="{labels["cover_alt"]}">
      </section>
      <section class="course-demo" aria-labelledby="course-demo-title">
        <h2 id="course-demo-title">{labels["demo"]}</h2>
        <form id="course-print" data-greeting="{greeting}">
          <label for="course-name">{labels["name"]}</label>
          <div class="course-demo-input">
            <input id="course-name" class="form-control" type="text" value="{name}" maxlength="32" required>
            <button class="btn btn-outline-primary" type="submit">{labels["run"]}</button>
          </div>
        </form>
        <pre class="course-demo-code"><code id="course-print-code">print("{message}")</code></pre>
        <div class="course-demo-result">
          <span id="course-output-label">{labels["output"]}</span>
          <output id="course-output" form="course-print" for="course-name" aria-labelledby="course-output-label">{message}</output>
        </div>
      </section>
    </div>
    ''')

    module_links = "\n".join(
        f'<li><a href="{escape(href)}">{escape(title)}</a></li>' for title, href in modules
    )
    projects_list = "\n".join(
        f'<li><a href="{author_github}/{slug}">{escape(title)}</a>'
        f'<p>{escape(descriptions[language])}</p></li>'
        for slug, title, descriptions in projects
    )
    parts.append(f'''
    <section class="course-module-section" aria-labelledby="course-modules-title">
      <h2 id="course-modules-title">{labels["modules"]}</h2>
      <ul class="course-module-links">{module_links}</ul>
    </section>
    <section class="course-academic" aria-labelledby="course-academic-title">
      <h2 id="course-academic-title">{labels["academic"]}</h2>
      <p>{labels["academic_intro"]}</p>
      <details>
        <summary>{labels["show_projects"]}</summary>
        <ul class="course-projects">{projects_list}</ul>
      </details>
    </section>
    </div>
    <script src="course-home.js" defer></script>
    ''')
    return "\n".join(parts)
