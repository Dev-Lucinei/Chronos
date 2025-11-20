"""
Template engine for standardizing documentation format and structure.

This module provides the TemplateEngine class that applies standardized templates
to different types of documentation, ensuring consistency across the project.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .models import DocumentType


class Template:
    """Represents a documentation template."""
    
    def __init__(self, name: str, content: str, placeholders: Dict[str, str] = None):
        """Initialize template with content and placeholders."""
        self.name = name
        self.content = content
        self.placeholders = placeholders or {}
    
    def render(self, **kwargs) -> str:
        """Render template with provided values."""
        rendered = self.content
        
        # Replace placeholders
        for placeholder, default_value in self.placeholders.items():
            value = kwargs.get(placeholder, default_value)
            rendered = rendered.replace(f"{{{{{placeholder}}}}}", str(value))
        
        return rendered


class TemplateEngine:
    """Engine for applying templates to documentation."""
    
    def __init__(self):
        """Initialize template engine with built-in templates."""
        self.templates = {}
        self._load_builtin_templates()
    
    def _load_builtin_templates(self):
        """Load built-in templates for different document types."""
        
        # Main documentation portal template
        self.templates[DocumentType.README] = Template(
            name="main_index",
            content="""# {{title}}

{{description}}

## Navegação

### 📚 [Documentação Técnica](tecnica/)
- Referência da API
- Documentação de Arquitetura  
- Detalhes de Implementação

### 👥 [Documentação do Usuário](usuario/)
- Guias do Usuário
- Tutoriais
- Solução de Problemas

### 📋 [Especificações](especificacoes/)
- Requisitos
- Documentos de Design
- Lista de Tarefas

### 📊 [Documentação Executiva](executivo/)
- Relatórios de Status
- Resumos Executivos
- Roadmap do Projeto

### 🤝 [Contribuição](contribuicao/)
- Diretrizes de Contribuição
- Configuração de Desenvolvimento
- Padrões de Código

---

*Última atualização: {{last_updated}}*
*Total de documentos: {{total_docs}}*
""",
            placeholders={
                "title": "Documentação do Projeto",
                "description": "Bem-vindo ao portal de documentação do projeto.",
                "last_updated": datetime.now().strftime("%d/%m/%Y"),
                "total_docs": "0"
            }
        )
        
        # Technical index template
        self.templates["technical_index"] = Template(
            name="technical_index", 
            content="""# Documentação Técnica

Esta seção contém documentação técnica para desenvolvedores e administradores de sistema.

## Documentação da API
{{api_docs}}

## Arquitetura
{{architecture_docs}}

## Detalhes de Implementação
{{implementation_docs}}

## Links Rápidos
- [Documentação Principal](../index.md)
- [Documentação do Usuário](../usuario/index.md)
- [Diretrizes de Contribuição](../contribuicao/index.md)

---

*Última atualização: {{last_updated}}*
""",
            placeholders={
                "api_docs": "- Nenhuma documentação de API disponível",
                "architecture_docs": "- Nenhuma documentação de arquitetura disponível", 
                "implementation_docs": "- Nenhuma documentação de implementação disponível",
                "last_updated": datetime.now().strftime("%d/%m/%Y")
            }
        )
        
        # API documentation template
        self.templates[DocumentType.API] = Template(
            name="api_template",
            content="""# {{title}}

{{description}}

## Visão Geral

{{overview}}

## Autenticação

{{authentication}}

## Endpoints

{{endpoints}}

## Modelos de Dados

{{data_models}}

## Tratamento de Erros

{{error_handling}}

## Exemplos de Uso

{{examples}}

## Limitação de Taxa

{{rate_limiting}}

## Códigos de Status HTTP

{{status_codes}}

## Versionamento

{{versioning}}

---

