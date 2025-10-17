# Validação de Conformidade com Templates

## Visão Geral

O sistema de validação de conformidade com templates garante que os documentos sigam a estrutura e os padrões definidos pelos templates do TemplateEngine. Esta funcionalidade foi implementada como parte da Tarefa 3 do projeto de organização profissional da documentação.

## Funcionalidades Principais

### 1. Validação de Conformidade (`validate_template_conformance`)

Valida se um documento está em conformidade com seu template correspondente:

```python
from src.agent_tools.documentation.template_engine import TemplateEngine
from src.agent_tools.documentation.models import DocumentType

engine = TemplateEngine()
result = engine.validate_template_conformance(content, DocumentType.API)

print(f"Pontuação de conformidade: {result['conformance_score']:.1f}%")
print(f"Válido: {result['valid']}")
print(f"Seções ausentes: {result['missing_sections']}")
```

### 2. Correspondência Flexível de Seções

O sistema suporta correspondência inteligente entre seções em diferentes idiomas:

- **Português ↔ Inglês**: "Visão Geral" ↔ "Overview"
- **Sinônimos**: "Autenticação" ↔ "Authentication" ↔ "Auth"
- **Correspondência parcial**: "API" encontra "API Reference"

### 3. Relatórios de Conformidade

Gera relatórios detalhados e legíveis:

```python
report = engine.generate_conformance_report(content, DocumentType.API)
print(report)
```

Exemplo de saída:
```markdown
# Template Conformance Report

**Document Type:** api
**Conformance Score:** 85.2/100
**Status:** ✅ PASS

## Summary
- Template sections found: 6/8
- Placeholder coverage: 75.0%
- Errors: 0
- Warnings: 2

## ⚠️ Warnings
- Missing recommended section: rate_limiting
- Missing recommended section: versioning
```

## Integração com ValidationSystem

A validação de conformidade está integrada ao sistema de validação geral:

```python
from src.agent_tools.documentation.validation import ValidationSystem

validator = ValidationSystem(".")
result = validator.validate_with_template_conformance("api-docs.md", DocumentType.API)

print(f"Pontuação geral: {result['overall_score']:.1f}")
print(f"Relatório de conformidade: {result['conformance_report']}")
```

## Tipos de Validação

### Seções Obrigatórias vs. Opcionais

O sistema diferencia entre seções obrigatórias e opcionais baseado no tipo de documento:

**API Documentation (obrigatórias):**
- Visão Geral / Overview
- Endpoints
- Autenticação / Authentication

**API Documentation (opcionais):**
- Exemplos / Examples
- Limitação de Taxa / Rate Limiting
- Versionamento / Versioning

### Pontuação de Conformidade

A pontuação é calculada baseada em:

1. **Seções obrigatórias presentes** (peso alto)
2. **Cobertura de placeholders** (conteúdo significativo nas seções)
3. **Estrutura do documento** (hierarquia de cabeçalhos)
4. **Qualidade geral** (seções não vazias, formatação adequada)

Fórmula:
```
score = base_score - (missing_required * 20) - (extra_sections * 2)
score *= (placeholder_coverage / 100)
score -= (errors * 10) - (warnings * 3)
```

## Mapeamento de Seções

### Seções Comuns (Português ↔ Inglês)

| Português | Inglês | Alternativas |
|-----------|--------|--------------|
| Visão Geral | Overview | Introduction, About |
| Autenticação | Authentication | Auth, Login |
| Endpoints | API | Routes, Methods |
| Exemplos | Examples | Samples, Demo |
| Instalação | Installation | Install, Setup |
| Configuração | Configuration | Config, Settings |
| Uso | Usage | How to Use, Getting Started |
| Solução de Problemas | Troubleshooting | FAQ, Problems |

## Casos de Uso

### 1. Validação Durante Criação de Documentos

```python
# Ao criar um novo documento API
content = create_api_documentation()
validation = engine.validate_template_conformance(content, DocumentType.API)

if not validation['valid']:
    print("Documento não está em conformidade:")
    for error in validation['errors']:
        print(f"- {error}")
```

### 2. Auditoria de Documentação Existente

```python
# Verificar conformidade de todos os documentos API
for doc_path in find_api_docs():
    result = validator.validate_with_template_conformance(doc_path, DocumentType.API)
    if result['overall_score'] < 70:
        print(f"Documento {doc_path} precisa de melhorias: {result['overall_score']:.1f}%")
```

### 3. Integração em CI/CD

```python
# Script de validação para pipeline
def validate_documentation():
    validator = ValidationSystem(".")
    failed_docs = []
    
    for doc_file in get_documentation_files():
        doc_type = determine_document_type(doc_file)
        result = validator.validate_with_template_conformance(doc_file, doc_type)
        
        if result['overall_score'] < 80:  # Threshold mínimo
            failed_docs.append((doc_file, result['overall_score']))
    
    if failed_docs:
        print("Documentos abaixo do padrão de qualidade:")
        for doc, score in failed_docs:
            print(f"- {doc}: {score:.1f}%")
        return False
    
    return True
```

## Configuração e Personalização

### Templates Customizados

É possível definir templates customizados por projeto:

```json
{
  "custom_templates": [
    {
      "name": "custom_api",
      "doc_type": "api",
      "content": "# {{title}}\n\n## Custom Section\n\n{{custom_content}}",
      "placeholders": {
        "title": "API Documentation",
        "custom_content": "Custom content here"
      }
    }
  ],
  "application_rules": {
    ".*api.*\\.md$": "api"
  }
}
```

### Regras de Validação Personalizadas

```python
# Configurar seções obrigatórias por tipo de documento
custom_rules = {
    DocumentType.API: {
        'required_sections': ['overview', 'endpoints', 'authentication'],
        'optional_sections': ['examples', 'rate_limiting'],
        'min_conformance_score': 80
    }
}
```

## Troubleshooting

### Problemas Comuns

**1. Seções não reconhecidas**
- Verifique se os nomes das seções seguem os padrões esperados
- Use o mapeamento de seções para correspondência flexível

**2. Pontuação baixa de conformidade**
- Verifique se todas as seções obrigatórias estão presentes
- Certifique-se de que as seções têm conteúdo significativo (>10 caracteres)

**3. Falsos positivos em validação**
- Ajuste os thresholds de pontuação conforme necessário
- Considere adicionar seções ao mapeamento flexível

### Debug e Logs

```python
# Ativar logs detalhados
import logging
logging.basicConfig(level=logging.DEBUG)

# Verificar detalhes da validação
result = engine.validate_template_conformance(content, doc_type)
print(f"Seções encontradas: {result['template_sections_found']}")
print(f"Seções totais: {result['template_sections_total']}")
print(f"Cobertura de placeholders: {result['placeholder_coverage']:.1f}%")
```

## Próximos Passos

1. **Métricas Avançadas**: Implementar análise de qualidade de conteúdo
2. **Templates Dinâmicos**: Suporte a templates que se adaptam ao contexto
3. **Validação Semântica**: Verificar se o conteúdo faz sentido no contexto
4. **Integração com IDEs**: Plugins para validação em tempo real