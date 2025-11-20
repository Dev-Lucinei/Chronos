## Instruções Técnicas para Agente de codificação
### 1. **Preparação e Auditoria do Contexto**
   - **Premissas:** O projeto possui histórico versionado, um conjunto de tarefas organizado e arquivos de requisitos/documentação técnica acessíveis.
   - **Etapas:**
     - Localize a _task_ principal e verifique o status das subtarefas em arquivo do tipo `tasks.md`.
     - Faça auditoria da implementação atual localizando módulos, scripts e recursos relacionados ao objetivo da task.
   - **Saída esperada:** Mapeamento claro do que já foi entregue, do que falta e de todos os arquivos/funções associados à feature.
   - **Critério de validação:** Lista de arquivos, funções, e status das subtarefas registrada e documentada para referência.

***

### 2. **Análise da Implementação Existente**
   - **Premissas:** O código-fonte relevante está disponível e com acesso a testes unitários correspondentes.
   - **Etapas:**
     - Abra e leia todos os arquivos responsáveis pela lógica principal (ex: `duplicationdetector.py`, `duplicationreporter.py`, `duplicationcli.py`).
     - Investigue dependências e integrações em módulos auxiliares (ex: `models.py`, `organizer.py`).
   - **Saída esperada:** Quadro detalhado do fluxo data-input → processamento → output, além de todas as integrações necessárias.
   - **Critério de validação:** Desenho (markdown ou diagrama) do fluxo end-to-end, evidenciando pontos de entrada, processamento e saída.

***

### 3. **Execução e Análise dos Testes Existentes**
   - **Premissas:** Suite de testes unitários associada ao módulo está disponível (ex: `testduplicationdetector.py`).
   - **Etapas:**
     - Execute todos os testes (ex: `pytest tests/testduplicationdetector.py -v`) e identifique casos de sucesso e falha.
     - Interprete resultados, focando nos pontos que precisam de ajuste.
   - **Saída esperada:** Relatório resumido de execução dos testes, destacando testes que falharam e suas causas.
   - **Critério de validação:** 100% dos testes relevantes ao núcleo funcional devem passar antes de avançar.

***

### 4. **Refino Iterativo e Correção de Falhas**
   - **Premissas:** Todos os pontos falhos foram identificados.
   - **Etapas:**
     - Corrija funcionalidades e refatore trechos problemáticos priorizando correção mínima e clareza no impacto.
     - Execute novamente apenas o(s) teste(s) afetado(s) até obter sucesso consistente.
   - **Saída esperada:** Código validado e funcionando, mantendo cobertura de testes e clareza funcional.
   - **Critério de validação:** Cada bug/falha recebe root cause analysis documentada e fix aplicada, com teste correspondente passando.

***

### 5. **Teste e Validação End-to-End de Sistemas CLI**
   - **Premissas:** As interfaces de linha de comando estão disponíveis e documentadas (ex: `duplicationcli.py`, `consolidationcli.py`).
   - **Etapas:**
     - Execute comandos nas CLIs simulando entradas reais (`python src/agenttools/documentation/duplicationcli.py . --verbose`).
     - Valide outputs resumidos e relatórios gerados (ex: JSON, Markdown).
   - **Saída esperada:** Consolidação de relatórios claros (duplicatas, candidatos à consolidação, economia prevista, risco, operações detalhadas).
   - **Critério de validação:** Cada comando da CLI retorna output esperado, com logs e relatórios salvos corretamente.

***

### 6. **Consolidação Automatizada e Validação Pós-Processamento**
   - **Premissas:** Rotinas de fusão/consolidação automatizada (ex: `consolidationengine.py`) e backup estão implementadas.
   - **Etapas:**
     - Execute rotinas de consolidação com opção dry-run e normal, verificando manipulação dos arquivos, geração de backups e integridade pós-operação.
     - Execute e valide testes específicos integrados (ex: `pytest tests/testconsolidationengine.py -v`).
   - **Saída esperada:** Arquivos consolidados com backups criados e relatório de avaliação de integridade disponível.
   - **Critério de validação:** Todos arquivos esperados existem, relatórios apontando sucesso ou falha e backups criados para operações críticas.

***

### 7. **Documentação, Commit e Encerramento**
   - **Premissas:** Todas as mudanças foram validadas e o sistema está íntegro.
   - **Etapas:**
     - Documente as mudanças no changelog, resuma decisões técnicas e pontos principais do fluxo.
     - Atualize arquivos de especificação, docs técnicas e exemplos de uso das CLIs.
     - Faça commit atômico e descritivo seguindo padrão: `feat: implementar sistema completo de detecção de duplicação literal`.
   - **Saída esperada:** Histórico de mudanças rastreável, documentação consistente e registro de decisão técnico-operacional anexado ao commit.
   - **Critério de validação:** Versionamento limpo, documentação atualizada e todas as etapas anteriores checklistadas como concluídas.

***

### **Validação Final**
   - **Premissas:** Processo de entrega é auditável e scripts têm “dry-run” para simulação antes de efetivar operações críticas.
   - **Etapas:**
     - Repita o fluxo completo (entrada bruta → detecção → relatório → consolidação dry-run → consolidação real → backup → validação final).
     - Valide outputs, relatórios de economia/riscos e integridade dos dados finais.
   - **Saída esperada:** Sistema pronto para ambiente produtivo.
   - **Critério de validação:** Todos os outputs principais e relatórios idempotentes, sem warnings ou erros críticos, com cobertura de log adequada.

***
