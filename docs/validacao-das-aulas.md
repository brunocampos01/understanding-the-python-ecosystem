# Validação dos notebooks

Executei 416 notebooks em sessões limpas do Python 3.13. O conjunto inclui 254
originais em português, 81 traduções em inglês e 81 em espanhol. Cada notebook
recebeu os arquivos que declara como dependências e respostas de exemplo para
suas chamadas a `input()`. As aulas de `fork()` e FIFO mantiveram as saídas
gravadas no Linux para mostrar o comportamento dessas APIs no Colab.

Das 2.061 células de código, 1.289 exibem resultados, incluindo 23 exemplos que
demonstram exceções deliberadas. As 772 restantes exibem um status de execução
no idioma da página. Removi oito células vazias. O build rejeita notebooks com
células sem resultado salvo ou com exceções sem marcação.

## Correções

- Comparei os exemplos de `count()`, `replace()`, `endswith()` e `split()`
  com os métodos nativos. As três versões agora incluem casos com ocorrências
  sobrepostas, substrings vazias, espaços em branco e separadores consecutivos.
  [Tipos padrão do Python](https://docs.python.org/3.13/library/stdtypes.html)
- Ajustei a explicação de `range()`, de `elif` e da comparação entre listas.
  Corrigi a validação que aceitava 10 apesar de pedir um número maior que 10.
  Os exemplos de exceções agora fecham os arquivos com um gerenciador de contexto.
- Separei posições de texto e deslocamentos em bytes na aula de `seek()` e
  `tell()`. O exemplo volta a uma posição salva e relê a mesma linha.
  [Leitura de texto e de bytes](https://docs.python.org/3.13/library/io.html#io.TextIOBase.tell)
- Reescrevi os exemplos de `unittest`, `doctest`, TDD, logging e pytest para
  mostrar a execução e seus resultados. A aula de TDD inclui o ciclo em Mermaid
  e uma pergunta sobre um teste que passa para uma implementação incorreta.
  Troquei a opção removida `--result-log` pelo relatório JUnit XML.
  [Depreciações do pytest](https://docs.pytest.org/en/latest/deprecations.html#result-log-result-log)
- Atualizei as aulas de módulos, `sys`, shell e decoradores para documentar as
  APIs atuais. O exemplo de shell captura a saída com `subprocess.run()`, e a
  aula de decoradores explica o que `typing.override` sinaliza.
  [Módulos](https://docs.python.org/3.13/tutorial/modules.html) ·
  [sys](https://docs.python.org/3.13/library/sys.html) ·
  [subprocess](https://docs.python.org/3.13/library/subprocess.html) ·
  [typing.override](https://docs.python.org/3.13/library/typing.html#typing.override)
- Corrigi o teste de primalidade usado nos geradores, as transições do padrão
  State, o desfazer do editor Memento e a importação do arquivo auxiliar da
  pilha no Colab. O exemplo de `pickle` agora opera sobre os dados que ele mesmo
  cria.
  [pickle](https://docs.python.org/3.13/library/pickle.html)

Para reproduzir a execução de uma aula, siga as instruções em
[CONTRIBUTING.md](../CONTRIBUTING.md).