*Versão da API: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Documentação da API",
                "description": "Documentação da API do serviço.",
                "overview": "Esta API fornece funcionalidades para...",
                "authentication": "### Autenticação por Token\n\nTodos os endpoints requerem autenticação via token Bearer.",
                "endpoints": "### GET /api/v1/endpoint\n\n**Descrição:** Descrição do endpoint\n\n**Parâmetros:**\n- `param1` (string): Descrição do parâmetro\n\n**Resposta:**\n```json\n{\n  \"status\": \"success\",\n  \"data\": {}\n}\n```",
                "data_models": "### Modelo Principal\n\n```json\n{\n  \"id\": \"string\",\n  \"name\": \"string\",\n  \"created_at\": \"datetime\"\n}\n```",
                "error_handling": "### Formato de Erro Padrão\n\n```json\n{\n  \"error\": {\n    \"code\": \"ERROR_CODE\",\n    \"message\": \"Descrição do erro\",\n    \"details\": {}\n  }\n}\n```",
                "examples": "### Exemplo de Requisição\n\n```bash\ncurl -X GET \"https://api.example.com/v1/endpoint\" \\\n  -H \"Authorization: Bearer YOUR_TOKEN\"\n```",
                "rate_limiting": "- 1000 requisições por hora por token\n- Headers de rate limit incluídos na resposta",
                "status_codes": "- `200` - Sucesso\n- `400` - Requisição inválida\n- `401` - Não autorizado\n- `404` - Recurso não encontrado\n- `500` - Erro interno do servidor",
                "versioning": "A API utiliza versionamento semântico. Versão atual: v1",
                "version": "1.0.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Architecture documentation template
        self.templates[DocumentType.ARCHITECTURE] = Template(
            name="architecture_template",
            content="""# {{title}}

{{description}}

## Visão Geral da Arquitetura

{{overview}}

## Componentes Principais

{{components}}

## Fluxo de Dados

{{data_flow}}

## Tecnologias Utilizadas

{{technologies}}

## Padrões Arquiteturais

{{patterns}}

## Diagramas

{{diagrams}}

## Decisões Arquiteturais

{{decisions}}

## Considerações de Performance

{{performance}}

## Segurança

{{security}}

## Escalabilidade

{{scalability}}

---

*Versão da Arquitetura: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Documentação de Arquitetura",
                "description": "Documentação da arquitetura do sistema.",
                "overview": "O sistema segue uma arquitetura modular baseada em...",
                "components": "### Componente 1\n\n**Responsabilidade:** Descrição da responsabilidade\n\n**Tecnologias:** Lista de tecnologias utilizadas",
                "data_flow": "```mermaid\ngraph TD\n    A[Cliente] --> B[API Gateway]\n    B --> C[Serviço]\n    C --> D[Banco de Dados]\n```",
                "technologies": "- **Backend:** Python, FastAPI\n- **Banco de Dados:** PostgreSQL\n- **Cache:** Redis\n- **Mensageria:** RabbitMQ",
                "patterns": "- **MVC (Model-View-Controller)**\n- **Repository Pattern**\n- **Dependency Injection**",
                "diagrams": "### Diagrama de Componentes\n\n[Inserir diagrama aqui]",
                "decisions": "### ADR-001: Escolha do Framework\n\n**Status:** Aceito\n**Contexto:** Necessidade de framework web rápido\n**Decisão:** Utilizar FastAPI\n**Consequências:** Performance melhorada, tipagem estática",
                "performance": "- Tempo de resposta médio: < 200ms\n- Throughput: 1000 req/s\n- Uso de cache para otimização",
                "security": "- Autenticação JWT\n- HTTPS obrigatório\n- Validação de entrada\n- Rate limiting",
                "scalability": "- Arquitetura horizontal\n- Load balancing\n- Auto-scaling baseado em métricas",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Implementation documentation template
        self.templates[DocumentType.IMPLEMENTATION] = Template(
            name="implementation_template",
            content="""# {{title}}

{{description}}

## Estrutura do Projeto

{{project_structure}}

## Configuração do Ambiente

{{environment_setup}}

## Dependências

{{dependencies}}

## Instalação

{{installation}}

## Configuração

{{configuration}}

## Execução

{{execution}}

## Testes

{{testing}}

## Build e Deploy

{{build_deploy}}

## Monitoramento e Logs

{{monitoring}}

## Troubleshooting

{{troubleshooting}}

## Contribuição

{{contributing}}

---

*Versão da Implementação: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Documentação de Implementação",
                "description": "Guia de implementação e desenvolvimento do sistema.",
                "project_structure": "```\nproject/\n├── src/\n│   ├── models/\n│   ├── services/\n│   └── controllers/\n├── tests/\n├── docs/\n└── requirements.txt\n```",
                "environment_setup": "### Pré-requisitos\n\n- Python 3.8+\n- PostgreSQL 12+\n- Redis 6+\n\n### Configuração do Ambiente Virtual\n\n```bash\npython -m venv venv\nsource venv/bin/activate  # Linux/Mac\nvenv\\Scripts\\activate     # Windows\n```",
                "dependencies": "### Dependências Principais\n\n```txt\nfastapi==0.68.0\nuvicorn==0.15.0\nsqlalchemy==1.4.23\npsycopg2-binary==2.9.1\n```",
                "installation": "```bash\n# Clone o repositório\ngit clone https://github.com/user/project.git\ncd project\n\n# Instale as dependências\npip install -r requirements.txt\n\n# Configure o banco de dados\npython manage.py migrate\n```",
                "configuration": "### Variáveis de Ambiente\n\n```env\nDATABASE_URL=postgresql://user:pass@localhost/db\nREDIS_URL=redis://localhost:6379\nSECRET_KEY=your-secret-key\n```",
                "execution": "### Desenvolvimento\n\n```bash\npython main.py\n# ou\nuvicorn main:app --reload\n```\n\n### Produção\n\n```bash\ngunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker\n```",
                "testing": "```bash\n# Executar todos os testes\npytest\n\n# Executar com cobertura\npytest --cov=src\n\n# Executar testes específicos\npytest tests/test_models.py\n```",
                "build_deploy": "### Build\n\n```bash\ndocker build -t app:latest .\n```\n\n### Deploy\n\n```bash\ndocker-compose up -d\n```",
                "monitoring": "### Logs\n\n- Logs da aplicação: `/var/log/app.log`\n- Logs de erro: `/var/log/error.log`\n\n### Métricas\n\n- Prometheus: `http://localhost:9090`\n- Grafana: `http://localhost:3000`",
                "troubleshooting": "### Problemas Comuns\n\n**Erro de Conexão com Banco**\n- Verificar se PostgreSQL está rodando\n- Validar credenciais no arquivo .env\n\n**Performance Lenta**\n- Verificar índices do banco\n- Analisar queries lentas",
                "contributing": "1. Fork o projeto\n2. Crie uma branch para sua feature\n3. Commit suas mudanças\n4. Push para a branch\n5. Abra um Pull Request",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # User guide template
        self.templates[DocumentType.USER_GUIDE] = Template(
            name="user_guide_template",
            content="""# {{title}}

{{description}}

## Pré-requisitos

{{prerequisites}}

## Primeiros Passos

{{getting_started}}

## Guia Passo a Passo

{{steps}}

## Configuração

{{configuration}}

## Funcionalidades Principais

{{main_features}}

## Exemplos Práticos

{{examples}}

## Solução de Problemas

{{troubleshooting}}

## Uso Avançado

{{advanced_usage}}

## Perguntas Frequentes (FAQ)

{{faq}}

## Documentação Relacionada

{{related_docs}}

## Suporte

{{support}}

---

*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Guia do Usuário",
                "description": "Este guia irá ajudá-lo a utilizar o sistema de forma eficiente.",
                "prerequisites": "- Acesso ao sistema\n- Navegador web atualizado\n- Credenciais de login válidas",
                "getting_started": "### Primeiro Acesso\n\n1. Acesse o sistema através do link fornecido\n2. Faça login com suas credenciais\n3. Complete o setup inicial do perfil",
                "steps": "### 1. Configuração Inicial\n\nDescrição do primeiro passo...\n\n### 2. Configuração de Preferências\n\nDescrição do segundo passo...\n\n### 3. Primeiro Uso\n\nDescrição do terceiro passo...",
                "configuration": "### Configurações Básicas\n\n- **Idioma:** Português (Brasil)\n- **Fuso Horário:** America/Sao_Paulo\n- **Notificações:** Ativadas por padrão\n\n### Configurações Avançadas\n\n- Personalização da interface\n- Configuração de integrações",
                "main_features": "### Funcionalidade 1\n\nDescrição e como usar...\n\n### Funcionalidade 2\n\nDescrição e como usar...",
                "examples": "### Exemplo 1: Caso de Uso Básico\n\n1. Passo 1\n2. Passo 2\n3. Resultado esperado\n\n### Exemplo 2: Caso de Uso Avançado\n\n1. Passo 1\n2. Passo 2\n3. Resultado esperado",
                "troubleshooting": "### Problemas Comuns\n\n**Não consigo fazer login**\n- Verifique suas credenciais\n- Limpe o cache do navegador\n- Entre em contato com o suporte\n\n**Sistema está lento**\n- Verifique sua conexão com a internet\n- Feche outras abas do navegador\n- Tente novamente mais tarde",
                "advanced_usage": "### Funcionalidades Avançadas\n\n- Automação de tarefas\n- Integração com outras ferramentas\n- Personalização avançada da interface",
                "faq": "**P: Como altero minha senha?**\nR: Acesse Configurações > Segurança > Alterar Senha\n\n**P: Posso usar o sistema offline?**\nR: Não, o sistema requer conexão com a internet",
                "related_docs": "- [Manual de Administração](admin-guide.md)\n- [Documentação da API](api-docs.md)\n- [Guia de Troubleshooting](troubleshooting.md)",
                "support": "### Canais de Suporte\n\n- **Email:** suporte@empresa.com\n- **Chat:** Disponível no sistema\n- **Telefone:** (11) 1234-5678\n- **Horário:** Segunda a Sexta, 9h às 18h",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Tutorial template
        self.templates[DocumentType.TUTORIAL] = Template(
            name="tutorial_template",
            content="""# {{title}}

{{description}}

## Objetivo do Tutorial

{{objective}}

## Pré-requisitos

{{prerequisites}}

## Tempo Estimado

{{estimated_time}}

## Materiais Necessários

{{materials}}

## Passo a Passo

{{steps}}

## Verificação dos Resultados

{{verification}}

## Próximos Passos

{{next_steps}}

## Recursos Adicionais

{{additional_resources}}

## Problemas Conhecidos

{{known_issues}}

---

*Nível: {{level}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Tutorial",
                "description": "Tutorial passo a passo para aprender...",
                "objective": "Ao final deste tutorial, você será capaz de...",
                "prerequisites": "- Conhecimento básico de...\n- Acesso ao sistema\n- Ferramentas instaladas",
                "estimated_time": "⏱️ **30 minutos**",
                "materials": "- Computador com acesso à internet\n- Editor de texto\n- Conta no sistema",
                "steps": "### Passo 1: Preparação\n\nDescrição detalhada do primeiro passo...\n\n```bash\n# Exemplo de comando\ncomando exemplo\n```\n\n### Passo 2: Implementação\n\nDescrição detalhada do segundo passo...\n\n### Passo 3: Finalização\n\nDescrição detalhada do terceiro passo...",
                "verification": "Para verificar se tudo funcionou corretamente:\n\n1. Execute o comando de teste\n2. Verifique a saída esperada\n3. Confirme que não há erros",
                "next_steps": "- [Tutorial Avançado](tutorial-avancado.md)\n- [Documentação Completa](docs.md)\n- [Exemplos Práticos](exemplos.md)",
                "additional_resources": "- [Documentação Oficial](https://docs.example.com)\n- [Vídeos Tutoriais](https://youtube.com/playlist)\n- [Comunidade](https://forum.example.com)",
                "known_issues": "- **Problema 1:** Descrição e solução\n- **Problema 2:** Descrição e solução",
                "level": "Iniciante",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Troubleshooting template
        self.templates[DocumentType.TROUBLESHOOTING] = Template(
            name="troubleshooting_template",
            content="""# {{title}}

{{description}}

## Problemas Comuns

{{common_issues}}

## Diagnóstico

{{diagnostics}}

## Soluções Rápidas

{{quick_fixes}}

## Problemas de Performance

{{performance_issues}}

## Problemas de Conectividade

{{connectivity_issues}}

## Problemas de Configuração

{{configuration_issues}}

## Logs e Monitoramento

{{logs_monitoring}}

## Quando Contatar o Suporte

{{support_escalation}}

## Ferramentas de Diagnóstico

{{diagnostic_tools}}

---

*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Guia de Solução de Problemas",
                "description": "Guia para identificar e resolver problemas comuns do sistema.",
                "common_issues": "### Erro de Login\n\n**Sintomas:** Não consegue fazer login\n**Causa:** Credenciais inválidas ou expiradas\n**Solução:** Verificar credenciais e resetar senha se necessário\n\n### Sistema Lento\n\n**Sintomas:** Interface responde lentamente\n**Causa:** Sobrecarga do servidor ou problemas de rede\n**Solução:** Aguardar alguns minutos ou limpar cache do navegador",
                "diagnostics": "### Verificações Básicas\n\n1. **Status do Sistema**\n   ```bash\n   curl -I https://api.sistema.com/health\n   ```\n\n2. **Conectividade de Rede**\n   ```bash\n   ping sistema.com\n   ```\n\n3. **Logs da Aplicação**\n   ```bash\n   tail -f /var/log/sistema.log\n   ```",
                "quick_fixes": "- **Limpar cache do navegador:** Ctrl+Shift+Del\n- **Reiniciar o navegador:** Fechar e abrir novamente\n- **Verificar conexão:** Testar outros sites\n- **Atualizar página:** F5 ou Ctrl+F5",
                "performance_issues": "### Sistema Lento\n\n**Possíveis Causas:**\n- Alto volume de usuários\n- Problemas de rede\n- Cache desatualizado\n\n**Soluções:**\n- Aguardar redução da carga\n- Verificar conexão de internet\n- Limpar cache do navegador",
                "connectivity_issues": "### Não Consegue Acessar o Sistema\n\n**Verificações:**\n1. Conexão com internet funcionando?\n2. URL está correta?\n3. Firewall bloqueando acesso?\n4. Proxy configurado corretamente?",
                "configuration_issues": "### Configurações Incorretas\n\n**Sintomas:** Funcionalidades não funcionam como esperado\n**Verificações:**\n- Configurações do usuário\n- Permissões de acesso\n- Configurações do navegador",
                "logs_monitoring": "### Localização dos Logs\n\n- **Logs do Sistema:** `/var/log/sistema/`\n- **Logs de Erro:** `/var/log/sistema/error.log`\n- **Logs de Acesso:** `/var/log/sistema/access.log`\n\n### Monitoramento\n\n- Dashboard: `https://monitor.sistema.com`\n- Alertas por email configurados",
                "support_escalation": "### Contate o Suporte Quando:\n\n- Problema persiste após seguir este guia\n- Erro crítico que impede o trabalho\n- Suspeita de problema de segurança\n- Necessidade de recuperação de dados\n\n### Informações para o Suporte:\n\n- Descrição detalhada do problema\n- Passos para reproduzir\n- Mensagens de erro (screenshots)\n- Horário em que ocorreu\n- Navegador e versão utilizados",
                "diagnostic_tools": "### Ferramentas Úteis\n\n- **Console do Navegador:** F12 > Console\n- **Network Tab:** F12 > Network\n- **Teste de Velocidade:** speedtest.net\n- **DNS Lookup:** nslookup sistema.com",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Requirements template
        self.templates[DocumentType.REQUIREMENTS] = Template(
            name="requirements_template",
            content="""# Documento de Requisitos - {{title}}

## Introdução

{{introduction}}

## Glossário

{{glossary}}

## Requisitos

{{requirements}}

## Critérios de Aceitação Gerais

{{acceptance_criteria}}

## Restrições e Limitações

{{constraints}}

## Dependências

{{dependencies}}

---

*Versão do Documento: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Nome da Funcionalidade",
                "introduction": "Este documento define os requisitos para a implementação de...",
                "glossary": "- **Sistema**: O sistema principal da aplicação\n- **Usuário**: Pessoa que utiliza o sistema\n- **Administrador**: Usuário com privilégios elevados",
                "requirements": "### Requisito 1\n\n**História de Usuário:** Como um usuário, eu quero [funcionalidade], para que eu possa [benefício].\n\n#### Critérios de Aceitação\n\n1. O Sistema DEVE permitir que o usuário...\n2. QUANDO o usuário realizar [ação], O Sistema DEVE [resposta]\n3. SE [condição], ENTÃO O Sistema DEVE [comportamento]\n\n### Requisito 2\n\n**História de Usuário:** Como um administrador, eu quero [funcionalidade], para que eu possa [benefício].\n\n#### Critérios de Aceitação\n\n1. O Sistema DEVE fornecer interface para...\n2. O Sistema DEVE validar...",
                "acceptance_criteria": "- Todos os requisitos devem ser testáveis\n- Interface deve ser responsiva\n- Tempo de resposta máximo de 3 segundos\n- Compatibilidade com navegadores modernos",
                "constraints": "### Técnicas\n- Deve usar tecnologias existentes no projeto\n- Compatível com banco de dados atual\n\n### Negócio\n- Orçamento limitado a R$ X\n- Prazo de entrega: [data]\n\n### Regulamentares\n- Conformidade com LGPD\n- Padrões de acessibilidade WCAG 2.1",
                "dependencies": "- Integração com sistema X deve estar funcionando\n- API Y deve estar disponível\n- Módulo Z deve ser implementado primeiro",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Design template
        self.templates[DocumentType.DESIGN] = Template(
            name="design_template",
            content="""# Documento de Design - {{title}}

## Visão Geral

{{overview}}

## Arquitetura

{{architecture}}

## Componentes e Interfaces

{{components}}

## Modelos de Dados

{{data_models}}

## Fluxos de Processo

{{process_flows}}

## Interface do Usuário

{{user_interface}}

## Tratamento de Erros

{{error_handling}}

## Considerações de Performance

{{performance}}

## Segurança

{{security}}

## Estratégia de Testes

{{testing_strategy}}

## Fases de Implementação

{{implementation_phases}}

---

*Versão do Design: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Nome da Funcionalidade",
                "overview": "Este documento de design descreve a implementação de...\n\n### Objetivos\n- Objetivo 1\n- Objetivo 2\n\n### Escopo\n- O que está incluído\n- O que não está incluído",
                "architecture": "### Arquitetura de Alto Nível\n\n```mermaid\ngraph TD\n    A[Cliente] --> B[API Gateway]\n    B --> C[Serviço Principal]\n    C --> D[Banco de Dados]\n```\n\n### Padrões Utilizados\n- Repository Pattern\n- Dependency Injection\n- MVC",
                "components": "### Componente 1: [Nome]\n\n**Responsabilidade:** Descrição da responsabilidade\n\n**Interfaces:**\n- Interface A: Descrição\n- Interface B: Descrição\n\n**Dependências:**\n- Componente X\n- Serviço Y",
                "data_models": "### Modelo Principal\n\n```python\nclass ModeloPrincipal:\n    id: int\n    nome: str\n    criado_em: datetime\n    atualizado_em: datetime\n```\n\n### Relacionamentos\n\n- ModeloPrincipal 1:N ModeloSecundario\n- ModeloPrincipal N:M ModeloTerciario",
                "process_flows": "### Fluxo Principal\n\n1. Usuário inicia ação\n2. Sistema valida entrada\n3. Sistema processa dados\n4. Sistema retorna resultado\n\n```mermaid\nsequenceDiagram\n    participant U as Usuário\n    participant S as Sistema\n    participant D as Banco\n    \n    U->>S: Requisição\n    S->>D: Consulta\n    D->>S: Dados\n    S->>U: Resposta\n```",
                "user_interface": "### Wireframes\n\n[Inserir wireframes aqui]\n\n### Componentes de UI\n\n- Formulário principal\n- Lista de resultados\n- Modal de confirmação\n\n### Responsividade\n\n- Desktop: Layout completo\n- Tablet: Layout adaptado\n- Mobile: Layout simplificado",
                "error_handling": "### Estratégia de Tratamento de Erros\n\n- **Validação de Entrada:** Validar todos os dados de entrada\n- **Erros de Negócio:** Retornar mensagens claras ao usuário\n- **Erros Técnicos:** Log detalhado, mensagem genérica ao usuário\n- **Fallbacks:** Comportamento alternativo quando possível",
                "performance": "### Requisitos de Performance\n\n- Tempo de resposta: < 2 segundos\n- Throughput: 100 req/s\n- Disponibilidade: 99.9%\n\n### Otimizações\n\n- Cache de dados frequentes\n- Paginação de resultados\n- Lazy loading de componentes",
                "security": "### Medidas de Segurança\n\n- Autenticação obrigatória\n- Autorização baseada em roles\n- Validação de entrada\n- Sanitização de dados\n- Logs de auditoria",
                "testing_strategy": "### Tipos de Teste\n\n- **Unitários:** Testar componentes isoladamente\n- **Integração:** Testar interação entre componentes\n- **E2E:** Testar fluxos completos\n- **Performance:** Testar sob carga\n\n### Cobertura de Testes\n\n- Meta: 80% de cobertura\n- Foco em lógica de negócio crítica",
                "implementation_phases": "### Fase 1: Estrutura Base\n- Modelos de dados\n- Interfaces básicas\n\n### Fase 2: Lógica de Negócio\n- Serviços principais\n- Validações\n\n### Fase 3: Interface do Usuário\n- Componentes de UI\n- Integração frontend/backend\n\n### Fase 4: Testes e Otimização\n- Testes automatizados\n- Otimizações de performance",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Tasks template
        self.templates[DocumentType.TASKS] = Template(
            name="tasks_template",
            content="""# Plano de Implementação - {{title}}

## Visão Geral

{{overview}}

## Estrutura das Tarefas

{{task_structure}}

## Lista de Tarefas

{{tasks}}

## Dependências

{{dependencies}}

## Cronograma Estimado

{{timeline}}

## Recursos Necessários

{{resources}}

## Critérios de Conclusão

{{completion_criteria}}

## Riscos e Mitigações

{{risks}}

---

*Versão do Plano: {{version}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Nome da Funcionalidade",
                "overview": "Este plano de implementação detalha as tarefas necessárias para desenvolver...\n\n### Objetivos\n- Implementar funcionalidade X\n- Garantir qualidade e performance\n- Manter compatibilidade com sistema existente",
                "task_structure": "### Convenções\n\n- `[ ]` - Tarefa não iniciada\n- `[-]` - Tarefa em progresso\n- `[x]` - Tarefa concluída\n- `*` - Tarefa opcional\n\n### Numeração\n\n- Tarefas principais: 1, 2, 3...\n- Subtarefas: 1.1, 1.2, 1.3...",
                "tasks": "- [ ] 1. Configurar estrutura base do projeto\n  - Criar modelos de dados\n  - Configurar banco de dados\n  - Estabelecer estrutura de diretórios\n  - _Requisitos: 1.1, 1.2_\n\n- [ ] 1.1 Implementar modelos de dados\n  - Criar classes de modelo\n  - Definir relacionamentos\n  - Implementar validações\n  - _Requisitos: 1.1_\n\n- [ ] 1.2 Configurar banco de dados\n  - Criar migrations\n  - Configurar conexão\n  - Testar conectividade\n  - _Requisitos: 1.2_\n\n- [ ]* 1.3 Escrever testes unitários\n  - Testar modelos de dados\n  - Testar validações\n  - _Requisitos: 1.1_",
                "dependencies": "### Dependências Externas\n\n- API X deve estar disponível\n- Banco de dados Y deve estar configurado\n- Módulo Z deve ser implementado primeiro\n\n### Dependências Internas\n\n- Tarefa 1 deve ser concluída antes da Tarefa 2\n- Tarefa 3.1 depende da conclusão de 2.2",
                "timeline": "### Estimativas de Tempo\n\n- **Fase 1:** 2 semanas\n- **Fase 2:** 3 semanas\n- **Fase 3:** 2 semanas\n- **Testes e Ajustes:** 1 semana\n\n**Total Estimado:** 8 semanas",
                "resources": "### Recursos Humanos\n\n- 1 Desenvolvedor Backend (tempo integral)\n- 1 Desenvolvedor Frontend (meio período)\n- 1 QA Engineer (1 semana)\n\n### Recursos Técnicos\n\n- Ambiente de desenvolvimento\n- Ambiente de testes\n- Ferramentas de CI/CD",
                "completion_criteria": "### Critérios de Aceitação\n\n- [ ] Todos os requisitos implementados\n- [ ] Testes automatizados passando\n- [ ] Code review aprovado\n- [ ] Documentação atualizada\n- [ ] Deploy em ambiente de teste realizado\n\n### Definição de Pronto\n\n- Código revisado e aprovado\n- Testes unitários com cobertura > 80%\n- Documentação técnica atualizada\n- Funcionalidade testada em ambiente de staging",
                "risks": "### Riscos Identificados\n\n**Risco 1: Dependência externa indisponível**\n- Probabilidade: Média\n- Impacto: Alto\n- Mitigação: Implementar fallback ou mock\n\n**Risco 2: Complexidade técnica subestimada**\n- Probabilidade: Alta\n- Impacto: Médio\n- Mitigação: Adicionar buffer de tempo, consultar especialista",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Executive report template
        self.templates[DocumentType.EXECUTIVE_REPORT] = Template(
            name="executive_report_template",
            content="""# {{title}}

## Resumo Executivo

{{executive_summary}}

## Principais Conquistas

{{achievements}}

## Status Atual do Projeto

{{status}}

## Métricas e KPIs

{{metrics}}

## Análise Financeira

{{financial_analysis}}

## Desafios e Riscos

{{challenges}}

## Próximos Passos

{{next_steps}}

## Necessidades de Recursos

{{resources}}

## Recomendações

{{recommendations}}

## Impacto no Negócio

{{business_impact}}

---

*Data do Relatório: {{report_date}}*
*Preparado por: {{author}}*
*Período: {{period}}*
""",
            placeholders={
                "title": "Relatório Executivo",
                "executive_summary": "### Visão Geral\n\nO projeto encontra-se em andamento com progresso satisfatório. As principais metas do período foram atingidas, com alguns desafios identificados que estão sendo endereçados pela equipe.\n\n### Destaques do Período\n\n- Implementação de funcionalidades críticas\n- Melhoria na performance do sistema\n- Redução de bugs reportados em 30%",
                "achievements": "### Marcos Alcançados\n\n- ✅ **Funcionalidade X implementada** - Entregue no prazo\n- ✅ **Performance melhorada em 40%** - Superou expectativas\n- ✅ **Integração com sistema Y** - Concluída com sucesso\n- ✅ **Treinamento da equipe** - 100% dos membros capacitados\n\n### Resultados Quantitativos\n\n- 15 funcionalidades entregues\n- 95% de uptime do sistema\n- 200+ testes automatizados implementados",
                "status": "### Status Geral: 🟢 **No Prazo**\n\n**Progresso:** 75% concluído\n\n### Status por Área\n\n| Área | Status | Progresso | Observações |\n|------|--------|-----------|-------------|\n| Desenvolvimento | 🟢 No prazo | 80% | Dentro do cronograma |\n| Testes | 🟡 Atenção | 65% | Precisa acelerar |\n| Documentação | 🟢 No prazo | 70% | Progredindo bem |\n| Deploy | 🔴 Atrasado | 45% | Dependência externa |",
                "metrics": "### Indicadores de Performance\n\n| Métrica | Meta | Atual | Status |\n|---------|------|-------|--------|\n| Tempo de Resposta | < 2s | 1.5s | ✅ |\n| Disponibilidade | 99.5% | 99.7% | ✅ |\n| Bugs Críticos | 0 | 1 | ⚠️ |\n| Satisfação do Cliente | > 4.0 | 4.2 | ✅ |\n\n### Tendências\n\n- Performance: Melhoria constante\n- Qualidade: Estável com tendência de alta\n- Produtividade: 15% acima da média histórica",
                "financial_analysis": "### Orçamento\n\n- **Orçamento Total:** R$ 500.000\n- **Gasto até o momento:** R$ 375.000 (75%)\n- **Projeção para conclusão:** R$ 485.000\n- **Economia projetada:** R$ 15.000 (3%)\n\n### ROI Esperado\n\n- **Investimento:** R$ 500.000\n- **Retorno anual projetado:** R$ 200.000\n- **Payback:** 2.5 anos\n- **ROI em 5 anos:** 200%",
                "challenges": "### Riscos Identificados\n\n🔴 **Alto Risco**\n- **Dependência externa atrasada:** Sistema X não entregue pelo fornecedor\n  - *Impacto:* Atraso de 2 semanas no cronograma\n  - *Mitigação:* Negociação com fornecedor, plano B em desenvolvimento\n\n🟡 **Médio Risco**\n- **Rotatividade da equipe:** 2 desenvolvedores saíram no período\n  - *Impacto:* Redução temporária da velocidade\n  - *Mitigação:* Contratação em andamento, redistribuição de tarefas\n\n### Desafios Técnicos\n\n- Integração com sistema legado mais complexa que previsto\n- Performance em ambiente de produção requer otimização adicional",
                "next_steps": "### Próximas 4 Semanas\n\n**Semana 1-2:**\n- Finalizar integração com sistema Y\n- Implementar funcionalidades pendentes do módulo Z\n- Contratar novos desenvolvedores\n\n**Semana 3-4:**\n- Testes de carga e performance\n- Preparação para deploy em produção\n- Treinamento dos usuários finais\n\n### Próximo Trimestre\n\n- Lançamento da versão 2.0\n- Expansão para novos mercados\n- Implementação de funcionalidades avançadas",
                "resources": "### Recursos Humanos\n\n**Necessidades Imediatas:**\n- 2 Desenvolvedores Sênior (contratação em andamento)\n- 1 DevOps Engineer (aprovação pendente)\n- 1 UX Designer (meio período)\n\n**Orçamento Adicional:**\n- Infraestrutura cloud: +R$ 10.000/mês\n- Licenças de software: +R$ 5.000 (uma vez)\n- Treinamento da equipe: R$ 15.000\n\n### Recursos Técnicos\n\n- Upgrade do ambiente de produção\n- Ferramentas de monitoramento avançado\n- Licenças adicionais de desenvolvimento",
                "recommendations": "### Recomendações Estratégicas\n\n1. **Acelerar contratações:** Priorizar preenchimento das vagas em aberto\n2. **Revisar cronograma:** Considerar ajuste de 2 semanas devido a dependências\n3. **Investir em automação:** Reduzir trabalho manual e aumentar eficiência\n4. **Melhorar comunicação:** Implementar reuniões semanais com stakeholders\n\n### Ações Recomendadas\n\n- [ ] Aprovar orçamento adicional para infraestrutura\n- [ ] Definir plano de contingência para dependências externas\n- [ ] Estabelecer métricas de qualidade mais rigorosas\n- [ ] Criar programa de retenção de talentos",
                "business_impact": "### Impacto Positivo\n\n**Operacional:**\n- Redução de 40% no tempo de processamento\n- Automatização de 80% das tarefas manuais\n- Melhoria na experiência do usuário\n\n**Financeiro:**\n- Economia anual projetada: R$ 200.000\n- Redução de custos operacionais: 25%\n- Aumento de receita potencial: R$ 150.000/ano\n\n**Estratégico:**\n- Posicionamento competitivo melhorado\n- Capacidade de expansão para novos mercados\n- Base tecnológica sólida para futuras inovações",
                "report_date": datetime.now().strftime("%d/%m/%Y"),
                "author": "Equipe de Projeto",
                "period": f"{datetime.now().strftime('%B %Y')}"
            }
        )
        
        # Summary template
        self.templates[DocumentType.SUMMARY] = Template(
            name="summary_template",
            content="""# {{title}}

## Resumo

{{summary}}

## Pontos Principais

{{key_points}}

## Conclusões

{{conclusions}}

## Dados Relevantes

{{relevant_data}}

## Ações Recomendadas

{{recommended_actions}}

## Próximos Passos

{{next_steps}}

---

*Resumo preparado em: {{date}}*
*Baseado em: {{source}}*
""",
            placeholders={
                "title": "Resumo Executivo",
                "summary": "Este resumo apresenta os principais pontos e conclusões sobre...",
                "key_points": "### Principais Descobertas\n\n- Ponto 1: Descrição e impacto\n- Ponto 2: Descrição e impacto\n- Ponto 3: Descrição e impacto\n\n### Destaques\n\n- Resultado mais significativo\n- Mudança mais importante\n- Oportunidade identificada",
                "conclusions": "### Conclusões Principais\n\n1. **Conclusão 1:** Explicação detalhada\n2. **Conclusão 2:** Explicação detalhada\n3. **Conclusão 3:** Explicação detalhada\n\n### Implicações\n\n- Para o negócio: Impacto esperado\n- Para a operação: Mudanças necessárias\n- Para a estratégia: Ajustes recomendados",
                "relevant_data": "### Métricas Importantes\n\n| Indicador | Valor Atual | Meta | Variação |\n|-----------|-------------|------|----------|\n| Métrica 1 | 100 | 120 | +20% |\n| Métrica 2 | 85% | 90% | +5% |\n| Métrica 3 | R$ 50k | R$ 45k | -10% |\n\n### Tendências Observadas\n\n- Tendência 1: Crescimento constante\n- Tendência 2: Estabilização\n- Tendência 3: Declínio controlado",
                "recommended_actions": "### Ações Imediatas (1-2 semanas)\n\n- [ ] Ação 1: Descrição e responsável\n- [ ] Ação 2: Descrição e responsável\n- [ ] Ação 3: Descrição e responsável\n\n### Ações de Médio Prazo (1-3 meses)\n\n- [ ] Ação A: Descrição e cronograma\n- [ ] Ação B: Descrição e cronograma\n\n### Ações Estratégicas (3-12 meses)\n\n- [ ] Iniciativa X: Descrição e objetivos\n- [ ] Iniciativa Y: Descrição e objetivos",
                "next_steps": "### Próximas Reuniões\n\n- **Revisão semanal:** Toda segunda-feira às 9h\n- **Reunião mensal:** Primeira sexta-feira do mês\n- **Apresentação para diretoria:** [Data a definir]\n\n### Acompanhamento\n\n- Relatório de progresso quinzenal\n- Dashboard atualizado em tempo real\n- Alertas automáticos para desvios",
                "date": datetime.now().strftime("%d/%m/%Y"),
                "source": "Relatórios mensais e análise de dados"
            }
        )
        
        # Roadmap template
        self.templates[DocumentType.ROADMAP] = Template(
            name="roadmap_template",
            content="""# {{title}}

## Visão Geral

{{overview}}

## Objetivos Estratégicos

{{strategic_objectives}}

## Cronograma Geral

{{timeline}}

## Trimestre 1

{{q1}}

## Trimestre 2

{{q2}}

## Trimestre 3

{{q3}}

## Trimestre 4

{{q4}}

## Marcos Importantes

{{milestones}}

## Dependências e Riscos

{{dependencies_risks}}

## Recursos Necessários

{{resources}}

## Métricas de Sucesso

{{success_metrics}}

---

*Roadmap para: {{period}}*
*Última atualização: {{last_updated}}*
""",
            placeholders={
                "title": "Roadmap do Projeto",
                "overview": "### Visão do Produto\n\nEste roadmap define a direção estratégica e as principais iniciativas para...\n\n### Princípios Orientadores\n\n- Foco no valor para o cliente\n- Entrega incremental e contínua\n- Qualidade e performance\n- Inovação sustentável\n\n### Escopo do Roadmap\n\n- Período: 12 meses\n- Equipes envolvidas: 3 squads\n- Orçamento total: R$ 2.000.000",
                "strategic_objectives": "### Objetivo 1: Melhorar Experiência do Usuário\n\n**Meta:** Aumentar NPS de 7.5 para 9.0\n**Iniciativas:**\n- Redesign da interface principal\n- Implementação de feedback em tempo real\n- Otimização de performance\n\n### Objetivo 2: Expandir Funcionalidades\n\n**Meta:** Lançar 5 novas funcionalidades principais\n**Iniciativas:**\n- Módulo de relatórios avançados\n- Integração com sistemas externos\n- Funcionalidades mobile\n\n### Objetivo 3: Escalabilidade\n\n**Meta:** Suportar 10x mais usuários\n**Iniciativas:**\n- Migração para arquitetura cloud-native\n- Implementação de microserviços\n- Otimização de banco de dados",
                "timeline": "```mermaid\ngantt\n    title Roadmap 2024\n    dateFormat  YYYY-MM-DD\n    section Q1\n    Funcionalidade A    :2024-01-01, 2024-03-31\n    Melhoria B         :2024-02-01, 2024-03-15\n    section Q2\n    Funcionalidade C    :2024-04-01, 2024-06-30\n    Integração D       :2024-05-01, 2024-06-15\n    section Q3\n    Funcionalidade E    :2024-07-01, 2024-09-30\n    Otimização F       :2024-08-01, 2024-09-15\n    section Q4\n    Funcionalidade G    :2024-10-01, 2024-12-31\n    Lançamento H       :2024-11-01, 2024-12-15\n```",
                "q1": "### Janeiro - Março\n\n**Tema:** Fundação e Estabilidade\n\n**Principais Entregas:**\n- ✅ **Semana 1-4:** Refatoração da arquitetura base\n- ✅ **Semana 5-8:** Implementação de testes automatizados\n- 🔄 **Semana 9-12:** Nova interface de usuário (em andamento)\n\n**Métricas Alvo:**\n- Reduzir bugs em produção em 50%\n- Melhorar tempo de resposta em 30%\n- Atingir 90% de cobertura de testes\n\n**Status:** 85% concluído",
                "q2": "### Abril - Junho\n\n**Tema:** Expansão de Funcionalidades\n\n**Principais Entregas:**\n- 📋 **Semana 1-4:** Módulo de relatórios avançados\n- 📋 **Semana 5-8:** API para integrações externas\n- 📋 **Semana 9-12:** Aplicativo mobile (MVP)\n\n**Métricas Alvo:**\n- Lançar 3 novas funcionalidades\n- Integrar com 5 sistemas externos\n- Atingir 1000 downloads do app mobile\n\n**Status:** Planejado",
                "q3": "### Julho - Setembro\n\n**Tema:** Performance e Escalabilidade\n\n**Principais Entregas:**\n- 📋 **Semana 1-4:** Migração para microserviços\n- 📋 **Semana 5-8:** Implementação de cache distribuído\n- 📋 **Semana 9-12:** Otimização de banco de dados\n\n**Métricas Alvo:**\n- Suportar 5x mais usuários simultâneos\n- Reduzir tempo de resposta em 50%\n- Atingir 99.9% de disponibilidade\n\n**Status:** Planejado",
                "q4": "### Outubro - Dezembro\n\n**Tema:** Inovação e Mercado\n\n**Principais Entregas:**\n- 📋 **Semana 1-4:** Funcionalidades de IA/ML\n- 📋 **Semana 5-8:** Expansão internacional\n- 📋 **Semana 9-12:** Lançamento da versão 3.0\n\n**Métricas Alvo:**\n- Lançar em 3 novos países\n- Implementar 2 funcionalidades de IA\n- Atingir 50.000 usuários ativos\n\n**Status:** Planejado",
                "milestones": "### 🎯 Marcos Principais\n\n| Data | Marco | Status | Impacto |\n|------|-------|--------|----------|\n| Mar/2024 | Lançamento v2.0 | ✅ Concluído | Alto |\n| Jun/2024 | App Mobile MVP | 📋 Planejado | Médio |\n| Set/2024 | Arquitetura Cloud | 📋 Planejado | Alto |\n| Dez/2024 | Expansão Internacional | 📋 Planejado | Alto |\n\n### 🏆 Conquistas Esperadas\n\n- **Q1:** Base sólida estabelecida\n- **Q2:** Portfólio expandido\n- **Q3:** Infraestrutura escalável\n- **Q4:** Presença global",
                "dependencies_risks": "### Dependências Críticas\n\n🔗 **Externas:**\n- Aprovação regulatória para expansão internacional\n- Integração com parceiros estratégicos\n- Disponibilidade de talentos especializados\n\n🔗 **Internas:**\n- Conclusão da migração de dados\n- Treinamento das equipes\n- Aprovação de orçamento adicional\n\n### Riscos Identificados\n\n🔴 **Alto Risco:**\n- Mudanças regulatórias no setor\n- Concorrência lançar produto similar\n- Problemas de performance em escala\n\n🟡 **Médio Risco:**\n- Atraso na contratação de desenvolvedores\n- Complexidade técnica subestimada\n- Mudanças nos requisitos do cliente",
                "resources": "### Recursos Humanos\n\n**Equipe Atual:** 15 pessoas\n**Expansão Planejada:** +8 pessoas\n\n| Função | Atual | Q2 | Q3 | Q4 |\n|--------|-------|----|----|----|\n| Desenvolvedores | 8 | 10 | 12 | 12 |\n| QA Engineers | 2 | 3 | 3 | 4 |\n| DevOps | 1 | 2 | 2 | 2 |\n| Product Managers | 2 | 2 | 3 | 3 |\n| Designers | 2 | 2 | 2 | 2 |\n\n### Orçamento\n\n- **Q1:** R$ 400.000 (executado)\n- **Q2:** R$ 500.000 (aprovado)\n- **Q3:** R$ 600.000 (em aprovação)\n- **Q4:** R$ 500.000 (planejado)",
                "success_metrics": "### KPIs Principais\n\n| Métrica | Atual | Meta Q2 | Meta Q4 |\n|---------|-------|---------|----------|\n| Usuários Ativos | 10.000 | 25.000 | 50.000 |\n| NPS | 7.5 | 8.5 | 9.0 |\n| Receita Mensal | R$ 100k | R$ 200k | R$ 400k |\n| Uptime | 99.5% | 99.8% | 99.9% |\n\n### Métricas de Produto\n\n- **Adoção:** % de usuários usando novas funcionalidades\n- **Engajamento:** Tempo médio de sessão\n- **Retenção:** % de usuários ativos após 30 dias\n- **Satisfação:** Score de satisfação do cliente\n\n### Métricas Técnicas\n\n- **Performance:** Tempo de resposta médio\n- **Qualidade:** Número de bugs em produção\n- **Produtividade:** Velocity das equipes\n- **Cobertura:** % de código coberto por testes",
                "period": "2024",
                "last_updated": datetime.now().strftime("%d/%m/%Y")
            }
        )
        
        # Contributing guidelines template
        self.templates[DocumentType.GUIDELINES] = Template(
            name="contributing_template",
            content="""# Diretrizes de Contribuição

## Bem-vindo

{{welcome_message}}

## Primeiros Passos

{{getting_started}}

## Configuração do Ambiente de Desenvolvimento

{{dev_setup}}

## Padrões de Código

{{code_standards}}

## Processo de Contribuição

{{contribution_process}}

## Processo de Revisão

{{review_process}}

## Diretrizes da Comunidade

{{community_guidelines}}

## Tipos de Contribuição

{{contribution_types}}

## Reportando Bugs

{{bug_reporting}}

## Sugerindo Melhorias

{{feature_requests}}

## Obtendo Ajuda

{{getting_help}}

---

*Última atualização: {{last_updated}}*
""",
            placeholders={
                "welcome_message": "### 🎉 Obrigado pelo seu interesse em contribuir!\n\nSua contribuição é muito valiosa para o crescimento e melhoria deste projeto. Este documento fornece diretrizes para garantir que o processo de contribuição seja eficiente e agradável para todos.\n\n### 🌟 Por que contribuir?\n\n- Ajude a melhorar uma ferramenta usada por muitas pessoas\n- Aprenda novas tecnologias e práticas\n- Faça parte de uma comunidade ativa\n- Construa seu portfólio e reputação",
                "getting_started": "### 📋 Pré-requisitos\n\n- Conhecimento básico de Git e GitHub\n- Familiaridade com a linguagem de programação do projeto\n- Leitura da documentação do projeto\n\n### 🚀 Primeiros Passos\n\n1. **Fork o repositório** no GitHub\n2. **Clone seu fork** localmente\n3. **Configure o ambiente** de desenvolvimento\n4. **Explore o código** e a documentação\n5. **Escolha uma issue** para trabalhar\n\n### 📚 Recursos Úteis\n\n- [Documentação do Projeto](docs/)\n- [Arquitetura do Sistema](docs/architecture.md)\n- [Guia de Setup](docs/setup.md)",
                "dev_setup": "### 🛠️ Configuração do Ambiente\n\n```bash\n# 1. Clone o repositório\ngit clone https://github.com/usuario/projeto.git\ncd projeto\n\n# 2. Configure o ambiente virtual\npython -m venv venv\nsource venv/bin/activate  # Linux/Mac\nvenv\\Scripts\\activate     # Windows\n\n# 3. Instale as dependências\npip install -r requirements.txt\npip install -r requirements-dev.txt\n\n# 4. Configure as variáveis de ambiente\ncp .env.example .env\n# Edite o arquivo .env com suas configurações\n\n# 5. Execute os testes\npytest\n\n# 6. Inicie o servidor de desenvolvimento\npython manage.py runserver\n```\n\n### 🔧 Ferramentas Recomendadas\n\n- **IDE:** VS Code, PyCharm\n- **Git GUI:** GitKraken, SourceTree\n- **Terminal:** Windows Terminal, iTerm2\n- **Banco de Dados:** PostgreSQL, pgAdmin",
                "code_standards": "### 📝 Estilo de Código\n\n**Python:**\n- Seguir PEP 8\n- Usar Black para formatação\n- Usar isort para imports\n- Máximo de 88 caracteres por linha\n\n**JavaScript:**\n- Usar Prettier para formatação\n- Seguir ESLint rules\n- Usar camelCase para variáveis\n- Usar PascalCase para componentes\n\n### 🧪 Testes\n\n- **Cobertura mínima:** 80%\n- **Testes unitários:** Para lógica de negócio\n- **Testes de integração:** Para APIs\n- **Testes E2E:** Para fluxos críticos\n\n```bash\n# Executar testes\npytest --cov=src --cov-report=html\n\n# Verificar qualidade do código\nflake8 src/\nblack --check src/\nisort --check-only src/\n```\n\n### 📋 Commits\n\n**Formato:**\n```\ntipo(escopo): descrição curta\n\nDescrição mais detalhada se necessário.\n\nFixes #123\n```\n\n**Tipos:**\n- `feat`: Nova funcionalidade\n- `fix`: Correção de bug\n- `docs`: Documentação\n- `style`: Formatação\n- `refactor`: Refatoração\n- `test`: Testes\n- `chore`: Tarefas de manutenção",
                "contribution_process": "### 🔄 Fluxo de Contribuição\n\n1. **Escolha uma issue**\n   - Procure issues marcadas com `good first issue`\n   - Comente na issue que você quer trabalhar\n   - Aguarde confirmação do maintainer\n\n2. **Crie uma branch**\n   ```bash\n   git checkout -b feature/nome-da-funcionalidade\n   # ou\n   git checkout -b fix/nome-do-bug\n   ```\n\n3. **Desenvolva a solução**\n   - Faça commits pequenos e frequentes\n   - Escreva testes para seu código\n   - Mantenha a documentação atualizada\n\n4. **Teste sua solução**\n   ```bash\n   # Execute todos os testes\n   pytest\n   \n   # Verifique a qualidade do código\n   flake8 src/\n   black src/\n   ```\n\n5. **Abra um Pull Request**\n   - Use o template de PR\n   - Descreva as mudanças claramente\n   - Referencie a issue relacionada\n   - Adicione screenshots se aplicável\n\n6. **Responda ao feedback**\n   - Faça as alterações solicitadas\n   - Mantenha a discussão respeitosa\n   - Faça push das correções",
                "review_process": "### 👀 Processo de Revisão\n\n**O que os revisores verificam:**\n\n✅ **Funcionalidade**\n- O código resolve o problema proposto?\n- Não introduz novos bugs?\n- Funciona em diferentes cenários?\n\n✅ **Qualidade**\n- Segue os padrões de código?\n- Está bem documentado?\n- Tem testes adequados?\n\n✅ **Performance**\n- Não degrada a performance?\n- Usa recursos eficientemente?\n- Escala adequadamente?\n\n### ⏱️ Tempo de Resposta\n\n- **Primeira revisão:** Até 3 dias úteis\n- **Revisões subsequentes:** Até 2 dias úteis\n- **Aprovação final:** Até 1 dia útil\n\n### 🔄 Após a Aprovação\n\n1. PR é merged pelo maintainer\n2. Branch é deletada automaticamente\n3. Issue é fechada automaticamente\n4. Changelog é atualizado\n5. Deploy automático (se aplicável)",
                "community_guidelines": "### 🤝 Código de Conduta\n\n**Nossos Valores:**\n- **Respeito:** Trate todos com cortesia e profissionalismo\n- **Inclusão:** Bem-vindos desenvolvedores de todos os níveis\n- **Colaboração:** Trabalhe junto para soluções melhores\n- **Aprendizado:** Compartilhe conhecimento e aprenda com outros\n\n**Comportamentos Esperados:**\n- ✅ Seja respeitoso e construtivo\n- ✅ Ajude outros desenvolvedores\n- ✅ Aceite feedback de forma positiva\n- ✅ Foque no que é melhor para a comunidade\n\n**Comportamentos Inaceitáveis:**\n- ❌ Linguagem ofensiva ou discriminatória\n- ❌ Ataques pessoais ou trolling\n- ❌ Spam ou autopromoção excessiva\n- ❌ Compartilhamento de informações privadas\n\n### 🚨 Reportando Problemas\n\nSe você presenciar comportamento inadequado:\n1. Documente o incidente\n2. Entre em contato com os maintainers\n3. Email: conduct@projeto.com",
                "contribution_types": "### 🎯 Tipos de Contribuição\n\n**💻 Código**\n- Novas funcionalidades\n- Correção de bugs\n- Melhorias de performance\n- Refatoração\n\n**📚 Documentação**\n- Guias de usuário\n- Documentação técnica\n- Exemplos de código\n- Tradução\n\n**🧪 Testes**\n- Testes unitários\n- Testes de integração\n- Testes E2E\n- Testes de performance\n\n**🎨 Design**\n- Interface do usuário\n- Experiência do usuário\n- Ícones e ilustrações\n- Protótipos\n\n**🐛 Qualidade**\n- Reportar bugs\n- Testar funcionalidades\n- Revisar código\n- Melhorar processos",
                "bug_reporting": "### 🐛 Como Reportar Bugs\n\n**Antes de reportar:**\n1. Verifique se já existe uma issue similar\n2. Teste na versão mais recente\n3. Reproduza o bug consistentemente\n\n**Template de Bug Report:**\n\n```markdown\n## Descrição do Bug\nDescrição clara e concisa do problema.\n\n## Passos para Reproduzir\n1. Vá para '...'\n2. Clique em '...'\n3. Role para baixo até '...'\n4. Veja o erro\n\n## Comportamento Esperado\nO que deveria acontecer.\n\n## Comportamento Atual\nO que realmente acontece.\n\n## Screenshots\nSe aplicável, adicione screenshots.\n\n## Ambiente\n- OS: [ex: Windows 10]\n- Navegador: [ex: Chrome 91]\n- Versão: [ex: 1.2.3]\n\n## Informações Adicionais\nQualquer outra informação relevante.\n```",
                "feature_requests": "### 💡 Sugerindo Melhorias\n\n**Antes de sugerir:**\n1. Verifique se já existe uma issue similar\n2. Considere se a funcionalidade se alinha com os objetivos do projeto\n3. Pense em implementações alternativas\n\n**Template de Feature Request:**\n\n```markdown\n## Problema a Resolver\nDescreva o problema que esta funcionalidade resolveria.\n\n## Solução Proposta\nDescreva a solução que você gostaria de ver.\n\n## Alternativas Consideradas\nDescreva alternativas que você considerou.\n\n## Contexto Adicional\nQualquer outra informação relevante.\n\n## Mockups/Wireframes\nSe aplicável, adicione mockups ou wireframes.\n```\n\n### 🗳️ Processo de Avaliação\n\n1. **Triagem:** Maintainers avaliam a proposta\n2. **Discussão:** Comunidade discute a implementação\n3. **Aprovação:** Proposta é aprovada ou rejeitada\n4. **Implementação:** Desenvolvimento da funcionalidade",
                "getting_help": "### 🆘 Canais de Suporte\n\n**💬 Discussões**\n- [GitHub Discussions](https://github.com/usuario/projeto/discussions)\n- Ideal para: Perguntas gerais, ideias, feedback\n\n**💬 Chat**\n- [Discord](https://discord.gg/projeto)\n- [Slack](https://projeto.slack.com)\n- Ideal para: Conversas rápidas, networking\n\n**📧 Email**\n- Maintainers: maintainers@projeto.com\n- Suporte: support@projeto.com\n- Ideal para: Questões privadas, parcerias\n\n**📚 Recursos**\n- [Documentação](https://docs.projeto.com)\n- [FAQ](https://projeto.com/faq)\n- [Tutoriais](https://projeto.com/tutorials)\n- [Blog](https://blog.projeto.com)\n\n### 🕐 Horários de Suporte\n\n- **Discussões/Issues:** 24/7 (resposta em até 48h)\n- **Chat:** Segunda a Sexta, 9h às 18h (GMT-3)\n- **Email:** Segunda a Sexta, 9h às 18h (GMT-3)\n\n### 🌍 Comunidade\n\n- **Twitter:** [@projeto](https://twitter.com/projeto)\n- **LinkedIn:** [Projeto](https://linkedin.com/company/projeto)\n- **YouTube:** [Canal do Projeto](https://youtube.com/projeto)",
                "last_updated": datetime.now().strftime("%d/%m/%Y")
            }
        )
    
    def get_template(self, doc_type: DocumentType) -> Optional[Template]:
        """Get template for document type."""
        return self.templates.get(doc_type)
    
    def get_template_by_name(self, name: str) -> Optional[Template]:
        """Get template by name."""
        for template in self.templates.values():
            if hasattr(template, 'name') and template.name == name:
                return template
        return None
    
    def apply_template(self, content: str, template: Template, preserve_content: bool = True, **kwargs) -> str:
        """Apply template to content, optionally preserving existing content."""
        if not preserve_content:
            return template.render(**kwargs)
        
        # Extract existing content sections
        existing_sections = self._extract_sections(content)
        
        # Merge with template placeholders
        template_kwargs = {}
        for placeholder, default_value in template.placeholders.items():
            if placeholder in existing_sections:
                template_kwargs[placeholder] = existing_sections[placeholder]
            elif placeholder in kwargs:
                template_kwargs[placeholder] = kwargs[placeholder]
            else:
                template_kwargs[placeholder] = default_value
        
        return template.render(**template_kwargs)
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from existing content."""
        sections = {}
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            # Check for markdown headers
            if line.strip().startswith('#'):
                # Save previous section
                if current_section and current_content:
                    sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line.strip().lstrip('#').strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
        
        return sections
    
    def validate_format(self, document: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate document format against template."""
        template = self.get_template(doc_type)
        if not template:
            return {"valid": False, "errors": ["No template available for document type"]}
        
        errors = []
        warnings = []
        
        # Check for required sections based on template
        required_sections = self._get_required_sections(template)
        existing_sections = set(self._extract_sections(document).keys())
        
        for section in required_sections:
            if section not in existing_sections:
                errors.append(f"Missing required section: {section}")
        
        # Check document structure
        if not document.strip().startswith('#'):
            warnings.append("Document should start with a title (# header)")
        
        # Check for empty sections
        sections = self._extract_sections(document)
        for section_name, content in sections.items():
            if not content.strip():
                warnings.append(f"Empty section: {section_name}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "score": max(0, 100 - len(errors) * 20 - len(warnings) * 5)
        }
    
    def _get_required_sections(self, template: Template) -> List[str]:
        """Extract required sections from template."""
        sections = []
        lines = template.content.split('\n')
        
        for line in lines:
            if line.strip().startswith('#'):
                section_name = line.strip().lstrip('#').strip()
                # Skip placeholder sections
                if not (section_name.startswith('{{') and section_name.endswith('}}')):
                    sections.append(section_name.lower().replace(' ', '_'))
        
        return sections
    
    def create_document_from_template(self, doc_type: DocumentType, **kwargs) -> str:
        """Create a new document from template."""
        template = self.get_template(doc_type)
        if not template:
            raise ValueError(f"No template available for document type: {doc_type}")
        
        return template.render(**kwargs)
    
    def add_custom_template(self, doc_type: DocumentType, template: Template):
        """Add a custom template for a document type."""
        self.templates[doc_type] = template
    
    def list_available_templates(self) -> List[str]:
        """List all available template names."""
        return [template.name for template in self.templates.values() if hasattr(template, 'name')]
    
    def auto_apply_template(self, file_path: str, content: str, doc_type: DocumentType = None, 
                           preserve_content: bool = True, **kwargs) -> str:
        """Automatically apply appropriate template based on document type or content analysis."""
        from pathlib import Path
        
        # Determine document type if not provided
        if doc_type is None:
            doc_type = self._auto_detect_document_type(file_path, content)
        
        # Get appropriate template
        template = self.get_template(doc_type)
        if not template:
            # Fallback to README template for unknown types
            template = self.get_template(DocumentType.README)
            if not template:
                raise ValueError(f"No template available for document type: {doc_type}")
        
        # Extract metadata from existing content
        metadata = self._extract_document_metadata(content, file_path)
        
        # Merge metadata with provided kwargs
        template_kwargs = {**metadata, **kwargs}
        
        # Apply template
        return self.apply_template(content, template, preserve_content, **template_kwargs)
    
    def _auto_detect_document_type(self, file_path: str, content: str) -> DocumentType:
        """Automatically detect document type based on file path and content."""
        from pathlib import Path
        
        path = Path(file_path)
        filename = path.name.lower()
        path_str = str(path).lower()
        content_lower = content.lower()
        
        # Check filename patterns (Portuguese and English)
        if 'readme' in filename or 'leiame' in filename:
            return DocumentType.README
        if 'changelog' in filename or 'mudanças' in filename or 'alterações' in filename:
            return DocumentType.CHANGELOG
        if ('requirements' in filename or 'requirement' in filename or 
            'requisitos' in filename or 'requisito' in filename):
            return DocumentType.REQUIREMENTS
        if 'design' in filename or 'projeto' in filename:
            return DocumentType.DESIGN
        if ('tasks' in filename or 'task' in filename or 
            'tarefas' in filename or 'tarefa' in filename):
            return DocumentType.TASKS
        if 'api' in filename or 'api' in path_str:
            return DocumentType.API
        if ('architecture' in filename or 'arch' in filename or 
            'arquitetura' in filename):
            return DocumentType.ARCHITECTURE
        if ('guide' in filename or 'tutorial' in filename or 
            'guia' in filename or 'manual' in filename):
            if 'user' in filename or 'usuario' in filename or 'usuário' in filename:
                return DocumentType.USER_GUIDE
            return DocumentType.TUTORIAL
        if ('troubleshoot' in filename or 'faq' in filename or 
            'solução' in filename or 'problemas' in filename):
            return DocumentType.TROUBLESHOOTING
        if 'roadmap' in filename or 'roteiro' in filename:
            return DocumentType.ROADMAP
        if ('guideline' in filename or 'contributing' in filename or 
            'diretrizes' in filename or 'contribuição' in filename):
            return DocumentType.GUIDELINES
        
        # Check content patterns
        if ('api reference' in content_lower or 'endpoint' in content_lower or
            'referência da api' in content_lower):
            return DocumentType.API
        if (('user story' in content_lower and 'acceptance criteria' in content_lower) or
            ('história de usuário' in content_lower and 'critérios de aceitação' in content_lower)):
            return DocumentType.REQUIREMENTS
        if (('architecture' in content_lower and 'component' in content_lower) or
            ('arquitetura' in content_lower and 'componente' in content_lower)):
            return DocumentType.ARCHITECTURE
        if (('implementation plan' in content_lower or 'task list' in content_lower) or
            ('plano de implementação' in content_lower or 'lista de tarefas' in content_lower)):
            return DocumentType.TASKS
        if (('executive summary' in content_lower or 'status report' in content_lower) or
            ('resumo executivo' in content_lower or 'relatório de status' in content_lower)):
            return DocumentType.EXECUTIVE_REPORT
        if (('how to' in content_lower or 'step by step' in content_lower) or
            ('como fazer' in content_lower or 'passo a passo' in content_lower)):
            return DocumentType.USER_GUIDE
        
        # Check path-based detection
        if '/docs/technical/' in path_str or '/technical/' in path_str:
            return DocumentType.IMPLEMENTATION
        if '/docs/user/' in path_str or '/user/' in path_str:
            return DocumentType.USER_GUIDE
        if '/docs/specs/' in path_str or '/specs/' in path_str:
            return DocumentType.REQUIREMENTS
        if '/docs/executive/' in path_str or '/executive/' in path_str:
            return DocumentType.EXECUTIVE_REPORT
        if '/docs/contributing/' in path_str or '/contributing/' in path_str:
            return DocumentType.GUIDELINES
        
        # Default fallback
        return DocumentType.README
    
    def _extract_document_metadata(self, content: str, file_path: str) -> Dict[str, str]:
        """Extract metadata from existing document content."""
        from pathlib import Path
        import re
        
        metadata = {}
        lines = content.split('\n')
        
        # Extract title
        title = self._extract_title_from_content(content, Path(file_path).name)
        metadata['title'] = title
        
        # Extract description (usually first paragraph after title)
        description = self._extract_description_from_content(content)
        metadata['description'] = description
        
        # Extract version if present
        version_match = re.search(r'(?:version|versão):\s*([^\n]+)', content, re.IGNORECASE)
        if version_match:
            metadata['version'] = version_match.group(1).strip()
        else:
            metadata['version'] = '1.0'
        
        # Extract author if present
        author_match = re.search(r'(?:author|autor|by|por):\s*([^\n]+)', content, re.IGNORECASE)
        if author_match:
            metadata['author'] = author_match.group(1).strip()
        else:
            metadata['author'] = 'Equipe de Desenvolvimento'
        
        # Set current date
        metadata['last_updated'] = datetime.now().strftime("%d/%m/%Y")
        metadata['report_date'] = datetime.now().strftime("%d/%m/%Y")
        
        return metadata
    
    def _extract_title_from_content(self, content: str, filename: str) -> str:
        """Extract title from document content."""
        lines = content.split('\n')
        
        # Look for markdown h1 title
        for line in lines[:10]:
            line = line.strip()
            if line.startswith('# '):
                title = line[2:].strip()
                # Clean up common prefixes
                title = re.sub(r'^(Documento de |Especificação de |Guia de |Manual de |Relatório de )', 
                              '', title, flags=re.IGNORECASE)
                return title
        
        # Look for HTML title
        title_match = re.search(r'<title>(.*?)</title>', content, re.IGNORECASE)
        if title_match:
            return title_match.group(1).strip()
        
        # Use filename as fallback
        title = filename.replace('_', ' ').replace('-', ' ').rsplit('.', 1)[0]
        return ' '.join(word.capitalize() for word in title.split())
    
    def _extract_description_from_content(self, content: str) -> str:
        """Extract description from document content."""
        lines = content.split('\n')
        
        # Skip title and empty lines, find first paragraph
        in_content = False
        description_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Skip title
            if line.startswith('#'):
                in_content = True
                continue
            
            # Skip empty lines at the beginning
            if not in_content and not line:
                continue
            
            # Start collecting description
            if in_content:
                if not line:  # Empty line ends description
                    break
                if line.startswith('#'):  # Next section starts
                    break
                if line.startswith('---'):  # Separator
                    break
                
                description_lines.append(line)
        
        description = ' '.join(description_lines).strip()
        
        # Fallback description
        if not description:
            description = "Documentação do projeto."
        
        return description
    
    def batch_apply_templates(self, file_mappings: List[Dict[str, Any]], 
                             preserve_content: bool = True) -> Dict[str, Any]:
        """Apply templates to multiple files in batch."""
        results = {
            'success': [],
            'errors': [],
            'skipped': []
        }
        
        for mapping in file_mappings:
            try:
                file_path = mapping['file_path']
                content = mapping.get('content', '')
                doc_type = mapping.get('doc_type')
                custom_kwargs = mapping.get('kwargs', {})
                
                # Apply template
                new_content = self.auto_apply_template(
                    file_path=file_path,
                    content=content,
                    doc_type=doc_type,
                    preserve_content=preserve_content,
                    **custom_kwargs
                )
                
                results['success'].append({
                    'file_path': file_path,
                    'doc_type': doc_type or self._auto_detect_document_type(file_path, content),
                    'new_content': new_content
                })
                
            except Exception as e:
                results['errors'].append({
                    'file_path': mapping.get('file_path', 'unknown'),
                    'error': str(e)
                })
        
        return results
    
    def create_project_template_config(self, project_name: str, project_description: str) -> Dict[str, Any]:
        """Create a project-specific template configuration."""
        return {
            'project_name': project_name,
            'project_description': project_description,
            'default_author': 'Equipe de Desenvolvimento',
            'default_version': '1.0',
            'language': 'pt-br',
            'template_overrides': {
                # Project-specific template customizations can be added here
                'common_placeholders': {
                    'project_name': project_name,
                    'project_description': project_description,
                    'company_name': 'Sua Empresa',
                    'support_email': 'suporte@empresa.com',
                    'website': 'https://empresa.com'
                }
            },
            'auto_detection_rules': {
                # Custom rules for document type detection
                'filename_patterns': {},
                'content_patterns': {},
                'path_patterns': {}
            }
        }
    
    def apply_project_config(self, config: Dict[str, Any]):
        """Apply project-specific configuration to template engine."""
        if 'template_overrides' in config:
            overrides = config['template_overrides']
            
            # Apply common placeholders to all templates
            if 'common_placeholders' in overrides:
                common_placeholders = overrides['common_placeholders']
                
                for template in self.templates.values():
                    if hasattr(template, 'placeholders'):
                        template.placeholders.update(common_placeholders)
    
    def validate_template_application(self, content: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate if template was applied correctly to content."""
        template = self.get_template(doc_type)
        if not template:
            return {
                'valid': False,
                'errors': ['Template not found for document type'],
                'warnings': [],
                'score': 0
            }
        
        return self.validate_format(content, doc_type)
    
    def validate_template_conformance(self, content: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate document conformance with template structure and requirements."""
        template = self.get_template(doc_type)
        if not template:
            return {
                'valid': False,
                'errors': ['No template available for document type'],
                'warnings': [],
                'conformance_score': 0.0,
                'missing_sections': [],
                'extra_sections': [],
                'placeholder_coverage': 0.0
            }
        
        errors = []
        warnings = []
        missing_sections = []
        extra_sections = []
        
        # Extract template structure and content sections
        template_sections = self._extract_template_sections(template.content)
        content_sections = self._extract_sections(content)
        
        # Create flexible section matching
        template_section_keywords = self._extract_section_keywords(template_sections)
        content_section_keywords = self._extract_section_keywords(list(content_sections.keys()))
        
        # Find missing required sections using flexible matching
        matched_sections = set()
        for template_keyword in template_section_keywords:
            found_match = False
            for content_keyword in content_section_keywords:
                if self._sections_match(template_keyword, content_keyword):
                    matched_sections.add(template_keyword)
                    found_match = True
                    break
            
            if not found_match:
                missing_sections.append(template_keyword)
                # Only treat as error if it's a core section
                if self._is_core_section(template_keyword, doc_type):
                    errors.append(f"Missing required section: {template_keyword}")
                else:
                    warnings.append(f"Missing recommended section: {template_keyword}")
        
        # Find extra sections
        for content_keyword in content_section_keywords:
            found_match = False
            for template_keyword in template_section_keywords:
                if self._sections_match(template_keyword, content_keyword):
                    found_match = True
                    break
            
            if not found_match:
                extra_sections.append(content_keyword)
        
        # Check placeholder coverage
        placeholder_coverage = self._calculate_placeholder_coverage(content, template)
        
        # Validate document structure matches template expectations
        structure_issues = self._validate_document_structure(content, template)
        errors.extend([issue for issue in structure_issues if issue.startswith('Error:')])
        warnings.extend([issue for issue in structure_issues if issue.startswith('Warning:')])
        
        # Calculate conformance score
        conformance_score = self._calculate_conformance_score(
            len([s for s in missing_sections if self._is_core_section(s, doc_type)]), 
            len(extra_sections), 
            placeholder_coverage, 
            len(errors), 
            len(warnings)
        )
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'conformance_score': conformance_score,
            'missing_sections': missing_sections,
            'extra_sections': extra_sections,
            'placeholder_coverage': placeholder_coverage,
            'template_sections_found': len(matched_sections),
            'template_sections_total': len(template_section_keywords)
        }
    
    def _extract_template_sections(self, template_content: str) -> List[str]:
        """Extract section headers from template content."""
        sections = []
        lines = template_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith('#') and not line.startswith('{{') and not line.endswith('}}'):
                # Extract section name, removing markdown header syntax
                section_name = line.lstrip('#').strip()
                # Skip placeholder sections
                if not (section_name.startswith('{{') and section_name.endswith('}}')):
                    sections.append(section_name)
        
        return sections
    
    def _calculate_placeholder_coverage(self, content: str, template: Template) -> float:
        """Calculate how well the content covers template placeholders."""
        if not template.placeholders:
            return 100.0
        
        covered_placeholders = 0
        total_placeholders = len(template.placeholders)
        
        # Check if content has meaningful content for each placeholder area
        content_sections = self._extract_sections(content)
        
        for placeholder_key in template.placeholders.keys():
            # Convert placeholder key to section name format
            section_key = placeholder_key.lower().replace('_', ' ')
            
            # Check if there's a corresponding section with content
            found_content = False
            for section_name, section_content in content_sections.items():
                if (section_key in section_name.lower() or 
                    placeholder_key.lower() in section_name.lower()):
                    if section_content.strip() and len(section_content.strip()) > 10:
                        found_content = True
                        break
            
            if found_content:
                covered_placeholders += 1
        
        return (covered_placeholders / total_placeholders) * 100.0 if total_placeholders > 0 else 100.0
    
    def _validate_document_structure(self, content: str, template: Template) -> List[str]:
        """Validate document structure against template expectations."""
        issues = []
        
        # Check if document starts with title
        lines = content.split('\n')
        first_content_line = next((line for line in lines if line.strip()), "")
        
        if not first_content_line.startswith('#'):
            issues.append("Warning: Document should start with a title (# header)")
        
        # Check for proper markdown structure
        headers = [line for line in lines if line.strip().startswith('#')]
        if len(headers) < 2:
            issues.append("Warning: Document should have multiple sections")
        
        # Validate header hierarchy
        prev_level = 0
        for header in headers:
            level = len(header) - len(header.lstrip('#'))
            if level > prev_level + 1:
                issues.append(f"Warning: Header level jump detected (from h{prev_level} to h{level})")
            prev_level = level
        
        # Check for empty sections
        sections = self._extract_sections(content)
        for section_name, section_content in sections.items():
            if not section_content.strip():
                issues.append(f"Warning: Empty section detected: {section_name}")
        
        return issues
    
    def _calculate_conformance_score(self, missing_sections: int, extra_sections: int, 
                                   placeholder_coverage: float, errors: int, warnings: int) -> float:
        """Calculate overall conformance score."""
        base_score = 100.0
        
        # Deduct for missing sections (major issue)
        base_score -= missing_sections * 20
        
        # Small deduction for extra sections (not necessarily bad)
        base_score -= extra_sections * 2
        
        # Factor in placeholder coverage
        coverage_factor = placeholder_coverage / 100.0
        base_score *= coverage_factor
        
        # Deduct for validation issues
        base_score -= errors * 10
        base_score -= warnings * 3
        
        return max(0.0, min(100.0, base_score))
    
    def generate_conformance_report(self, content: str, doc_type: DocumentType) -> str:
        """Generate a human-readable conformance report."""
        validation_result = self.validate_template_conformance(content, doc_type)
        
        report_lines = [
            f"# Template Conformance Report",
            f"",
            f"**Document Type:** {doc_type.value}",
            f"**Conformance Score:** {validation_result['conformance_score']:.1f}/100",
            f"**Status:** {'✅ PASS' if validation_result['valid'] else '❌ FAIL'}",
            f"",
            f"## Summary",
            f"",
            f"- Template sections found: {validation_result['template_sections_found']}/{validation_result['template_sections_total']}",
            f"- Placeholder coverage: {validation_result['placeholder_coverage']:.1f}%",
            f"- Errors: {len(validation_result['errors'])}",
            f"- Warnings: {len(validation_result['warnings'])}",
            f""
        ]
        
        if validation_result['missing_sections']:
            report_lines.extend([
                f"## ❌ Missing Required Sections",
                f"",
                *[f"- {section}" for section in validation_result['missing_sections']],
                f""
            ])
        
        if validation_result['extra_sections']:
            report_lines.extend([
                f"## ℹ️ Additional Sections",
                f"",
                *[f"- {section}" for section in validation_result['extra_sections']],
                f""
            ])
        
        if validation_result['errors']:
            report_lines.extend([
                f"## ❌ Errors",
                f"",
                *[f"- {error}" for error in validation_result['errors']],
                f""
            ])
        
        if validation_result['warnings']:
            report_lines.extend([
                f"## ⚠️ Warnings",
                f"",
                *[f"- {warning}" for warning in validation_result['warnings']],
                f""
            ])
        
        if validation_result['valid']:
            report_lines.extend([
                f"## ✅ Recommendations",
                f"",
                f"The document conforms well to the template structure. Consider:",
                f"- Reviewing any additional sections to ensure they add value",
                f"- Ensuring all sections have meaningful content",
                f"- Following project style guidelines"
            ])
        else:
            report_lines.extend([
                f"## 🔧 Recommended Actions",
                f"",
                f"To improve conformance:",
                f"- Add missing required sections",
                f"- Fix structural errors",
                f"- Review and address warnings",
                f"- Consider using the template applicator to restructure the document"
            ])
        
        return '\n'.join(report_lines)
    
    def _extract_section_keywords(self, sections: List[str]) -> List[str]:
        """Extract keywords from section names for flexible matching."""
        keywords = []
        for section in sections:
            # Normalize section name
            normalized = section.lower().strip()
            # Remove common words and punctuation
            normalized = re.sub(r'[^\w\s]', '', normalized)
            normalized = re.sub(r'\b(de|da|do|das|dos|e|and|or|the|a|an)\b', '', normalized)
            normalized = re.sub(r'\s+', '_', normalized.strip())
            if normalized:
                keywords.append(normalized)
        return keywords
    
    def _sections_match(self, template_keyword: str, content_keyword: str) -> bool:
        """Check if template and content sections match flexibly."""
        # Direct match
        if template_keyword == content_keyword:
            return True
        
        # Partial match (either contains the other)
        if template_keyword in content_keyword or content_keyword in template_keyword:
            return True
        
        # Keyword-based matching for common section types
        section_mappings = {
            'visao_geral': ['overview', 'introduction', 'intro', 'about'],
            'overview': ['visao_geral', 'introduction', 'intro', 'about'],
            'autenticacao': ['authentication', 'auth', 'login'],
            'authentication': ['autenticacao', 'auth', 'login'],
            'endpoints': ['api', 'routes', 'methods'],
            'api': ['endpoints', 'routes', 'methods'],
            'exemplos': ['examples', 'samples', 'demo'],
            'examples': ['exemplos', 'samples', 'demo'],
            'instalacao': ['installation', 'install', 'setup'],
            'installation': ['instalacao', 'install', 'setup'],
            'configuracao': ['configuration', 'config', 'settings'],
            'configuration': ['configuracao', 'config', 'settings'],
            'uso': ['usage', 'how_to_use', 'getting_started'],
            'usage': ['uso', 'how_to_use', 'getting_started'],
            'troubleshooting': ['solucao_problemas', 'faq', 'problems'],
            'solucao_problemas': ['troubleshooting', 'faq', 'problems']
        }
        
        # Check if template keyword maps to content keyword
        if template_keyword in section_mappings:
            return content_keyword in section_mappings[template_keyword]
        
        # Check reverse mapping
        if content_keyword in section_mappings:
            return template_keyword in section_mappings[content_keyword]
        
        return False
    
    def _is_core_section(self, section_keyword: str, doc_type: DocumentType) -> bool:
        """Determine if a section is core/required for the document type."""
        core_sections = {
            DocumentType.API: ['visao_geral', 'overview', 'endpoints', 'autenticacao', 'authentication'],
            DocumentType.USER_GUIDE: ['introducao', 'introduction', 'primeiros_passos', 'getting_started'],
            DocumentType.REQUIREMENTS: ['introducao', 'introduction', 'requisitos', 'requirements'],
            DocumentType.DESIGN: ['visao_geral', 'overview', 'arquitetura', 'architecture'],
            DocumentType.README: ['titulo', 'title', 'descricao', 'description']
        }
        
        return section_keyword in core_sections.get(doc_type, [])