Com certeza. Como um Arquiteto de Software Sênior, apresento o design técnico detalhado para a funcionalidade de geração de relatório de análise do projeto "Agent Tools Toolkit".

---

# Design Técnico

## Visão Geral

Esta solução propõe um sistema automatizado para gerar um relatório de análise técnica e funcional do projeto "Agent Tools Toolkit". O sistema funcionará como um pipeline modular, orquestrado por um script principal em Python. Ele coletará dados de múltiplas fontes:
1.  **Análise Estática de Código:** Para métricas objetivas de qualidade (cobertura de testes, complexidade).
2.  **Execução de Testes:** Para validar a integração entre componentes.
3.  **Metadados do Projeto:** Para inventariar as ferramentas existentes e seus status.
4.  **Entrada Manual Estruturada:** Para análises qualitativas (pontos fortes, recomendações) fornecidas pela equipe.

Os dados coletados serão agregados e injetados em um template Jinja2, gerando um relatório final em formato Markdown. O processo será totalmente automatizado e integrado a um workflow de CI/CD (GitHub Actions), garantindo a geração consistente, precisa e segura do relatório, que será armazenado como um artefato do build para acesso restrito aos stakeholders.

## Arquitetura

A arquitetura escolhida é a de **Pipeline de Orquestração**. Esta abordagem é ideal para processos que envolvem uma sequência de etapas distintas e desacopladas. Um script orquestrador central (`report_generator.py`) será responsável por invocar sequencialmente os componentes de coleta de dados, agregar seus resultados e, por fim, renderizar o relatório.

**Diagrama da Arquitetura:**

```
+---------------------------+
| GitHub Actions Workflow   | (Trigger: Manual/Schedule)
| (analysis_report_job.yml) |
+-------------+-------------+
              |
              v
+---------------------------+
|   Orquestrador Principal  |
| (report_generator.py)     |
+-------------+-------------+
              |
+-------------------------------------------------------------+
|             |                       |                       |
v             v                       v                       v
+-----------+ +---------------------+ +---------------------+ +---------------------+
| Leitor de | | Coletor de Métricas | | Executor de Testes  | | Leitor de Metadados |
| Análise   | | (metrics_collector.py)| | (integration_runner.py) | | (e.g., manifest.json) |
| Qualitativa| | - Cobertura (pytest)| | - Executa suite de  | | - Lista de ferramentas|
| (input.yaml)| | - Complexidade(radon)| |   integração        | | - Status e descrição  |
+-----------+ +---------------------+ +---------------------+ +---------------------+
      |             |                       |                       |
      +-------------+-----------------------+-----------------------+
                    |
                    v
+--------------------------------+
|     Contexto de Dados Agregado | (Dicionário Python)
+----------------+---------------+
                 |
                 v
+----------------+---------------+
|   Motor de Template (Jinja2)   |
| (templates/analysis_report.md.j2) |
+----------------+---------------+
                 |
                 v
+--------------------------------+
|    Relatório Final Gerado      |
|     (analysis_report.md)       |
+----------------+---------------+
                 |
                 v
+--------------------------------+
|     Armazenamento como Artefato| (GitHub Artifacts)
+--------------------------------+

```

**Tecnologias Principais:**
*   **Linguagem:** Python 3.9+
*   **Orquestração:** Script Python (módulo `argparse` para CLI)
*   **Template Engine:** Jinja2
*   **Ferramentas de Análise:** `pytest-cov` (cobertura de testes), `radon` (complexidade ciclomática)
*   **CI/CD:** GitHub Actions
*   **Formato de Dados:** YAML para configuração e entrada manual, JSON para saídas de ferramentas.

## Componentes

