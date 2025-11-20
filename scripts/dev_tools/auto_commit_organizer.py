#!/usr/bin/env python3
"""
Auto Commit Organizer - Script para organizar commits automaticamente

Este script analisa arquivos não rastreados no Git e os organiza em commits
profissionais seguindo convenções de commit (Conventional Commits).

Convenções de Commit:
- feat: Nova funcionalidade
- fix: Correção de bug
- docs: Documentação
- style: Formatação, espaços em branco
- refactor: Refatoração de código
- test: Adição ou correção de testes
- chore: Tarefas de manutenção, configuração
- perf: Melhorias de performance
- build: Mudanças no sistema de build
- ci: Mudanças em CI/CD
"""

import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict


class CommitOrganizer:
    """Organizador automático de commits."""
    
    # Mapeamento de padrões para tipos de commit
    COMMIT_TYPES = {
        'feat': {
            'patterns': ['src/agent_tools/tools/', 'src/agent_tools/api/', 'src/agent_tools/gui/'],
            'description': 'Nova funcionalidade'
        },
        'fix': {
            'patterns': ['fix_', 'patch_', 'hotfix_'],
            'description': 'Correção de bug'
        },
        'docs': {
            'patterns': ['docs/', '.md', 'README', 'CHANGELOG', 'GUIDE', 'TUTORIAL'],
            'description': 'Documentação'
        },
        'test': {
            'patterns': ['tests/', 'test_', '_test.py', 'spec_', '_spec.'],
            'description': 'Testes'
        },
        'chore': {
            'patterns': ['config/', '.json', '.yaml', '.yml', '.toml', '.ini', 
                        '.env', 'requirements.txt', 'setup.py', 'pyproject.toml'],
            'description': 'Configuração e manutenção'
        },
        'refactor': {
            'patterns': ['refactor_', 'optimize_'],
            'description': 'Refatoração'
        },
        'perf': {
            'patterns': ['performance_', 'optimization/', 'cache_'],
            'description': 'Performance'
        },
        'build': {
            'patterns': ['build/', 'dist/', 'Dockerfile', 'docker-compose'],
            'description': 'Sistema de build'
        },
        'style': {
            'patterns': ['.css', '.scss', '.less'],
            'description': 'Estilo e formatação'
        },
    }
    
    # Categorias especiais
    SPECIAL_CATEGORIES = {
        'examples': ('feat', 'adicionar exemplos de uso'),
        'scripts': ('chore', 'adicionar scripts utilitários'),
        'backup': ('chore', 'adicionar backups'),
        'logs': ('chore', 'adicionar logs'),
    }
    
    def __init__(self, dry_run: bool = False, verbose: bool = False, auto_yes: bool = False):
        """
        Inicializa o organizador.
        
        Args:
            dry_run: Se True, apenas mostra o que seria feito sem executar
            verbose: Se True, mostra informações detalhadas
            auto_yes: Se True, confirma automaticamente sem perguntar
        """
        self.dry_run = dry_run
        self.verbose = verbose
        self.auto_yes = auto_yes
        self.repo_root = Path.cwd()
    
    def run_git_command(self, command: List[str]) -> Tuple[bool, str]:
        """
        Executa um comando git.
        
        Args:
            command: Lista com o comando e argumentos
            
        Returns:
            Tupla (sucesso, output)
        """
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )
            return True, result.stdout
        except subprocess.CalledProcessError as e:
            return False, e.stderr
    
    def get_untracked_files(self) -> List[str]:
        """
        Obtém lista de arquivos não rastreados.
        
        Returns:
            Lista de caminhos de arquivos
        """
        success, output = self.run_git_command(['git', 'status', '--short'])
        if not success:
            print(f"[ERRO] Falha ao obter status do git: {output}")
            return []
        
        untracked = []
        for line in output.strip().split('\n'):
            if line.startswith('??'):
                file_path = line[3:].strip()
                untracked.append(file_path)
        
        return untracked
    
    def categorize_file(self, file_path: str) -> Tuple[str, str]:
        """
        Categoriza um arquivo pelo tipo de commit.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Tupla (tipo_commit, categoria_descritiva)
        """
        file_path_lower = file_path.lower()
        
        # Verificar categorias especiais primeiro
        for category, (commit_type, description) in self.SPECIAL_CATEGORIES.items():
            if file_path_lower.startswith(category):
                return commit_type, category
        
        # Verificar padrões de tipos de commit
        for commit_type, config in self.COMMIT_TYPES.items():
            for pattern in config['patterns']:
                if pattern.lower() in file_path_lower:
                    return commit_type, self._get_subcategory(file_path)
        
        # Padrão: chore
        return 'chore', 'outros'
    
    def _get_subcategory(self, file_path: str) -> str:
        """
        Obtém subcategoria do arquivo baseado no caminho.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Nome da subcategoria
        """
        parts = Path(file_path).parts
        
        if len(parts) > 1:
            # Retornar o diretório principal
            if parts[0] in ['src', 'tests', 'docs', 'scripts', 'config']:
                if len(parts) > 2:
                    return f"{parts[0]}/{parts[1]}"
                return parts[0]
            return parts[0]
        
        return 'root'
    
    def organize_files(self, files: List[str]) -> Dict[str, Dict[str, List[str]]]:
        """
        Organiza arquivos por tipo de commit e categoria.
        
        Args:
            files: Lista de arquivos
            
        Returns:
            Dicionário {tipo_commit: {categoria: [arquivos]}}
        """
        organized = defaultdict(lambda: defaultdict(list))
        
        for file_path in files:
            commit_type, category = self.categorize_file(file_path)
            organized[commit_type][category].append(file_path)
        
        return dict(organized)
    
    def generate_commit_message(
        self, 
        commit_type: str, 
        category: str, 
        files: List[str]
    ) -> str:
        """
        Gera mensagem de commit profissional e detalhada.
        
        Args:
            commit_type: Tipo do commit (feat, fix, docs, etc.)
            category: Categoria dos arquivos
            files: Lista de arquivos
            
        Returns:
            Mensagem de commit formatada seguindo convenções profissionais
        """
        # Analisar arquivos para gerar título contextual
        title = self._generate_title(commit_type, category, files)
        
        # Corpo do commit com detalhes profissionais
        body_lines = self._generate_detailed_body(commit_type, category, files)
        
        # Adicionar contexto e propósito
        context = self._get_detailed_context(commit_type, category, files)
        if context:
            body_lines.append("")
            body_lines.append(context)
        
        # Adicionar referências se aplicável
        references = self._get_references(commit_type, category, files)
        if references:
            body_lines.append("")
            body_lines.append(references)
        
        # Montar mensagem completa
        message = title
        if body_lines:
            message += "\n\n" + "\n".join(body_lines)
        
        return message
    
    def _generate_title(self, commit_type: str, category: str, files: List[str]) -> str:
        """
        Gera título contextual e descritivo para o commit.
        
        Args:
            commit_type: Tipo do commit
            category: Categoria dos arquivos
            files: Lista de arquivos
            
        Returns:
            Título do commit
        """
        # Analisar conteúdo dos arquivos para título mais específico
        if 'docs' in category.lower():
            doc_types = self._analyze_doc_types(files)
            if 'guia' in doc_types or 'guide' in doc_types:
                return f"{commit_type}: adicionar guias e documentação de {category}"
            elif 'resumo' in doc_types or 'summary' in doc_types:
                return f"{commit_type}: adicionar resumos e relatórios de {category}"
            elif 'tutorial' in doc_types:
                return f"{commit_type}: adicionar tutoriais de {category}"
            else:
                return f"{commit_type}: adicionar documentação de {category}"
        
        elif 'test' in category.lower():
            test_types = self._analyze_test_types(files)
            return f"{commit_type}: adicionar {test_types} para {category}"
        
        elif 'src' in category.lower():
            component = self._extract_component_name(category, files)
            return f"{commit_type}: implementar {component}"
        
        elif 'config' in category.lower():
            config_purpose = self._analyze_config_purpose(files)
            return f"{commit_type}: configurar {config_purpose}"
        
        elif 'examples' in category.lower():
            return f"{commit_type}: adicionar exemplos de uso e demonstrações"
        
        elif 'scripts' in category.lower():
            script_purpose = self._analyze_script_purpose(files)
            return f"{commit_type}: adicionar scripts de {script_purpose}"
        
        elif category == 'root':
            return f"{commit_type}: adicionar arquivos de configuração na raiz"
        
        else:
            category_name = category.replace('_', ' ').replace('/', ' - ')
            return f"{commit_type}: adicionar {category_name}"
    
    def _generate_detailed_body(
        self, 
        commit_type: str, 
        category: str, 
        files: List[str]
    ) -> List[str]:
        """
        Gera corpo detalhado do commit com informações específicas.
        
        Args:
            commit_type: Tipo do commit
            category: Categoria
            files: Lista de arquivos
            
        Returns:
            Lista de linhas do corpo do commit
        """
        body_lines = []
        
        # Analisar propósito e conteúdo dos arquivos
        purpose_analysis = self._analyze_file_purposes(files, category)
        
        # Adicionar descrições de alto nível primeiro
        if purpose_analysis['high_level']:
            body_lines.extend(purpose_analysis['high_level'])
            body_lines.append("")
        
        # Agrupar arquivos por subdiretório e tipo
        file_structure = self._analyze_file_structure(files)
        
        # Gerar descrições detalhadas por grupo
        for group_name, group_files in sorted(file_structure.items()):
            descriptions = self._generate_rich_descriptions(group_name, group_files, commit_type)
            body_lines.extend(descriptions)
        
        # Adicionar seção de funcionalidades/características se relevante
        features = self._extract_features(files, commit_type, category)
        if features:
            body_lines.append("")
            body_lines.extend(features)
        
        return body_lines
    
    def _analyze_file_structure(self, files: List[str]) -> Dict[str, List[str]]:
        """
        Analisa estrutura de arquivos e agrupa logicamente.
        
        Args:
            files: Lista de arquivos
            
        Returns:
            Dicionário {grupo: [arquivos]}
        """
        structure = defaultdict(list)
        
        for file_path in files:
            path = Path(file_path)
            
            # Determinar grupo baseado na estrutura
            if len(path.parts) > 1:
                # Usar diretório pai como grupo
                group = str(Path(*path.parts[:-1]))
            else:
                # Arquivo na raiz
                group = 'root'
            
            structure[group].append(file_path)
        
        return dict(structure)
    
    def _generate_rich_descriptions(
        self, 
        group_name: str, 
        files: List[str],
        commit_type: str
    ) -> List[str]:
        """
        Gera descrições ricas e detalhadas para grupo de arquivos.
        
        Args:
            group_name: Nome do grupo
            files: Lista de arquivos do grupo
            commit_type: Tipo do commit
            
        Returns:
            Lista de descrições detalhadas
        """
        descriptions = []
        
        # Analisar tipos de arquivo no grupo
        extensions = defaultdict(list)
        for file_path in files:
            ext = Path(file_path).suffix or 'outros'
            extensions[ext].append(Path(file_path).name)
        
        # Gerar descrições ricas por tipo
        for ext, file_names in sorted(extensions.items()):
            if ext == '.py':
                verb = self._get_action_verb(commit_type, 'python')
                descriptions.append(f"- {verb} {len(file_names)} módulo{'s' if len(file_names) > 1 else ''} Python")
                # Listar arquivos importantes com descrição
                for name in sorted(file_names)[:4]:  # Primeiros 4
                    descriptions.append(f"  - {name}")
                if len(file_names) > 4:
                    descriptions.append(f"  - ... e mais {len(file_names) - 4} módulos")
            
            elif ext == '.md':
                doc_type = self._classify_markdown_type(file_names)
                descriptions.append(f"- Adicionar {len(file_names)} {doc_type}")
                for name in sorted(file_names)[:4]:
                    descriptions.append(f"  - {name}")
                if len(file_names) > 4:
                    descriptions.append(f"  - ... e mais {len(file_names) - 4} documentos")
            
            elif ext in ['.json', '.yaml', '.yml']:
                descriptions.append(f"- Configurar {len(file_names)} arquivo{'s' if len(file_names) > 1 else ''} de configuração")
                for name in sorted(file_names)[:4]:
                    descriptions.append(f"  - {name}")
                if len(file_names) > 4:
                    descriptions.append(f"  - ... e mais {len(file_names) - 4} configurações")
            
            elif ext == '.txt':
                descriptions.append(f"- Incluir {len(file_names)} arquivo{'s' if len(file_names) > 1 else ''} de texto")
                for name in sorted(file_names)[:3]:
                    descriptions.append(f"  - {name}")
            
            else:
                descriptions.append(f"- Adicionar {len(file_names)} arquivo{'s' if len(file_names) > 1 else ''} {ext}")
        
        return descriptions
    
    def _get_action_verb(self, commit_type: str, file_type: str) -> str:
        """Retorna verbo apropriado baseado no tipo de commit."""
        verbs = {
            'feat': 'Implementar',
            'fix': 'Corrigir',
            'refactor': 'Refatorar',
            'perf': 'Otimizar',
            'test': 'Adicionar',
            'docs': 'Documentar',
            'chore': 'Adicionar',
            'build': 'Configurar',
        }
        return verbs.get(commit_type, 'Adicionar')
    
    def _classify_markdown_type(self, file_names: List[str]) -> str:
        """Classifica tipo de documentos Markdown."""
        names_lower = ' '.join(file_names).lower()
        
        if 'readme' in names_lower:
            return 'documentos README'
        elif 'guide' in names_lower or 'guia' in names_lower:
            return 'guias de uso'
        elif 'tutorial' in names_lower:
            return 'tutoriais'
        elif 'summary' in names_lower or 'resumo' in names_lower:
            return 'resumos executivos'
        elif 'changelog' in names_lower:
            return 'registros de mudanças'
        else:
            return 'documentos Markdown'
    
    def _analyze_file_purposes(self, files: List[str], category: str) -> Dict[str, List[str]]:
        """
        Analisa propósitos dos arquivos para descrição de alto nível.
        
        Args:
            files: Lista de arquivos
            category: Categoria
            
        Returns:
            Dicionário com análise de propósito
        """
        analysis = {'high_level': []}
        
        # Detectar padrões comuns
        has_readme = any('readme' in f.lower() for f in files)
        has_config = any(f.endswith(('.json', '.yaml', '.yml')) for f in files)
        has_tests = any('test' in f.lower() for f in files)
        has_docs = any(f.endswith('.md') for f in files)
        has_scripts = any(f.endswith('.py') and 'script' in category.lower() for f in files)
        
        # Gerar descrição de alto nível
        purposes = []
        
        if has_readme:
            purposes.append("documentação principal")
        if has_config:
            purposes.append("configurações do sistema")
        if has_tests:
            purposes.append("testes automatizados")
        if has_docs and not has_readme:
            purposes.append("documentação técnica")
        if has_scripts:
            purposes.append("scripts utilitários")
        
        if purposes:
            if len(purposes) == 1:
                analysis['high_level'].append(f"Adicionar {purposes[0]}")
            elif len(purposes) == 2:
                analysis['high_level'].append(f"Adicionar {purposes[0]} e {purposes[1]}")
            else:
                analysis['high_level'].append(f"Adicionar {', '.join(purposes[:-1])} e {purposes[-1]}")
        
        return analysis
    
    def _extract_features(self, files: List[str], commit_type: str, category: str) -> List[str]:
        """
        Extrai características/funcionalidades dos arquivos.
        
        Args:
            files: Lista de arquivos
            commit_type: Tipo do commit
            category: Categoria
            
        Returns:
            Lista de características
        """
        features = []
        
        # Analisar nomes de arquivos para extrair funcionalidades
        file_names = [Path(f).stem.lower() for f in files]
        
        # Detectar funcionalidades comuns
        feature_keywords = {
            'analyzer': 'Análise e processamento',
            'generator': 'Geração automática',
            'validator': 'Validação de dados',
            'optimizer': 'Otimização de performance',
            'manager': 'Gerenciamento de recursos',
            'handler': 'Tratamento de eventos',
            'processor': 'Processamento de dados',
            'executor': 'Execução de tarefas',
            'monitor': 'Monitoramento de sistema',
            'detector': 'Detecção automática',
        }
        
        detected_features = set()
        for keyword, description in feature_keywords.items():
            if any(keyword in name for name in file_names):
                detected_features.add(description)
        
        # Adicionar funcionalidades específicas por tipo
        if commit_type == 'feat' and detected_features:
            features.append("Funcionalidades implementadas:")
            for feature in sorted(detected_features):
                features.append(f"- {feature}")
        
        elif commit_type == 'test' and len(files) > 3:
            features.append("Cobertura de testes:")
            features.append(f"- {len(files)} arquivos de teste")
            if any('integration' in f.lower() for f in files):
                features.append("- Testes de integração")
            if any('unit' in f.lower() for f in files):
                features.append("- Testes unitários")
        
        elif commit_type == 'docs' and len(files) > 5:
            doc_categories = set()
            for f in files:
                if 'guide' in f.lower() or 'guia' in f.lower():
                    doc_categories.add("Guias de uso")
                if 'api' in f.lower():
                    doc_categories.add("Documentação de API")
                if 'tutorial' in f.lower():
                    doc_categories.add("Tutoriais")
                if 'spec' in f.lower():
                    doc_categories.add("Especificações")
            
            if doc_categories:
                features.append("Documentação incluída:")
                for cat in sorted(doc_categories):
                    features.append(f"- {cat}")
        
        return features
    
    def _generate_statistics(self, files: List[str]) -> List[str]:
        """
        Gera estatísticas sobre os arquivos.
        
        Args:
            files: Lista de arquivos
            
        Returns:
            Lista de linhas com estatísticas
        """
        stats = []
        
        # Contar por extensão
        ext_count = defaultdict(int)
        for file_path in files:
            ext = Path(file_path).suffix or 'outros'
            ext_count[ext] += 1
        
        stats.append("Estatísticas:")
        for ext, count in sorted(ext_count.items(), key=lambda x: x[1], reverse=True):
            stats.append(f"- {count} arquivos {ext}")
        
        return stats
    
    def _analyze_doc_types(self, files: List[str]) -> str:
        """Analisa tipos de documentação."""
        doc_types = set()
        for file_path in files:
            lower_path = file_path.lower()
            if 'guia' in lower_path or 'guide' in lower_path:
                doc_types.add('guia')
            if 'resumo' in lower_path or 'summary' in lower_path:
                doc_types.add('resumo')
            if 'tutorial' in lower_path:
                doc_types.add('tutorial')
            if 'relatorio' in lower_path or 'report' in lower_path:
                doc_types.add('relatorio')
        return ', '.join(doc_types) if doc_types else 'documentação'
    
    def _analyze_test_types(self, files: List[str]) -> str:
        """Analisa tipos de testes."""
        if any('integration' in f.lower() for f in files):
            return 'testes de integração'
        elif any('unit' in f.lower() for f in files):
            return 'testes unitários'
        elif any('performance' in f.lower() for f in files):
            return 'testes de performance'
        else:
            return 'testes'
    
    def _extract_component_name(self, category: str, files: List[str]) -> str:
        """Extrai nome do componente sendo implementado."""
        # Tentar extrair do caminho
        parts = category.split('/')
        if len(parts) > 1:
            return parts[-1].replace('_', ' ')
        
        # Tentar extrair dos nomes de arquivo
        common_prefix = self._find_common_prefix([Path(f).stem for f in files])
        if common_prefix and len(common_prefix) > 3:
            return common_prefix.replace('_', ' ')
        
        return category.replace('_', ' ')
    
    def _analyze_config_purpose(self, files: List[str]) -> str:
        """Analisa propósito das configurações."""
        purposes = []
        for file_path in files:
            lower_path = file_path.lower()
            if 'mcp' in lower_path:
                purposes.append('MCP')
            if 'api' in lower_path:
                purposes.append('API')
            if 'optimization' in lower_path or 'otimizacao' in lower_path:
                purposes.append('otimização')
            if 'analysis' in lower_path or 'analise' in lower_path:
                purposes.append('análise')
        
        return ' e '.join(set(purposes)) if purposes else 'sistema'
    
    def _analyze_script_purpose(self, files: List[str]) -> str:
        """Analisa propósito dos scripts."""
        purposes = []
        for file_path in files:
            lower_path = file_path.lower()
            if 'test' in lower_path or 'validate' in lower_path:
                purposes.append('teste e validação')
            if 'debug' in lower_path:
                purposes.append('debug')
            if 'fix' in lower_path:
                purposes.append('correção')
            if 'analysis' in lower_path or 'analise' in lower_path:
                purposes.append('análise')
        
        return ' e '.join(set(purposes)) if purposes else 'utilitários'
    
    def _find_common_prefix(self, strings: List[str]) -> str:
        """Encontra prefixo comum em lista de strings."""
        if not strings:
            return ''
        
        prefix = strings[0]
        for s in strings[1:]:
            while not s.startswith(prefix):
                prefix = prefix[:-1]
                if not prefix:
                    return ''
        
        return prefix
    
    def _get_detailed_context(
        self, 
        commit_type: str, 
        category: str, 
        files: List[str]
    ) -> str:
        """
        Gera contexto detalhado e profissional para o commit.
        
        Args:
            commit_type: Tipo do commit
            category: Categoria
            files: Lista de arquivos
            
        Returns:
            Texto de contexto detalhado multi-linha
        """
        context_lines = []
        
        # Primeira linha: propósito principal
        main_purpose = self._get_main_purpose(commit_type, category, files)
        if main_purpose:
            context_lines.append(main_purpose)
        
        # Adicionar detalhes específicos
        details = self._get_context_details(commit_type, category, files)
        if details:
            context_lines.append("")
            context_lines.extend(details)
        
        return '\n'.join(context_lines) if context_lines else ''
    
    def _get_main_purpose(self, commit_type: str, category: str, files: List[str]) -> str:
        """Retorna propósito principal do commit."""
        file_count = len(files)
        
        if commit_type == 'docs':
            if 'guia' in category.lower() or 'guide' in category.lower():
                return f"Documentação de {file_count} guia{'s' if file_count > 1 else ''} para facilitar uso e compreensão do sistema."
            elif 'resumo' in category.lower() or 'summary' in category.lower():
                return f"Resumos executivos e relatórios de progresso do projeto."
            elif 'api' in category.lower():
                return f"Documentação de API para referência de desenvolvedores."
            elif 'tutorial' in category.lower():
                return f"Tutoriais passo a passo para casos de uso comuns."
            elif 'spec' in category.lower():
                return f"Especificações técnicas e requisitos do sistema."
            else:
                return f"Documentação técnica para melhor compreensão e manutenção do projeto."
        
        elif commit_type == 'test':
            if 'integration' in category.lower():
                return f"Testes de integração para validar interação entre {file_count} componente{'s' if file_count > 1 else ''}."
            elif 'unit' in category.lower():
                return f"Testes unitários para garantir correção de componentes individuais."
            elif 'performance' in category.lower():
                return f"Testes de performance para validar eficiência do sistema."
            else:
                return f"Testes automatizados para garantir qualidade e correção do código."
        
        elif commit_type == 'feat':
            if 'api' in category.lower():
                return f"Nova funcionalidade de API para integração com serviços externos."
            elif 'gui' in category.lower() or 'interface' in category.lower():
                return f"Nova interface gráfica para melhor experiência do usuário."
            elif 'tool' in category.lower():
                return f"Nova ferramenta para auxiliar no desenvolvimento."
            else:
                return f"Nova funcionalidade implementada seguindo requisitos do projeto."
        
        elif commit_type == 'chore':
            if 'config' in category.lower():
                return f"Configurações necessárias para funcionamento correto do sistema."
            elif 'mcp' in category.lower():
                return f"Configurações de integração com Model Context Protocol."
            elif 'script' in category.lower():
                return f"Scripts utilitários para automação e manutenção."
            else:
                return f"Arquivos de manutenção e configuração do projeto."
        
        elif commit_type == 'refactor':
            return f"Refatoração de {file_count} arquivo{'s' if file_count > 1 else ''} para melhorar qualidade e manutenibilidade."
        
        elif commit_type == 'perf':
            return f"Otimizações de performance para melhor eficiência e velocidade."
        
        elif commit_type == 'fix':
            return f"Correções de bugs identificados durante testes e uso."
        
        elif commit_type == 'build':
            return f"Configurações de build e deployment do projeto."
        
        else:
            return f"Arquivos relacionados a {category} do projeto."
    
    def _get_context_details(self, commit_type: str, category: str, files: List[str]) -> List[str]:
        """Retorna detalhes adicionais do contexto."""
        details = []
        
        # Analisar características dos arquivos
        has_python = any(f.endswith('.py') for f in files)
        has_docs = any(f.endswith('.md') for f in files)
        has_config = any(f.endswith(('.json', '.yaml', '.yml')) for f in files)
        has_tests = any('test' in f.lower() for f in files)
        
        # Adicionar detalhes específicos por tipo
        if commit_type == 'feat' and has_python:
            details.append("Componentes implementados:")
            components = self._extract_component_names(files)
            for comp in components[:5]:  # Máximo 5
                details.append(f"- {comp}")
        
        elif commit_type == 'docs' and len(files) > 3:
            details.append("Áreas documentadas:")
            areas = self._extract_documentation_areas(files)
            for area in areas[:5]:
                details.append(f"- {area}")
        
        elif commit_type == 'chore' and has_config:
            details.append("Configurações incluídas:")
            if 'mcp' in category.lower():
                details.append("- Integração MCP")
            if 'api' in category.lower():
                details.append("- Configuração de API")
            if 'optimization' in category.lower():
                details.append("- Otimizações de sistema")
        
        elif commit_type == 'test' and has_tests:
            test_types = []
            if any('integration' in f.lower() for f in files):
                test_types.append("- Testes de integração end-to-end")
            if any('unit' in f.lower() for f in files):
                test_types.append("- Testes unitários de componentes")
            if any('performance' in f.lower() for f in files):
                test_types.append("- Testes de performance e carga")
            
            if test_types:
                details.append("Tipos de teste:")
                details.extend(test_types)
        
        return details
    
    def _extract_component_names(self, files: List[str]) -> List[str]:
        """Extrai nomes de componentes dos arquivos."""
        components = set()
        for f in files:
            name = Path(f).stem
            # Remover prefixos comuns
            name = name.replace('test_', '').replace('_test', '')
            # Converter para título
            name = name.replace('_', ' ').title()
            if len(name) > 3:  # Ignorar nomes muito curtos
                components.add(name)
        return sorted(components)
    
    def _extract_documentation_areas(self, files: List[str]) -> List[str]:
        """Extrai áreas de documentação."""
        areas = set()
        for f in files:
            parts = Path(f).parts
            if len(parts) > 1:
                # Pegar diretório principal
                area = parts[1] if parts[0] == 'docs' else parts[0]
                area = area.replace('_', ' ').replace('-', ' ').title()
                areas.add(area)
        return sorted(areas)
    
    def _get_references(
        self, 
        commit_type: str, 
        category: str, 
        files: List[str]
    ) -> str:
        """
        Gera referências e metadados para o commit.
        
        Args:
            commit_type: Tipo do commit
            category: Categoria
            files: Lista de arquivos
            
        Returns:
            Texto com referências
        """
        references = []
        
        # Adicionar referência a specs se aplicável
        if any('spec' in f.lower() for f in files):
            references.append("Relacionado a especificações do projeto")
        
        # Adicionar referência a tasks se aplicável
        if any('task' in f.lower() for f in files):
            references.append("Relacionado a tarefas de implementação")
        
        # Adicionar referência a requirements se aplicável
        if any('requirement' in f.lower() for f in files):
            references.append("Relacionado a requisitos do sistema")
        
        # Adicionar nota sobre sistema de commit inteligente
        if 'smart_commit' in category.lower() or any('smart_commit' in f.lower() for f in files):
            references.append("Parte do Sistema de Commit Inteligente")
        
        return '\n'.join(references) if references else ''
    
    def create_commit(
        self, 
        commit_type: str, 
        category: str, 
        files: List[str]
    ) -> bool:
        """
        Cria um commit com os arquivos especificados.
        
        Args:
            commit_type: Tipo do commit
            category: Categoria
            files: Lista de arquivos
            
        Returns:
            True se sucesso, False caso contrário
        """
        # Gerar mensagem
        message = self.generate_commit_message(commit_type, category, files)
        
        if self.verbose or self.dry_run:
            print(f"\n{'='*70}")
            print(f"[COMMIT] Tipo: {commit_type} - Categoria: {category}")
            print(f"[ARQUIVOS] Total: {len(files)}")
            print(f"\n[MENSAGEM]")
            print(message)
            print(f"{'='*70}")
        
        if self.dry_run:
            print("[DRY RUN] Commit nao executado (simulacao)")
            return True
        
        # Adicionar arquivos
        for file_path in files:
            success, output = self.run_git_command(['git', 'add', file_path])
            if not success:
                print(f"[ERRO] Falha ao adicionar {file_path}: {output}")
                return False
        
        # Criar commit
        success, output = self.run_git_command(['git', 'commit', '-m', message])
        if not success:
            print(f"[ERRO] Falha ao criar commit: {output}")
            return False
        
        print(f"[OK] Commit criado com sucesso!")
        return True
    
    def process_all(self) -> int:
        """
        Processa todos os arquivos não rastreados.
        
        Returns:
            Número de commits criados
        """
        print("[*] Analisando arquivos nao rastreados...")
        
        untracked = self.get_untracked_files()
        if not untracked:
            print("[OK] Nenhum arquivo nao rastreado encontrado!")
            return 0
        
        print(f"[INFO] Encontrados {len(untracked)} arquivos nao rastreados")
        
        # Organizar arquivos
        organized = self.organize_files(untracked)
        
        # Mostrar resumo
        print(f"\n[RESUMO] Organizacao dos arquivos:")
        for commit_type, categories in sorted(organized.items()):
            total_files = sum(len(files) for files in categories.values())
            print(f"  {commit_type}: {total_files} arquivos em {len(categories)} categorias")
        
        # Confirmar com usuário (se não for dry run e não for auto-yes)
        if not self.dry_run and not self.auto_yes:
            print(f"\n[AVISO] Serao criados {sum(len(cats) for cats in organized.values())} commits")
            response = input("Deseja continuar? (s/N): ").strip().lower()
            if response not in ['s', 'sim', 'y', 'yes']:
                print("[CANCELADO] Operacao cancelada pelo usuario")
                return 0
        elif not self.dry_run:
            print(f"\n[AUTO] Criando {sum(len(cats) for cats in organized.values())} commits automaticamente...")
        
        # Criar commits
        commits_created = 0
        for commit_type, categories in sorted(organized.items()):
            for category, files in sorted(categories.items()):
                if self.create_commit(commit_type, category, files):
                    commits_created += 1
        
        print(f"\n[CONCLUIDO] Processo concluido! {commits_created} commits criados.")
        return commits_created


def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Organizador automático de commits Git',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python auto_commit_organizer.py                    # Executar normalmente
  python auto_commit_organizer.py --dry-run          # Simular sem executar
  python auto_commit_organizer.py --verbose          # Modo detalhado
  python auto_commit_organizer.py --dry-run -v       # Simular com detalhes
        """
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Simular operação sem executar commits'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Modo verboso com informações detalhadas'
    )
    
    parser.add_argument(
        '-y', '--yes',
        action='store_true',
        help='Confirmar automaticamente sem perguntar'
    )
    
    args = parser.parse_args()
    
    # Criar organizador e processar
    organizer = CommitOrganizer(
        dry_run=args.dry_run, 
        verbose=args.verbose,
        auto_yes=args.yes
    )
    
    try:
        commits_created = organizer.process_all()
        sys.exit(0 if commits_created >= 0 else 1)
    except KeyboardInterrupt:
        print("\n\n[CANCELADO] Operacao interrompida pelo usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERRO] Erro inesperado: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
