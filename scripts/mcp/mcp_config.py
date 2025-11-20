"""
Configurações do servidor MCP para português brasileiro.
"""

# Configuração de idioma
LANGUAGE = "pt-BR"
LOCALE = "pt_BR.UTF-8"

# Mensagens padrão em português brasileiro
MESSAGES = {
    "tool_not_found": "❌ Ferramenta '{name}' não encontrada. Disponíveis: {available}",
    "execution_error": "❌ Erro ao executar ferramenta '{name}': {error}",
    "discovery_started": "🔍 Iniciando descoberta dinâmica de ferramentas...",
    "discovery_completed": "✅ Descoberta concluída: {count} ferramentas encontradas",
    "tool_discovered": "🔧 Ferramenta descoberta: {name}",
    "server_ready": "🚀 Servidor MCP pronto com {count} ferramentas",
    "analyzing_file": "📄 Analisando arquivo: {file}",
    "scanning_directory": "📁 Escaneando diretório: {directory}",
    "execution_success": "✅ Ferramenta {name} executada com sucesso",
    "parameter_required": "❌ Erro: Parâmetro obrigatório '{param}' não fornecido",
    "operation_completed": "✅ Operação concluída com sucesso"
}

# Configurações de resposta
RESPONSE_CONFIG = {
    "always_portuguese": True,
    "use_brazilian_terms": True,
    "professional_tone": True,
    "include_emojis": True
}

def get_message(key: str, **kwargs) -> str:
    """Retorna mensagem localizada em português brasileiro."""
    message = MESSAGES.get(key, key)
    try:
        return message.format(**kwargs)
    except KeyError:
        return message

def ensure_portuguese_response(text: str) -> str:
    """Garante que a resposta esteja em português brasileiro."""
    # Substitui termos técnicos comuns em inglês
    replacements = {
        "Error": "Erro",
        "Success": "Sucesso",
        "Warning": "Aviso",
        "Info": "Informação",
        "File": "Arquivo",
        "Directory": "Diretório",
        "Project": "Projeto",
        "Analysis": "Análise",
        "Documentation": "Documentação",
        "Planning": "Planejamento",
        "Quality": "Qualidade",
        "Testing": "Testes",
        "Requirements": "Requisitos",
        "Architecture": "Arquitetura"
    }
    
    result = text
    for english, portuguese in replacements.items():
        result = result.replace(english, portuguese)
    
    return result