### 1. Orquestrador (`src/analysis/report_generator.py`)
*   **Responsabilidade:** Ponto de entrada do pipeline. Orquestra a coleta de dados, sua agregação e a renderização do relatório.
*   **Lógica Principal:**
    1.  Parseia argumentos de linha de comando (e.g., caminho para o arquivo de saída).
    2.  Invoca o `Metrics Collector` para obter métricas de qualidade de código.
    3.  Invoca o `Integration Test Runner` para obter os resultados dos testes de integração.
    4.  Lê os metadados das ferramentas (de um arquivo de manifesto).
    5.  Lê o arquivo de entrada manual para as seções qualitativas.
    6.  Agrega todos os dados em um único dicionário de contexto.
    7.  Carrega o template `.md.j2`.
    8.  Renderiza o template com o contexto de dados, gerando o arquivo `.md` final.

### 2. Coletor de Métricas (`src/analysis/metrics_collector.py`)
*   **Responsabilidade:** Coletar métricas quantitativas sobre a base de código.
*   **Funções Principais:**
    *   `collect_test_coverage()`: Executa `pytest --cov=src --cov-report=json` e parseia o `coverage.json` resultante para extrair a porcentagem total de cobertura.
    *   `collect_cyclomatic_complexity()`: Executa `radon cc src -j` e parseia a saída JSON para calcular uma média ou identificar os módulos mais complexos.
    *   `get_tool_metadata()`: Lê um arquivo `tools_manifest.yaml` na raiz do projeto para obter a lista das 14 ferramentas, seus status e descrições (atendendo ao CA01.1).

### 3. Executor de Testes de Integração (`src/analysis/integration_test_runner.py`)
*   **Responsabilidade:** Executar a suíte de testes de integração e reportar um resumo dos resultados.
*   **Funções Principais:**
    *   `run_integration_tests()`: Executa um comando predefinido (e.g., `pytest tests/integration`). Captura o status de saída (sucesso/falha) e os logs. Retorna um objeto com o status geral e um resumo dos resultados (e.g., número de testes passados/falhados).

### 4. Template do Relatório (`templates/analysis_report.md.j2`)
*   **Responsabilidade:** Definir a estrutura e o layout do relatório final.
*   **Estrutura:** Um arquivo Markdown contendo variáveis e lógica Jinja2.
    *   Seções fixas: "Estado Atual das Ferramentas", "Pontos Fortes e Áreas de Melhoria", etc.
    *   Laços de repetição: `{% for tool in tools %}` para listar as ferramentas em uma tabela.
    *   Variáveis: `{{ metrics.coverage_percentage }}`, `{{ integration_results.summary }}`.

## Interfaces

### 1. Interface de Linha de Comando (CLI)
O orquestrador será executável via CLI para permitir automação e uso manual.
```bash
python -m src.analysis.report_generator --output-file analysis_report.md --qualitative-input data/analysis_input.yaml
```

### 2. Contrato de Dados (Contexto para o Template)
A estrutura de dados passada do orquestrador para o template Jinja2 é a principal interface interna.
```python
# Exemplo da estrutura do dicionário de contexto
{
    "generation_date": "2023-10-27T10:00:00Z",
    "tools": [
        { "name": "Tool A", "status": "Concluída", "purpose": "Descrição da ferramenta A." },
        { "name": "Tool B", "status": "Com Defeitos", "purpose": "Descrição da ferramenta B." }
    ],
    "qualitative_analysis": {
        "strengths": ["Ponto forte 1.", "Ponto forte 2."],
        "improvements": ["Área de melhoria 1.", "Área de melhoria 2."],
        "recommendations": ["Recomendação 1.", "Recomendação 2."]
    },
    "code_quality": {
        "test_coverage": { "percentage": 92.5 },
        "cyclomatic_complexity": { "average": 4.2, "high_complexity_modules": ["module_x.py"] }
    },
    "integration_validation": {
        "status": "SUCCESS", # ou "FAILURE"
        "summary": "Todos os 25 testes de integração passaram."
    }
}
```

