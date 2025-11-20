# 📚 Documentação das Ferramentas MCP

Esta documentação fornece descrições detalhadas e precisas de todas as ferramentas disponíveis.

# 🔧 analyze_code_quality

## Descrição
Executa análise completa de qualidade de código Python usando linting (PEP8), análise de complexidade ciclomática e verificação de boas práticas. Retorna um relatório detalhado em formato Markdown com problemas encontrados, suas localizações específicas e sugestões de melhoria.

## Parâmetros
- **path_to_analyze** (string) (obrigatório): Caminho absoluto ou relativo para arquivo .py ou diretório contendo arquivos Python para análise

## Formato de Retorno
String em formato Markdown contendo relatório de qualidade com seções: Visão Geral, Problemas Encontrados (com números de linha), Métricas de Complexidade e Sugestões de Refatoração

## Exemplos de Uso
```
analyze_code_quality('src/main.py') -> Relatório markdown com problemas de PEP8 e complexidade
```
```
analyze_code_quality('src/') -> Análise de todos os arquivos .py no diretório
```

---

# 🔧 analyze_existing_architecture

## Descrição
Examina a arquitetura atual de um projeto Python existente através de análise estática do código. Identifica padrões arquiteturais, dependências entre módulos, pontos fortes e fracos. Gera relatório Markdown com diagrama da arquitetura atual e recomendações de melhoria.

## Parâmetros
- **project_path** (string) (obrigatório): Caminho para o diretório raiz do projeto Python a ser analisado

## Formato de Retorno
String em formato Markdown com análise arquitetural incluindo diagrama Mermaid da estrutura atual, padrões identificados e recomendações

## Exemplos de Uso
```
analyze_existing_architecture('./my_project') -> Relatório markdown com análise da arquitetura atual
```

---

# 🔧 auto_correct

## Descrição
Analisa erros de código Python e gera correções automáticas baseadas em heurísticas e análise de IA. Suporta correção de erros de sintaxe, lógica, performance e estilo. Retorna plano de correção com código corrigido e explicações detalhadas. Funciona melhor quando contexto de erro é fornecido.

## Parâmetros
- **error_info** (string) (obrigatório): Mensagem de erro completa (traceback, SyntaxError, etc.) ou descrição do problema. Pode ser None para análise geral
- **original_code** (string) (obrigatório): Código Python original que contém o problema a ser corrigido
- **context** (object) (opcional): Contexto adicional como descrição da tarefa, requisitos ou informações do projeto (opcional)

## Formato de Retorno
Objeto CorrectionPlan serializado como JSON contendo: código original, código corrigido, lista de sugestões com confiança, resumo das correções

## Exemplos de Uso
```
auto_correct('NameError: name "x" is not defined', 'print(x)') -> Plano com sugestão de inicialização da variável
```
```
auto_correct('SyntaxError: invalid syntax', 'def func(') -> Plano com correção de parênteses
```

---

# 🔧 create_action_plan

## Descrição
Cria plano de ação detalhado em formato YAML estruturado para desenvolvimento de software. Analisa descrição da tarefa e contexto do projeto para gerar fases de implementação, tarefas específicas com estimativas de tempo, dependências e prioridades. Salva arquivo action_plan.yaml no diretório atual.

## Parâmetros
- **task_description** (string) (obrigatório): Descrição detalhada da tarefa ou feature a ser implementada (opcional se project_path fornecido)
- **context_content** (string) (opcional): Contexto adicional sobre requisitos, restrições ou preferências técnicas (opcional)
- **project_path** (string) (obrigatório): Caminho para projeto existente para análise de contexto (opcional se task_description fornecido)

## Formato de Retorno
String confirmando criação do arquivo action_plan.yaml seguida do conteúdo YAML estruturado com fases, tarefas, estimativas e dependências

## Exemplos de Uso
```
create_action_plan('Implementar sistema de login', project_path='./app') -> Arquivo YAML com plano estruturado
```

---

# 🔧 generate_project_documentation

## Descrição
Gera documentação completa do projeto em formato Markdown baseada na análise automática de docstrings, estrutura de código e comentários. Cria arquivo README_gerado.md no diretório do projeto com seções estruturadas incluindo visão geral, arquitetura, componentes e instruções de uso.

## Parâmetros
- **project_path** (string) (obrigatório): Caminho para o diretório raiz do projeto Python a ser documentado

## Formato de Retorno
String confirmando sucesso/erro e caminho do arquivo gerado. O arquivo README_gerado.md é salvo no diretório do projeto

## Exemplos de Uso
```
generate_project_documentation('./my_project') -> '✅ Documentação gerada: ./my_project/README_gerado.md'
```

---

# 🔧 propose_architecture

## Descrição
Analisa requisitos e código existente para propor arquitetura de software detalhada. Gera documento Markdown com diagrama Mermaid, descrição de componentes, fluxos de dados e decisões arquiteturais. Suporta análise de projetos existentes ou criação de arquitetura para novos projetos baseada em especificações.

## Parâmetros
- **requirements_spec** (string) (obrigatório): Especificação de requisitos em formato YAML ou texto livre (opcional se project_path fornecido)
- **context_content** (string) (opcional): Contexto adicional sobre o projeto, restrições técnicas ou preferências (opcional)
- **project_path** (string) (obrigatório): Caminho para projeto existente para análise arquitetural (opcional se requirements_spec fornecido)

## Formato de Retorno
String em formato Markdown contendo proposta arquitetural completa com diagrama Mermaid, componentes, fluxos e estratégia de implementação

## Exemplos de Uso
```
propose_architecture(requirements_spec='...', project_path='./src') -> Documento markdown com arquitetura proposta
```

---

# 🔧 scaffold_test_file

## Descrição
Gera esqueleto de arquivo de teste pytest para um arquivo de código Python. Analisa funções e classes públicas no código fonte e cria funções de teste correspondentes com estrutura básica e placeholders 'assert False'. Inclui imports necessários e comentários TODO para guiar implementação.

## Parâmetros
- **source_file_path** (string) (obrigatório): Caminho para o arquivo Python (.py) para o qual gerar testes
- **framework** (string) (obrigatório): Framework de teste a usar. Atualmente suporta apenas 'pytest' (padrão: 'pytest')

## Formato de Retorno
String contendo código Python completo do arquivo de teste com imports, funções de teste e comentários TODO

## Exemplos de Uso
```
scaffold_test_file('src/utils.py', 'pytest') -> Código Python com testes esqueleto para todas as funções públicas
```

---

