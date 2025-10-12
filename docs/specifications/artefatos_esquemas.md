# Schemas de Dados para Artefatos do Agente

**Data**: 20 de Julho de 2024
**Versão**: 1.0
**Tarefa do Plano de Ação**: T2.3

## 1. Visão Geral

Este documento define os modelos de dados formais, em formato JSON Schema, para os artefatos de desenvolvimento gerados pelas Ferramentas Metodológicas. O objetivo é garantir a consistência, validade e interoperabilidade dos dados trocados entre as ferramentas e o `MethodologyConductor`.

Estes schemas servirão como a "fonte da verdade" para a estrutura dos documentos `requirements.md`, `design.md` e `tasks.md`. Embora os arquivos sejam gerados em Markdown, a estrutura subjacente deve ser validável contra estes schemas.

---

## 2. Schema para `requirements.md`

Este schema define a estrutura para um documento de requisitos, baseado em User Stories e Critérios de Aceitação no formato EARS.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Schema de Requisitos",
  "description": "Define a estrutura de um documento de requisitos com User Stories e Critérios de Aceitação.",
  "type": "object",
  "properties": {
    "introduction": {
      "description": "Breve descrição da funcionalidade e seu propósito.",
      "type": "string"
    },
    "user_stories": {
      "description": "Lista de User Stories que descrevem as necessidades do usuário.",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "title": { "type": "string" },
          "as_a": { "type": "string", "description": "O tipo de usuário." },
          "i_want_to": { "type": "string", "description": "A funcionalidade desejada." },
          "so_that": { "type": "string", "description": "O benefício ou valor." },
          "acceptance_criteria": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "description": { "type": "string", "description": "Descrição do critério no formato EARS." }
              },
              "required": ["description"]
            }
          }
        },
        "required": ["title", "as_a", "i_want_to", "so_that", "acceptance_criteria"]
      }
    },
    "non_functional_requirements": {
      "description": "Requisitos não funcionais como performance, segurança, etc.",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "category": { "type": "string", "enum": ["Performance", "Security", "Usability", "Compatibility"] },
          "requirement": { "type": "string" }
        },
        "required": ["category", "requirement"]
      }
    }
  },
  "required": ["introduction", "user_stories"]
}
```

---

## 3. Schema para `design.md`

Este schema define a estrutura para um documento de design de arquitetura, incluindo componentes, fluxos de dados e decisões de design.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Schema de Design de Arquitetura",
  "description": "Define a estrutura de um documento de design técnico.",
  "type": "object",
  "properties": {
    "overview": {
      "description": "Descrição de alto nível da solução proposta.",
      "type": "string"
    },
    "architecture_diagram": {
      "description": "Código Mermaid.js para o diagrama de arquitetura (ex: C4, fluxo de dados).",
      "type": "string"
    },
    "components": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "name": { "type": "string" },
          "responsibility": { "type": "string" }
        },
        "required": ["name", "responsibility"]
      }
    },
    "design_decisions": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "decision": { "type": "string" },
          "rationale": { "type": "string", "description": "Justificativa para a decisão tomada." },
          "alternatives_considered": { "type": "array", "items": { "type": "string" } }
        },
        "required": ["decision", "rationale"]
      }
    }
  },
  "required": ["overview", "architecture_diagram", "components", "design_decisions"]
}
```

---

## 4. Schema para `tasks.md` (ou `action_plan.yaml`)

Este schema formaliza a estrutura do plano de implementação, que é decomposto a partir do documento de design.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Schema do Plano de Implementação",
  "description": "Define a estrutura de um plano de tarefas sequencial.",
  "type": "object",
  "properties": {
    "tasks": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": { "type": "string", "pattern": "^T[0-9]+\\.[0-9]+$" },
          "description": { "type": "string" },
          "deliverable": { "type": "string" },
          "dependencies": { "type": "array", "items": { "type": "string" } }
        },
        "required": ["id", "description", "deliverable", "dependencies"]
      }
    }
  },
  "required": ["tasks"]
}
```