### 3. Arquivos de Configuração e Entrada
*   **`tools_manifest.yaml` (Exemplo):** Fonte da verdade para o status das ferramentas.
    ```yaml
    tools:
      - name: "Tool A"
        status: "Concluída"
        purpose: "Realiza a extração de dados da fonte X."
      - name: "Tool B"
        status: "Parcial"
        purpose: "Processa os dados extraídos para o formato Y."
    ```
*   **`data/analysis_input.yaml` (Exemplo):** Fonte para a análise qualitativa humana.
    ```yaml
    strengths:
      - "Modularidade elevada entre as ferramentas, facilitando a manutenção."
      - "Documentação de onboarding clara para novos desenvolvedores."
    improvements:
      - "A cobertura de testes em módulos de integração está abaixo da meta."
      - "O desempenho da Tool C degrada com grandes volumes de dados."
    recommendations:
      - "Priorizar a criação de testes de integração para cobrir os fluxos críticos (P1)."
      - "Realizar um estudo de performance na Tool C e otimizar suas queries (P2)."
    ```

## Fluxo de Dados

1.  **Início:** Um desenvolvedor ou um job agendado dispara o workflow `analysis_report_job.yml` no GitHub Actions.
2.  **Setup:** O workflow faz o checkout do código, instala as dependências Python (incluindo `pytest-cov`, `radon`, `jinja2`).
3.  **Execução:** O workflow executa o comando `python -m src.analysis.report_generator`.
4.  **Coleta de Dados:**
    *   O `report_generator.py` invoca o `metrics_collector.py`. Este, por sua vez, executa `pytest` e `radon`, parseando suas saídas JSON.
    *   Paralelamente, o `metrics_collector.py` lê o `tools_manifest.yaml`.
    *   O `report_generator.py` invoca o `integration_test_runner.py`, que executa a suíte de testes e retorna um resumo.
    *   O `report_generator.py` lê o arquivo `analysis_input.yaml` para obter os textos das seções qualitativas.
5.  **Agregação:** Todos os dados coletados são montados em um único dicionário Python (o "contexto").
6.  **Renderização:** O dicionário de contexto e o arquivo `analysis_report.md.j2` são passados para o motor Jinja2. O resultado é o arquivo `analysis_report.md` populado.
7.  **Armazenamento:** O workflow do GitHub Actions usa a ação `actions/upload-artifact` para salvar o `analysis_report.md` gerado.
8.  **Acesso:** Stakeholders com permissão no repositório podem acessar a página do workflow, baixar e visualizar o artefato do relatório.

## Considerações Técnicas

*   **Extensibilidade:** A arquitetura modular facilita a adição de novas métricas. Para adicionar uma métrica de "número de issues de linter", basta criar uma nova função em `metrics_collector.py`, adicioná-la à chamada do orquestrador e incluir a nova variável (`{{ code_quality.linter_issues }}`) no template.
*   **Idempotência:** A execução do pipeline com a mesma versão de código e os mesmos inputs deve sempre produzir o mesmo relatório. Isso garante a consistência e a rastreabilidade das análises.
*   **Segurança:** Ao utilizar o armazenamento de artefatos do GitHub Actions, o acesso ao relatório confidencial é automaticamente gerenciado pelas permissões do repositório, cumprindo o requisito de segurança. Não haverá exposição pública do documento.
*   **Performance:** A geração do relatório é um processo offline e assíncrono. As ferramentas de análise (`pytest`, `radon`) são rápidas em bases de código de tamanho médio. O tempo total de execução dentro de um runner do GitHub Actions é estimado em minutos, muito abaixo do prazo de 5 dias, que se refere ao ciclo completo de análise (incluindo a parte humana) e não apenas à execução do script.
*   **Estratégia de Teste:** A estratégia de teste proposta na análise de impacto está alinhada com este design. Os testes de unidade para os coletores usarão arquivos de saída mockados (e.g., um `coverage.json` fixo) para garantir que o parsing está correto, e os testes de integração do próprio gerador validarão o fluxo de ponta a ponta em um projeto de exemplo.