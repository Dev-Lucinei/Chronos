"""
Sistema de consolidação automática de duplicatas.

Este módulo implementa algoritmos inteligentes de merge que preservam conteúdo único,
criam backups de segurança e validam a integridade pós-consolidação.
"""

import os
import shutil
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass, field
import json
import re

from .duplication_detector import DuplicationReport, DuplicationGroup, DuplicationMatch
from .models import DocumentInfo, MigrationPlan


@dataclass
class ConsolidationResult:
    """Resultado de uma operação de consolidação."""
    source_files: List[str]
    target_file: str
    backup_files: List[str]
    merged_content: str
    preserved_sections: List[str]
    removed_duplicates: int
    success: bool
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Converter para dicionário."""
        return {
            'source_files': self.source_files,
            'target_file': self.target_file,
            'backup_files': self.backup_files,
            'merged_content_length': len(self.merged_content),
            'preserved_sections': self.preserved_sections,
            'removed_duplicates': self.removed_duplicates,
            'success': self.success,
            'error_message': self.error_message
        }


@dataclass
class ConsolidationPlan:
    """Plano de consolidação com operações detalhadas."""
    operations: List[Dict] = field(default_factory=list)
    backup_directory: str = ""
    estimated_space_saved: int = 0
    risk_level: str = "low"  # low, medium, high
    
    def add_operation(self, operation_type: str, source_files: List[str], 
                     target_file: str, reason: str, risk: str = "low"):
        """Adicionar operação ao plano."""
        self.operations.append({
            'type': operation_type,
            'source_files': source_files,
            'target_file': target_file,
            'reason': reason,
            'risk': risk,
            'timestamp': datetime.now().isoformat()
        })
    
    def to_dict(self) -> Dict:
        """Converter para dicionário."""
        return {
            'operations': self.operations,
            'backup_directory': self.backup_directory,
            'estimated_space_saved': self.estimated_space_saved,
            'risk_level': self.risk_level,
            'total_operations': len(self.operations)
        }


class ConsolidationEngine:
    """Motor de consolidação automática de duplicatas."""
    
    def __init__(self, project_root: str):
        """Inicializar com diretório raiz do projeto."""
        self.project_root = Path(project_root)
        self.backup_dir = self.project_root / ".consolidation_backups"
        self.dry_run = False
        
    def create_consolidation_plan(self, duplication_report: DuplicationReport) -> ConsolidationPlan:
        """Criar plano de consolidação baseado no relatório de duplicação."""
        plan = ConsolidationPlan()
        
        # Configurar diretório de backup
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plan.backup_directory = str(self.backup_dir / f"backup_{timestamp}")
        
        # Processar duplicatas exatas (prioridade máxima)
        for group in duplication_report.duplication_groups:
            if group.group_type == "exact_duplicate":
                best_doc = group.get_best_document()
                source_files = [doc.path for doc in group.documents if doc.path != best_doc.path]
                
                if source_files:
                    plan.add_operation(
                        operation_type="merge_exact",
                        source_files=source_files,
                        target_file=best_doc.path,
                        reason=f"Duplicatas exatas - manter arquivo com maior qualidade ({best_doc.quality_score:.1f})",
                        risk="low"
                    )
        
        # Processar candidatos de consolidação (≥85% similaridade)
        for group in duplication_report.consolidation_candidates:
            if group.group_type == "similarity_cluster":
                best_doc = group.get_best_document()
                source_files = [doc.path for doc in group.documents if doc.path != best_doc.path]
                
                # Calcular similaridade máxima
                max_similarity = max(group.similarity_matrix.values()) if group.similarity_matrix else 0
                
                if source_files and max_similarity >= 0.85:
                    risk = "low" if max_similarity >= 0.95 else "medium"
                    plan.add_operation(
                        operation_type="merge_similar",
                        source_files=source_files,
                        target_file=best_doc.path,
                        reason=f"Alta similaridade ({max_similarity:.1%}) - consolidação recomendada",
                        risk=risk
                    )
        
        # Calcular estimativas
        plan.estimated_space_saved = self._estimate_space_savings(plan)
        plan.risk_level = self._assess_overall_risk(plan)
        
        return plan
    
    def execute_consolidation(self, plan: ConsolidationPlan, 
                            dry_run: bool = False) -> List[ConsolidationResult]:
        """Executar plano de consolidação."""
        self.dry_run = dry_run
        results = []
        
        if not dry_run:
            # Criar diretório de backup
            backup_path = Path(plan.backup_directory)
            backup_path.mkdir(parents=True, exist_ok=True)
        
        for operation in plan.operations:
            try:
                result = self._execute_operation(operation, plan.backup_directory)
                results.append(result)
                
                if not result.success:
                    print(f"❌ Falha na operação: {result.error_message}")
                else:
                    print(f"✅ Consolidação concluída: {result.target_file}")
                    
            except Exception as e:
                error_result = ConsolidationResult(
                    source_files=operation['source_files'],
                    target_file=operation['target_file'],
                    backup_files=[],
                    merged_content="",
                    preserved_sections=[],
                    removed_duplicates=0,
                    success=False,
                    error_message=str(e)
                )
                results.append(error_result)
                print(f"❌ Erro na consolidação: {e}")
        
        return results
    
    def _execute_operation(self, operation: Dict, backup_dir: str) -> ConsolidationResult:
        """Executar uma operação de consolidação."""
        op_type = operation['type']
        source_files = operation['source_files']
        target_file = operation['target_file']
        
        if op_type == "merge_exact":
            return self._merge_exact_duplicates(source_files, target_file, backup_dir)
        elif op_type == "merge_similar":
            return self._merge_similar_documents(source_files, target_file, backup_dir)
        else:
            raise ValueError(f"Tipo de operação desconhecido: {op_type}")
    
    def _merge_exact_duplicates(self, source_files: List[str], target_file: str, 
                              backup_dir: str) -> ConsolidationResult:
        """Consolidar duplicatas exatas (simplesmente remover os duplicados)."""
        backup_files = []
        
        try:
            # Verificar se o arquivo alvo existe
            target_path = self.project_root / target_file
            if not target_path.exists():
                raise FileNotFoundError(f"Arquivo alvo não encontrado: {target_file}")
            
            # Ler conteúdo do arquivo alvo
            with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
                target_content = f.read()
            
            # Processar arquivos fonte
            for source_file in source_files:
                source_path = self.project_root / source_file
                
                if not source_path.exists():
                    print(f"⚠️ Arquivo fonte não encontrado: {source_file}")
                    continue
                
                # Verificar se é realmente duplicata exata
                with open(source_path, 'r', encoding='utf-8', errors='ignore') as f:
                    source_content = f.read()
                
                if source_content.strip() == target_content.strip():
                    if not self.dry_run:
                        # Criar backup
                        backup_file = self._create_backup(source_file, backup_dir)
                        backup_files.append(backup_file)
                        
                        # Remover arquivo duplicado
                        source_path.unlink()
                        print(f"🗑️ Removido duplicado exato: {source_file}")
                    else:
                        print(f"[DRY RUN] Removeria duplicado exato: {source_file}")
                else:
                    print(f"⚠️ Arquivo não é duplicata exata: {source_file}")
            
            return ConsolidationResult(
                source_files=source_files,
                target_file=target_file,
                backup_files=backup_files,
                merged_content=target_content,
                preserved_sections=[],
                removed_duplicates=len(backup_files),
                success=True
            )
            
        except Exception as e:
            return ConsolidationResult(
                source_files=source_files,
                target_file=target_file,
                backup_files=backup_files,
                merged_content="",
                preserved_sections=[],
                removed_duplicates=0,
                success=False,
                error_message=str(e)
            )
    
    def _merge_similar_documents(self, source_files: List[str], target_file: str, 
                               backup_dir: str) -> ConsolidationResult:
        """Consolidar documentos similares preservando conteúdo único."""
        backup_files = []
        preserved_sections = []
        
        try:
            # Ler arquivo alvo
            target_path = self.project_root / target_file
            with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
                target_content = f.read()
            
            merged_content = target_content
            
            # Processar cada arquivo fonte
            for source_file in source_files:
                source_path = self.project_root / source_file
                
                if not source_path.exists():
                    continue
                
                with open(source_path, 'r', encoding='utf-8', errors='ignore') as f:
                    source_content = f.read()
                
                # Extrair seções únicas do arquivo fonte
                unique_sections = self._extract_unique_content(source_content, target_content)
                
                if unique_sections:
                    # Adicionar seções únicas ao conteúdo consolidado
                    merged_content = self._merge_unique_sections(merged_content, unique_sections, source_file)
                    preserved_sections.extend(unique_sections)
                
                if not self.dry_run:
                    # Criar backup
                    backup_file = self._create_backup(source_file, backup_dir)
                    backup_files.append(backup_file)
                    
                    # Remover arquivo fonte
                    source_path.unlink()
                    print(f"🔄 Consolidado: {source_file} → {target_file}")
                else:
                    print(f"[DRY RUN] Consolidaria: {source_file} → {target_file}")
            
            # Salvar conteúdo consolidado
            if not self.dry_run and merged_content != target_content:
                with open(target_path, 'w', encoding='utf-8') as f:
                    f.write(merged_content)
                print(f"📝 Atualizado arquivo alvo com conteúdo único preservado")
            
            return ConsolidationResult(
                source_files=source_files,
                target_file=target_file,
                backup_files=backup_files,
                merged_content=merged_content,
                preserved_sections=preserved_sections,
                removed_duplicates=len(source_files),
                success=True
            )
            
        except Exception as e:
            return ConsolidationResult(
                source_files=source_files,
                target_file=target_file,
                backup_files=backup_files,
                merged_content="",
                preserved_sections=[],
                removed_duplicates=0,
                success=False,
                error_message=str(e)
            )
    
    def _extract_unique_content(self, source_content: str, target_content: str) -> List[str]:
        """Extrair seções únicas do conteúdo fonte que não existem no alvo."""
        unique_sections = []
        
        # Dividir em seções por cabeçalhos markdown
        source_sections = self._split_into_sections(source_content)
        target_sections = self._split_into_sections(target_content)
        
        # Criar conjunto de seções do alvo para comparação rápida
        target_section_hashes = set()
        for section in target_sections:
            section_hash = hashlib.md5(section.strip().encode()).hexdigest()
            target_section_hashes.add(section_hash)
        
        # Encontrar seções únicas na fonte
        for section in source_sections:
            section_hash = hashlib.md5(section.strip().encode()).hexdigest()
            
            if section_hash not in target_section_hashes and len(section.strip()) > 50:
                # Verificar se não é apenas diferença de formatação
                if not self._is_formatting_difference(section, target_sections):
                    unique_sections.append(section.strip())
        
        return unique_sections
    
    def _split_into_sections(self, content: str) -> List[str]:
        """Dividir conteúdo em seções baseadas em cabeçalhos markdown."""
        # Dividir por cabeçalhos (# ## ### etc.)
        sections = re.split(r'\n(?=#{1,6}\s)', content)
        
        # Se não há cabeçalhos, dividir por parágrafos
        if len(sections) == 1:
            sections = content.split('\n\n')
        
        return [section for section in sections if section.strip()]
    
    def _is_formatting_difference(self, section: str, target_sections: List[str]) -> bool:
        """Verificar se a seção é apenas uma diferença de formatação."""
        # Normalizar seção removendo formatação
        normalized_section = re.sub(r'[*_`#\-\s]+', ' ', section.lower()).strip()
        
        for target_section in target_sections:
            normalized_target = re.sub(r'[*_`#\-\s]+', ' ', target_section.lower()).strip()
            
            # Se o conteúdo normalizado é muito similar, é apenas formatação
            if len(normalized_section) > 0 and len(normalized_target) > 0:
                similarity = len(set(normalized_section.split()) & set(normalized_target.split())) / len(set(normalized_section.split()) | set(normalized_target.split()))
                if similarity > 0.8:
                    return True
        
        return False
    
    def _merge_unique_sections(self, target_content: str, unique_sections: List[str], 
                             source_file: str) -> str:
        """Adicionar seções únicas ao conteúdo alvo."""
        if not unique_sections:
            return target_content
        
        # Adicionar seção de conteúdo preservado
        preserved_header = f"\n\n## Conteúdo Preservado de {Path(source_file).name}\n\n"
        preserved_content = "\n\n".join(unique_sections)
        
        return target_content + preserved_header + preserved_content
    
    def _create_backup(self, file_path: str, backup_dir: str) -> str:
        """Criar backup de um arquivo."""
        source_path = self.project_root / file_path
        backup_path = Path(backup_dir) / file_path
        
        # Criar diretórios necessários
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copiar arquivo
        shutil.copy2(source_path, backup_path)
        
        return str(backup_path)
    
    def _estimate_space_savings(self, plan: ConsolidationPlan) -> int:
        """Estimar economia de espaço em bytes."""
        total_savings = 0
        
        for operation in plan.operations:
            for source_file in operation['source_files']:
                source_path = self.project_root / source_file
                if source_path.exists():
                    total_savings += source_path.stat().st_size
        
        return total_savings
    
    def _assess_overall_risk(self, plan: ConsolidationPlan) -> str:
        """Avaliar risco geral do plano."""
        risk_counts = {"low": 0, "medium": 0, "high": 0}
        
        for operation in plan.operations:
            risk = operation.get('risk', 'low')
            risk_counts[risk] += 1
        
        if risk_counts['high'] > 0:
            return "high"
        elif risk_counts['medium'] > risk_counts['low']:
            return "medium"
        else:
            return "low"
    
    def validate_consolidation(self, results: List[ConsolidationResult]) -> Dict:
        """Validar integridade pós-consolidação."""
        validation_report = {
            'total_operations': len(results),
            'successful_operations': sum(1 for r in results if r.success),
            'failed_operations': sum(1 for r in results if not r.success),
            'total_files_removed': sum(r.removed_duplicates for r in results if r.success),
            'total_backups_created': sum(len(r.backup_files) for r in results if r.success),
            'integrity_checks': [],
            'overall_success': True
        }
        
        # Coletar todos os arquivos que foram removidos durante a consolidação
        removed_files = set()
        for result in results:
            if result.success:
                removed_files.update(result.source_files)
        
        # Verificar integridade dos arquivos alvo que ainda devem existir
        for result in results:
            if result.success and result.target_file:
                # Pular validação se o arquivo alvo foi removido em outra operação
                if result.target_file in removed_files:
                    validation_report['integrity_checks'].append({
                        'file': result.target_file,
                        'status': 'consolidated',
                        'note': 'Target file was consolidated into another file'
                    })
                    continue
                
                target_path = self.project_root / result.target_file
                
                if target_path.exists():
                    # Verificar se o arquivo não está corrompido
                    try:
                        with open(target_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        # Verificar se o conteúdo não está vazio (indicaria corrupção)
                        if len(content.strip()) > 0:
                            validation_report['integrity_checks'].append({
                                'file': result.target_file,
                                'status': 'valid',
                                'size': len(content)
                            })
                        else:
                            validation_report['integrity_checks'].append({
                                'file': result.target_file,
                                'status': 'empty',
                                'error': 'File is empty after consolidation'
                            })
                            validation_report['overall_success'] = False
                    except Exception as e:
                        validation_report['integrity_checks'].append({
                            'file': result.target_file,
                            'status': 'corrupted',
                            'error': str(e)
                        })
                        validation_report['overall_success'] = False
                else:
                    validation_report['integrity_checks'].append({
                        'file': result.target_file,
                        'status': 'missing'
                    })
                    validation_report['overall_success'] = False
        
        return validation_report
    
    def rollback_consolidation(self, backup_dir: str) -> bool:
        """Reverter consolidação usando backups."""
        try:
            backup_path = Path(backup_dir)
            
            if not backup_path.exists():
                print(f"❌ Diretório de backup não encontrado: {backup_dir}")
                return False
            
            # Restaurar todos os arquivos do backup
            restored_count = 0
            for backup_file in backup_path.rglob('*'):
                if backup_file.is_file():
                    # Calcular caminho relativo
                    relative_path = backup_file.relative_to(backup_path)
                    target_path = self.project_root / relative_path
                    
                    # Criar diretórios necessários
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Restaurar arquivo
                    shutil.copy2(backup_file, target_path)
                    restored_count += 1
                    print(f"🔄 Restaurado: {relative_path}")
            
            print(f"✅ Rollback concluído: {restored_count} arquivos restaurados")
            return True
            
        except Exception as e:
            print(f"❌ Erro no rollback: {e}")
            return False