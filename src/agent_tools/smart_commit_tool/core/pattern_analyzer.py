"""
PatternAnalyzer - Análise de padrões em histórico de commits

Este módulo analisa o histórico de commits de um repositório para identificar
padrões de nomenclatura, estilo de mensagens e idioma predominante.
"""

import re
from collections import Counter
from typing import List, Set

from ..models import CommitInfo, CommitPatterns, MessageStyle


class PatternAnalyzer:
    """
    Analisador de padrões em histórico de commits.

    Identifica padrões como prefixos utilizados (feat, docs, fix, etc.),
    idioma predominante das mensagens e estilo de escrita.
    """

    # Prefixos comuns de conventional commits
    COMMON_PREFIXES = {
        "feat",
        "fix",
        "docs",
        "style",
        "refactor",
        "test",
        "chore",
        "perf",
        "ci",
        "build",
        "cleanup",
    }

    # Palavras indicadoras de idioma
    PORTUGUESE_INDICATORS = {
        "adicionar",
        "adiciona",
        "adicionado",
        "remover",
        "remove",
        "removido",
        "corrigir",
        "corrige",
        "corrigido",
        "atualizar",
        "atualiza",
        "atualizado",
        "implementar",
        "implementa",
        "implementado",
        "criar",
        "cria",
        "criado",
        "melhorar",
        "melhora",
        "melhorado",
        "refatorar",
        "refatora",
        "refatorado",
        "documentar",
        "documenta",
        "documentado",
        "testar",
        "testa",
        "testado",
        "o",
        "a",
        "os",
        "as",
        "do",
        "da",
        "dos",
        "das",
        "no",
        "na",
        "nos",
        "nas",
        "para",
        "por",
        "com",
        "sem",
        "sobre",
        "entre",
        "até",
        "de",
        "em",
        "sistema",
        "função",
        "método",
        "classe",
        "arquivo",
        "código",
    }

    ENGLISH_INDICATORS = {
        "add",
        "adds",
        "added",
        "adding",
        "remove",
        "removes",
        "removed",
        "removing",
        "fix",
        "fixes",
        "fixed",
        "fixing",
        "update",
        "updates",
        "updated",
        "updating",
        "implement",
        "implements",
        "implemented",
        "implementing",
        "create",
        "creates",
        "created",
        "improve",
        "improves",
        "improved",
        "improving",
        "refactor",
        "refactors",
        "refactored",
        "document",
        "documents",
        "documented",
        "test",
        "tests",
        "tested",
        "testing",
        "the",
        "a",
        "an",
        "to",
        "for",
        "with",
        "from",
        "by",
        "in",
        "on",
        "at",
        "system",
        "function",
        "method",
        "class",
        "file",
        "code",
    }

    # Padrões regex para identificar estilos
    IMPERATIVE_PATTERNS = [
        r"\b(add|fix|update|remove|create|implement|refactor|improve|clean)\b",
        r"\b(adicionar|corrigir|atualizar|remover|criar|implementar|refatorar|melhorar|limpar)\b",
    ]

    DESCRIPTIVE_PATTERNS = [
        r"\b(added|fixed|updated|removed|created|implemented|refactored|improved|cleaned)\b",
        r"\b(adicionado|corrigido|atualizado|removido|criado|implementado|refatorado|melhorado|limpado)\b",
    ]

    def analyze_commit_history(self, commits: List[CommitInfo]) -> CommitPatterns:
        """
        Analisa histórico de commits e extrai padrões gerais.

        Args:
            commits: Lista de informações de commits para analisar

        Returns:
            CommitPatterns: Padrões identificados no histórico
        """
        if not commits:
            return CommitPatterns()

        patterns = CommitPatterns()

        # Extrair todos os componentes
        patterns.prefixes = self.extract_prefixes(commits)
        patterns.language = self.extract_language(commits)
        patterns.style = self.extract_style(commits)

        # Calcular estatísticas de mensagem
        message_lengths = [len(commit.message.split("\n")[0]) for commit in commits]
        patterns.avg_message_length = (
            sum(message_lengths) // len(message_lengths) if message_lengths else 50
        )

        # Verificar se commits usam corpo (mensagens multi-linha)
        multiline_count = sum(1 for commit in commits if "\n\n" in commit.message)
        patterns.uses_body = multiline_count > len(commits) * 0.3  # Mais de 30% tem corpo

        return patterns

    def extract_prefixes(self, commits: List[CommitInfo]) -> Set[str]:
        """
        Identifica prefixos utilizados nas mensagens de commit.

        Procura por padrões como "feat:", "fix:", "docs:", etc.

        Args:
            commits: Lista de commits para analisar

        Returns:
            Set[str]: Conjunto de prefixos únicos encontrados
        """
        prefixes = set()

        # Padrão regex para capturar prefixos
        # Formato: "prefix:" ou "prefix(scope):"
        prefix_pattern = re.compile(r"^([a-z]+)(?:\([^)]+\))?:", re.IGNORECASE)

        for commit in commits:
            # Pegar apenas a primeira linha da mensagem
            first_line = commit.message.split("\n")[0].strip()

            # Tentar encontrar prefixo
            match = prefix_pattern.match(first_line)
            if match:
                prefix = match.group(1).lower()
                prefixes.add(prefix)

        return prefixes

    def extract_language(self, commits: List[CommitInfo]) -> str:
        """
        Identifica o idioma predominante das mensagens de commit.

        Usa análise de palavras indicadoras para determinar se as mensagens
        estão predominantemente em português ou inglês.

        Args:
            commits: Lista de commits para analisar

        Returns:
            str: Código do idioma ('pt-BR' ou 'en-US')
        """
        pt_score = 0
        en_score = 0

        for commit in commits:
            # Converter mensagem para minúsculas e dividir em palavras
            message_lower = commit.message.lower()
            words = re.findall(r"\b\w+\b", message_lower)

            # Contar palavras indicadoras
            for word in words:
                if word in self.PORTUGUESE_INDICATORS:
                    pt_score += 1
                if word in self.ENGLISH_INDICATORS:
                    en_score += 1

        # Retornar idioma com maior score
        return "pt-BR" if pt_score > en_score else "en-US"

    def extract_style(self, commits: List[CommitInfo]) -> MessageStyle:
        """
        Identifica o estilo predominante das mensagens de commit.

        Determina se as mensagens seguem estilo imperativo ("Add feature")
        ou descritivo ("Added feature").

        Args:
            commits: Lista de commits para analisar

        Returns:
            MessageStyle: Estilo predominante (IMPERATIVE ou DESCRIPTIVE)
        """
        imperative_count = 0
        descriptive_count = 0

        for commit in commits:
            # Pegar primeira linha, remover prefixo se houver
            first_line = commit.message.split("\n")[0].strip()

            # Remover prefixos convencionais
            if ":" in first_line:
                first_line = first_line.split(":", 1)[1].strip()

            # Verificar padrões imperativos
            for pattern in self.IMPERATIVE_PATTERNS:
                if re.search(pattern, first_line, re.IGNORECASE):
                    imperative_count += 1
                    break

            # Verificar padrões descritivos
            for pattern in self.DESCRIPTIVE_PATTERNS:
                if re.search(pattern, first_line, re.IGNORECASE):
                    descriptive_count += 1
                    break

        # Retornar estilo predominante
        return (
            MessageStyle.IMPERATIVE
            if imperative_count >= descriptive_count
            else MessageStyle.DESCRIPTIVE
        )

    def get_most_common_prefixes(self, commits: List[CommitInfo], top_n: int = 5) -> List[tuple]:
        """
        Retorna os prefixos mais comuns com suas frequências.

        Args:
            commits: Lista de commits para analisar
            top_n: Número de prefixos mais comuns a retornar

        Returns:
            List[tuple]: Lista de tuplas (prefix, count) ordenadas por frequência
        """
        prefixes = []
        prefix_pattern = re.compile(r"^([a-z]+)(?:\([^)]+\))?:", re.IGNORECASE)

        for commit in commits:
            first_line = commit.message.split("\n")[0].strip()
            match = prefix_pattern.match(first_line)
            if match:
                prefix = match.group(1).lower()
                prefixes.append(prefix)

        # Contar e retornar os mais comuns
        counter = Counter(prefixes)
        return counter.most_common(top_n)

    def analyze_message_structure(self, commits: List[CommitInfo]) -> dict:
        """
        Analisa a estrutura das mensagens de commit.

        Returns:
            dict: Estatísticas sobre estrutura das mensagens
        """
        stats = {
            "total_commits": len(commits),
            "with_prefix": 0,
            "with_scope": 0,
            "with_body": 0,
            "with_footer": 0,
            "avg_subject_length": 0,
            "multiline_messages": 0,
        }

        if not commits:
            return stats

        subject_lengths = []
        prefix_pattern = re.compile(r"^([a-z]+)(?:\(([^)]+)\))?:", re.IGNORECASE)

        for commit in commits:
            lines = commit.message.split("\n")
            subject = lines[0].strip()
            subject_lengths.append(len(subject))

            # Verificar prefixo e scope
            match = prefix_pattern.match(subject)
            if match:
                stats["with_prefix"] += 1
                if match.group(2):  # Grupo 2 é o scope
                    stats["with_scope"] += 1

            # Verificar corpo e rodapé
            if len(lines) > 2 and lines[1].strip() == "":
                stats["with_body"] += 1
                stats["multiline_messages"] += 1

                # Verificar se existe rodapé (geralmente indicado por keywords)
                for line in lines[2:]:
                    if any(
                        keyword in line.lower()
                        for keyword in ["breaking", "fixes", "closes", "refs"]
                    ):
                        stats["with_footer"] += 1
                        break

        stats["avg_subject_length"] = (
            sum(subject_lengths) // len(subject_lengths) if subject_lengths else 50
        )

        return stats
