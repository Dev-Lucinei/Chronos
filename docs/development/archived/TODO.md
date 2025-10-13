# TODO - Checklists de Desenvolvimento

Este arquivo serve como um roteiro simplificado para as tarefas de desenvolvimento mais comuns, baseado nas diretrizes do projeto.

---

## 🆕 Criando Nova Ferramenta

- [ ] **Arquivo:** Criar o arquivo `<nome>_tool.py` no diretório `agent_tools/`.
- [ ] **Função Principal:** Implementar a função principal da ferramenta (ex: `def minha_funcao(...)`).
- [ ] **Lógica do LLM:** Garantir que a função use `call_gemini()` para a interação com a API.
- [ ] **Testes:** Criar testes unitários para a nova função no diretório `tests/`, incluindo mocks para a chamada da API.
- [ ] **Configuração:** Adicionar a nova ferramenta ao arquivo `tools_config.json`, definindo a `intent`, o `script` e o nome da `function`.
- [ ] **Documentação:**
    - [ ] Atualizar o `README.md` com a descrição da nova ferramenta.
    - [ ] Atualizar o `PROJECT_STATUS.md` com a nova funcionalidade.

---

## 🐛 Corrigindo um Bug

- [ ] **Reprodução:** Isolar e reproduzir o bug localmente de forma consistente.
- [ ] **Teste Falho:** Escrever um teste unitário ou de integração que falhe, expondo o bug (princípio TDD).
- [ ] **Correção:** Aplicar a correção no código-fonte.
- [ ] **Validação:** Rodar todos os testes (`pytest`) e garantir que o novo teste passe e que nenhum teste antigo tenha quebrado (sem regressões).
- [ ] **Documentação:** Descrever a correção de forma clara na mensagem de commit.

---

## 🔧 Refatorando Código

- [ ] **Identificação:** Identificar o código a ser refatorado (duplicado, complexo, baixo desempenho).
- [ ] **Cobertura de Testes:** Garantir que a área a ser refatorada tenha uma boa cobertura de testes *antes* de iniciar as mudanças.
- [ ] **Refatoração:** Realizar as melhorias no código, mantendo a funcionalidade externa inalterada.
- [ ] **Validação:** Rodar todos os testes para garantir que o comportamento do sistema continua o mesmo.
- [ ] **Documentação:** Documentar a motivação e o impacto da refatoração na mensagem de commit ou no `PROJECT_STATUS.md`.

---

## 📝 Melhorando um Prompt

- [ ] **Identificação:** Identificar o problema no output atual do LLM (ex: formato incorreto, resposta vaga).
- [ ] **Modificação:** Editar o arquivo `.prompt` correspondente com as novas instruções.
- [ ] **Teste Manual:** Executar o agente (`run_agent.py`) e testar o novo prompt com diferentes entradas para comparar os resultados.
- [ ] **Validação:** Garantir que a nova versão do prompt resolve o problema identificado sem introduzir novos efeitos colaterais.
- [ ] **Documentação:** Se a mudança for significativa, registrar a melhoria no `PROJECT_STATUS.md`.