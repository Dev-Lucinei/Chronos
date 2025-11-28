# ADR-001: Adoção Formal dos Princípios SOLID e DRY

**Status**: Aceito
**Data**: 2024-05-24
**Decisores**: Equipe de Arquitetura

## Contexto

O projeto `agent-tools-toolkit` está em uma fase de crescimento, com a adição contínua de novas ferramentas e funcionalidades complexas (como o sistema de otimização e o chat interativo). Análises recentes do código-base (`RELATORIO_ANALISE_COMPLETA.md`) identificaram um acúmulo de débito técnico, manifestado em:

- **Duplicação de Lógica**: Lógica similar para construção de prompts, tratamento de erros e parsing de argumentos estava sendo repetida em múltiplas ferramentas.
- **Alto Acoplamento**: Módulos de alto nível, como o `AgentPresenter`, estavam começando a depender diretamente de implementações concretas de ferramentas de baixo nível.
- **Baixa Coesão**: Algumas classes e módulos estavam acumulando múltiplas responsabilidades (ex: uma classe que lê arquivos, constrói prompts, chama a API e formata a saída), tornando-os difíceis de manter e testar.

Essa tendência, se não controlada, aumentaria o custo de manutenção, diminuiria a velocidade de desenvolvimento de novas features e dificultaria o onboarding de novos contribuidores.

## Decisão

Decidimos **adotar formalmente os princípios de design de software DRY (Don't Repeat Yourself) e SOLID como pilares fundamentais** para todo o desenvolvimento futuro no projeto `agent-tools-toolkit`.

Essa decisão será materializada através da inclusão de uma seção explícita sobre estes princípios no guia de desenvolvimento principal (`docs/contribuicao/diretrizes/copilot-instructions.md`), com definições claras e exemplos práticos contextualizados ao nosso projeto.

## Opções Consideradas

1.  **Manter o Status Quo**: Continuar o desenvolvimento sem diretrizes formais, confiando na experiência individual dos desenvolvedores.

    - _Prós_: Nenhuma sobrecarga inicial de documentação ou treinamento.
    - _Contras_: Risco inaceitável de aumento exponencial do débito técnico, inconsistência no código e dificuldades de escalabilidade da equipe e do projeto.

2.  **Adotar um Framework de Qualidade Abrangente (ex: Clean Architecture)**: Implementar uma arquitetura mais rígida e em camadas.

    - _Prós_: Máxima separação de responsabilidades e testabilidade.
    - _Contras_: Exigiria uma refatoração massiva e imediata do código existente, o que seria custoso e arriscado. Considerado um passo muito grande para o estágio atual do projeto.

3.  **Adotar Formalmente Princípios Fundamentais (SOLID e DRY)**: Formalizar e disseminar os princípios básicos de bom design de software.
    - _Prós_: Fornece um framework mental claro para tomar boas decisões de design sem impor uma estrutura arquitetural rígida. Permite a refatoração incremental em direção a um código mais limpo. É uma base para futuras decisões arquiteturais (como a adoção da Clean Architecture).
    - _Contras_: Menos prescritivo que uma arquitetura completa, dependendo da disciplina da equipe para ser aplicado consistentemente.

A Opção 3 foi escolhida por ser a mais pragmática, oferecendo o melhor equilíbrio entre melhoria de qualidade e esforço de implementação.

## Consequências

### Positivas

- **Clareza e Consistência**: Todos os desenvolvedores terão uma referência comum para o que constitui um "bom código" dentro do projeto.
- **Manutenibilidade Aprimorada**: O código se tornará mais fácil de entender, modificar e depurar, pois as responsabilidades serão mais claras e a duplicação será reduzida.
- **Facilidade de Extensão**: O Princípio Aberto/Fechado (OCP) e o Princípio da Inversão de Dependência (DIP) facilitarão a adição de novas ferramentas sem modificar o núcleo do sistema.
- **Melhor Testabilidade**: O Princípio da Responsabilidade Única (SRP) levará a classes e funções menores e mais focadas, que são inerentemente mais fáceis de testar de forma isolada.
- **Onboarding Acelerado**: Novos membros da equipe terão um guia claro sobre os padrões de qualidade esperados.

### Negativas ou Trade-offs

- **Curva de Aprendizagem Inicial**: Desenvolvedores menos familiarizados com SOLID podem precisar de um tempo para internalizar os conceitos. A documentação com exemplos práticos visa mitigar isso.
- **Overhead de Design**: Pode haver um pequeno aumento no tempo de design inicial para garantir que as novas implementações sigam os princípios. Este é um investimento que se paga a longo prazo com a redução do tempo de manutenção.
