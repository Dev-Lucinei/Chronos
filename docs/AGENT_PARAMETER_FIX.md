# Correção do Problema de Parâmetros do Agente

## 🔍 **Problema Identificado**

### **Sintomas**
- Agente passa nome do arquivo (`"self_corretion_tool.py"`) em vez do conteúdo
- Validation_tool recebe string literal em vez do código fonte
- Score baixo (11.2%) devido à falta de conteúdo para análise

### **Causa Raiz**
O agente não está detectando que quando o usuário diz:
```
"analise o código `self_corretion_tool.py`"
```

Ele deveria:
1. Detectar que `self_corretion_tool.py` é um arquivo
2. Ler o conteúdo do arquivo
3. Passar o conteúdo como `implementation_code`

Mas está fazendo:
1. Extrair `"self_corretion_tool.py"` como string literal
2. Passar a string como `implementation_code`

## 🔧 **Solução Necessária**

### **Abordagem 1: Correção na Extração de Parâmetros**
O agente precisa de lógica para detectar arquivos mencionados pelo usuário:

```python
def _extract_file_content_if_needed(self, parameters: dict) -> dict:
    """Detecta se parâmetros contêm nomes de arquivo e carrega o conteúdo."""
    
    # Para validate_implementation, verificar se implementation_code é um arquivo
    if 'implementation_code' in parameters:
        code_param = parameters['implementation_code']
        
        # Detectar se é um nome de arquivo
        if (isinstance(code_param, str) and 
            len(code_param) < 100 and  # Nomes de arquivo são curtos
            ('.' in code_param and code_param.endswith('.py'))):
            
            # Tentar ler o arquivo
            try:
                file_path = f"src/agent_tools/methodology/{code_param}"
                with open(file_path, 'r', encoding='utf-8') as f:
                    parameters['implementation_code'] = f.read()
                logging.info(f"Arquivo {code_param} carregado automaticamente")
            except FileNotFoundError:
                # Tentar outros caminhos
                for path_prefix in ['', 'src/', 'src/agent_tools/']:
                    try:
                        full_path = f"{path_prefix}{code_param}"
                        with open(full_path, 'r', encoding='utf-8') as f:
                            parameters['implementation_code'] = f.read()
                        logging.info(f"Arquivo encontrado em {full_path}")
                        break
                    except FileNotFoundError:
                        continue
                else:
                    logging.warning(f"Arquivo {code_param} não encontrado")
    
    return parameters
```

### **Abordagem 2: Melhoria na Interpretação de Intenção**
Adicionar lógica específica para `validate_implementation`:

```python
elif intent == 'validate_implementation':
    # Extrair arquivo mencionado
    import re
    
    # Procurar por arquivos .py mencionados
    file_pattern = r'`([^`]+\.py)`|"([^"]+\.py)"|\'([^\']+\.py)\'|(\w+\.py)'
    file_match = re.search(file_pattern, user_input)
    
    if file_match:
        filename = next(group for group in file_match.groups() if group)
        
        # Tentar ler o arquivo
        file_paths = [
            filename,
            f"src/agent_tools/methodology/{filename}",
            f"src/agent_tools/tools/{filename}",
            f"src/{filename}"
        ]
        
        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    parameters['implementation_code'] = f.read()
                
                # Extrair descrição da tarefa do comando
                task_desc = f"Validar implementação da ferramenta {filename}"
                if 'requisitos' in user_input.lower():
                    task_desc += " conforme requisitos documentados"
                
                parameters['task_description'] = task_desc
                break
            except FileNotFoundError:
                continue
        else:
            # Se não encontrou o arquivo, usar o nome como código (comportamento atual)
            parameters['implementation_code'] = filename
            parameters['task_description'] = f"Análise do arquivo {filename}"
```

## 🎯 **Implementação Recomendada**

A correção deve ser feita no `agent_presenter.py` na função que processa parâmetros antes de executar as ferramentas.

### **Localização da Correção**
- **Arquivo**: `src/agent_tools/core/agent_presenter.py`
- **Função**: `_prepare_tool_parameters()` ou similar
- **Momento**: Antes de chamar `self._handle_tool_execution()`

### **Teste da Correção**
Após implementar, testar com:
```
"use a ferramenta validation_tool para analisar o código `self_correction_tool.py`"
```

Resultado esperado:
- ✅ Arquivo lido automaticamente
- ✅ Conteúdo passado para validation_tool
- ✅ Score melhorado (>70%)
- ✅ Análise detalhada do código fonte

## 📊 **Impacto Esperado**

### Antes da Correção
```
❌ Score: 0.11/1.00 (11.2%)
❌ Critérios: 2/17
❌ Mensagem: "código-fonte não foi fornecido"
```

### Após a Correção
```
✅ Score: >0.70/1.00 (>70%)
✅ Critérios: >15/17
✅ Análise completa do código fonte
```

Esta correção resolverá o problema fundamental de como o agente processa arquivos mencionados pelo usuário, melhorando significativamente a experiência de uso das ferramentas de validação.