"""
Ferramenta de análise de qualidade de código.
"""

from pathlib import Path

def analyze_code_quality(path: str) -> str:
    """
    Analisa a qualidade do código em um diretório ou arquivo.
    
    Args:
        path: Caminho do arquivo ou diretório para análise
        
    Returns:
        Relatório de análise de qualidade
    """
    try:
        target_path = Path(path)
        if not target_path.exists():
            return f"❌ Erro: Caminho não encontrado: {path}"
        
        if target_path.is_file():
            # Análise de arquivo único
            if target_path.suffix == '.py':
                return _analyze_python_file(target_path)
            else:
                return f"📄 Análise de arquivo: {target_path.name}\n\n✅ Arquivo encontrado e acessível."
        else:
            # Análise de diretório
            return _analyze_directory(target_path)
            
    except Exception as e:
        return f"❌ Erro na análise: {str(e)}"

def _analyze_python_file(file_path: Path) -> str:
    """Analisa um arquivo Python específico."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        total_lines = len(lines)
        empty_lines = sum(1 for line in lines if not line.strip())
        comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
        
        return f"""📄 Análise de Qualidade - {file_path.name}

📊 Métricas Básicas:
- Total de linhas: {total_lines}
- Linhas vazias: {empty_lines}
- Linhas de comentário: {comment_lines}
- Linhas de código: {total_lines - empty_lines - comment_lines}

✅ Recomendações:
- Manter proporção de comentários adequada
- Verificar complexidade das funções
- Adicionar docstrings se necessário
- Considerar usar ferramentas como pylint ou black

Análise concluída com sucesso!"""
        
    except Exception as e:
        return f"❌ Erro ao analisar arquivo: {str(e)}"

def _analyze_directory(dir_path: Path) -> str:
    """Analisa um diretório completo."""
    try:
        py_files = list(dir_path.rglob("*.py"))
        js_files = list(dir_path.rglob("*.js"))
        ts_files = list(dir_path.rglob("*.ts"))
        
        total_files = len(py_files) + len(js_files) + len(ts_files)
        
        # Análise básica de alguns arquivos Python
        total_lines = 0
        for py_file in py_files[:10]:  # Limita para performance
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    total_lines += len(f.readlines())
            except:
                pass
        
        return f"""📁 Análise de Qualidade - {dir_path.name}

📊 Estrutura do Projeto:
- Arquivos Python: {len(py_files)}
- Arquivos JavaScript: {len(js_files)}
- Arquivos TypeScript: {len(ts_files)}
- Total de arquivos de código: {total_files}
- Linhas de código (amostra): {total_lines}

🔍 Diretório: {dir_path.absolute()}

✅ Recomendações Gerais:
- Implementar testes automatizados
- Configurar linting (pylint, eslint)
- Usar formatação automática (black, prettier)
- Adicionar documentação de APIs
- Configurar CI/CD pipeline
- Implementar code review process

🛠️ Ferramentas Sugeridas:
- Python: pytest, black, pylint, mypy
- JavaScript/TypeScript: jest, eslint, prettier
- Geral: pre-commit hooks, SonarQube

Análise de diretório concluída!"""
        
    except Exception as e:
        return f"❌ Erro ao analisar diretório: {str(e)}"