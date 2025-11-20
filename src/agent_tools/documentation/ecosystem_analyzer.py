"""Analisador completo do ecossistema do projeto."""

import os
from pathlib import Path
from typing import List, Dict, Any
from .duplication_detector import DuplicationDetector
from .semantic_analyzer import SemanticAnalyzer
from .obsolescence_detector import ObsolescenceDetector
from .maintainability_analyzer import MaintainabilityAnalyzer
from .refactoring_advisor import RefactoringAdvisor


class EcosystemAnalyzer:
    """Analisador completo do ecossistema do projeto."""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.duplication_detector = DuplicationDetector()
        self.semantic_analyzer = SemanticAnalyzer()
        self.obsolescence_detector = ObsolescenceDetector()
        self.maintainability_analyzer = MaintainabilityAnalyzer()
        self.refactoring_advisor = RefactoringAdvisor()
        
    def scan_project_files(self) -> Dict[str, List[str]]:
        """Escanear todos os arquivos do projeto por tipo."""
        file_types = {
            'python': [],
            'markdown': [],
            'json': [],
            'yaml': [],
            'text': [],
            'other': []
        }
        
        # Diretórios a ignorar
        ignore_dirs = {
            '.git', '__pycache__', '.pytest_cache', 'node_modules',
            '.venv', 'venv', 'env', '.env', 'build', 'dist',
            '.idea', '.vscode', 'temp', 'tmp'
        }
        
        for root, dirs, files in os.walk(self.project_root):
            # Filtrar diretórios ignorados
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            
            for file in files:
                file_path = Path(root) / file
                relative_path = str(file_path.relative_to(self.project_root))
                
                # Categorizar por extensão
                suffix = file_path.suffix.lower()
                if suffix == '.py':
                    file_types['python'].append(str(file_path))
                elif suffix in ['.md', '.rst']:
                    file_types['markdown'].append(str(file_path))
                elif suffix == '.json':
                    file_types['json'].append(str(file_path))
                elif suffix in ['.yml', '.yaml']:
                    file_types['yaml'].append(str(file_path))
                elif suffix in ['.txt', '.log']:
                    file_types['text'].append(str(file_path))
                else:
                    file_types['other'].append(str(file_path))
        
        return file_types
    
    def run_duplication_analysis(self, files: List[str]) -> Dict[str, Any]:
        """Executar análise completa de duplicação literal."""
        print("Executando análise de duplicação literal...")
        
        # Filtrar apenas arquivos relevantes para análise
        relevant_files = [f for f in files if f.endswith(('.py', '.md', '.txt'))]
        
        if not relevant_files:
            return {'error': 'Nenhum arquivo relevante encontrado'}
        
        # Detectar duplicatas exatas
        exact_duplicates = self.duplication_detector.detect_exact_duplicates(relevant_files)
        
        # Detectar duplicatas fuzzy
        fuzzy_duplicates = self.duplication_detector.detect_fuzzy_duplicates(
            relevant_files, threshold=85.0
        )
        
        # Gerar relatório completo
        report = self.duplication_detector.generate_duplication_report(relevant_files)
        
        # Obter candidatos para consolidação
        consolidation_candidates = self.duplication_detector.get_consolidation_candidates(
            relevant_files, threshold=85.0
        )
        
        return {
            'exact_duplicates': exact_duplicates,
            'fuzzy_duplicates': fuzzy_duplicates,
            'consolidation_candidates': consolidation_candidates,
            'detailed_report': report,
            'files_analyzed': len(relevant_files),
            'duplicate_groups_found': len(exact_duplicates) + len(fuzzy_duplicates)
        }
    
    def run_semantic_analysis(self, files: List[str]) -> Dict[str, Any]:
        """Executar análise de redundância semântica."""
        print("Executando análise de redundância semântica...")
        
        # Filtrar arquivos de documentação e código
        doc_files = [f for f in files if f.endswith(('.md', '.rst', '.txt'))]
        code_files = [f for f in files if f.endswith('.py')]
        
        results = {}
        
        # Analisar documentação
        if doc_files:
            doc_overlaps = self.semantic_analyzer.detect_conceptual_overlap(
                doc_files, threshold=70.0
            )
            doc_recommendations = self.semantic_analyzer.generate_consolidation_recommendations(
                doc_files, threshold=70.0
            )
            
            results['documentation_analysis'] = {
                'conceptual_overlaps': doc_overlaps,
                'consolidation_recommendations': doc_recommendations,
                'files_analyzed': len(doc_files)
            }
        
        # Analisar código
        if code_files:
            # Análise de equivalência funcional
            functional_analysis = []
            for i, file1 in enumerate(code_files):
                for file2 in code_files[i+1:]:
                    try:
                        content1 = Path(file1).read_text(encoding='utf-8')
                        content2 = Path(file2).read_text(encoding='utf-8')
                        
                        equivalence = self.semantic_analyzer.analyze_functional_equivalence(
                            content1, content2
                        )
                        
                        if equivalence > 70.0:
                            functional_analysis.append({
                                'file1': file1,
                                'file2': file2,
                                'equivalence_score': equivalence
                            })
                    except Exception as e:
                        print(f"Erro ao analisar {file1} vs {file2}: {e}")
            
            results['code_analysis'] = {
                'functional_equivalences': functional_analysis,
                'files_analyzed': len(code_files)
            }
        
        # Gerar relatório geral
        all_files = doc_files + code_files
        if all_files:
            semantic_report = self.semantic_analyzer.generate_semantic_redundancy_report(all_files)
            results['overall_report'] = semantic_report
        
        return results
    
    def run_obsolescence_analysis(self, files: List[str]) -> Dict[str, Any]:
        """Executar análise de obsolescência funcional."""
        print("Executando análise de obsolescência funcional...")
        
        # Analisar padrões temporais
        temporal_analysis = self.obsolescence_detector.analyze_temporal_patterns(files)
        
        # Detectar código morto
        dead_code = self.obsolescence_detector.detect_dead_code(files)
        
        # Analisar uso de dependências
        dependency_analysis = self.obsolescence_detector.analyze_dependency_usage(files)
        
        # Gerar relatório de obsolescência
        obsolescence_report = self.obsolescence_detector.generate_obsolescence_report(files)
        
        # Obter recomendações de remoção com alta confiança
        removal_recommendations = self.obsolescence_detector.get_removal_recommendations(
            files, confidence_threshold=90.0
        )
        
        return {
            'temporal_analysis': temporal_analysis,
            'dead_code_analysis': dead_code,
            'dependency_analysis': dependency_analysis,
            'obsolescence_report': obsolescence_report,
            'removal_recommendations': removal_recommendations,
            'files_analyzed': len(files),
            'high_confidence_removals': len(removal_recommendations)
        }
    
    def run_maintainability_analysis(self, files: List[str]) -> Dict[str, Any]:
        """Executar análise de manutenibilidade."""
        print("Executando análise de manutenibilidade...")
        
        # Gerar relatório de manutenibilidade
        maintainability_report = self.maintainability_analyzer.generate_maintainability_report(files)
        
        # Analisar oportunidades de refatoração
        refactoring_opportunities = self.refactoring_advisor.analyze_refactoring_opportunities(files)
        
        # Gerar roadmap de refatoração
        refactoring_roadmap = self.refactoring_advisor.generate_refactoring_roadmap(files)
        
        return {
            'maintainability_report': maintainability_report,
            'refactoring_opportunities': refactoring_opportunities,
            'refactoring_roadmap': refactoring_roadmap,
            'files_analyzed': len(files)
        }
    
    def run_comprehensive_analysis(self) -> Dict[str, Any]:
        """Executar análise completa do ecossistema."""
        print(f"Iniciando análise completa do projeto: {self.project_root}")
        
        # Escanear arquivos do projeto
        file_scan = self.scan_project_files()
        
        # Combinar todos os arquivos relevantes
        all_files = (
            file_scan['python'] + 
            file_scan['markdown'] + 
            file_scan['text']
        )
        
        if not all_files:
            return {'error': 'Nenhum arquivo relevante encontrado no projeto'}
        
        print(f"Encontrados {len(all_files)} arquivos para análise")
        
        # Executar todas as análises
        results = {
            'project_info': {
                'root_path': str(self.project_root),
                'total_files': sum(len(files) for files in file_scan.values()),
                'files_by_type': {k: len(v) for k, v in file_scan.items()},
                'analyzed_files': len(all_files)
            }
        }
        
        try:
            # 1. Análise de duplicação
            results['duplication_analysis'] = self.run_duplication_analysis(all_files)
        except Exception as e:
            results['duplication_analysis'] = {'error': str(e)}
        
        try:
            # 2. Análise semântica
            results['semantic_analysis'] = self.run_semantic_analysis(all_files)
        except Exception as e:
            results['semantic_analysis'] = {'error': str(e)}
        
        try:
            # 3. Análise de obsolescência
            results['obsolescence_analysis'] = self.run_obsolescence_analysis(all_files)
        except Exception as e:
            results['obsolescence_analysis'] = {'error': str(e)}
        
        try:
            # 4. Análise de manutenibilidade
            python_files = file_scan['python']
            if python_files:
                results['maintainability_analysis'] = self.run_maintainability_analysis(python_files)
        except Exception as e:
            results['maintainability_analysis'] = {'error': str(e)}
        
        # Gerar resumo executivo
        results['executive_summary'] = self._generate_executive_summary(results)
        
        print("Análise completa finalizada")
        return results
    
    def _generate_executive_summary(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Gerar resumo executivo da análise."""
        summary = {
            'total_issues_found': 0,
            'critical_issues': [],
            'optimization_potential': {},
            'recommended_actions': [],
            'roi_projections': {}
        }
        
        # Analisar resultados de duplicação
        if 'duplication_analysis' in analysis_results and 'error' not in analysis_results['duplication_analysis']:
            dup_analysis = analysis_results['duplication_analysis']
            duplicate_groups = dup_analysis.get('duplicate_groups_found', 0)
            
            if duplicate_groups > 0:
                summary['total_issues_found'] += duplicate_groups
                summary['critical_issues'].append(f"{duplicate_groups} grupos de duplicação encontrados")
                summary['recommended_actions'].append("Consolidar arquivos duplicados")
        
        # Analisar resultados semânticos
        if 'semantic_analysis' in analysis_results and 'error' not in analysis_results['semantic_analysis']:
            sem_analysis = analysis_results['semantic_analysis']
            
            if 'overall_report' in sem_analysis:
                redundant_groups = len(sem_analysis['overall_report'].get('redundant_groups', []))
                if redundant_groups > 0:
                    summary['total_issues_found'] += redundant_groups
                    summary['critical_issues'].append(f"{redundant_groups} grupos de redundância semântica")
        
        # Analisar resultados de obsolescência
        if 'obsolescence_analysis' in analysis_results and 'error' not in analysis_results['obsolescence_analysis']:
            obs_analysis = analysis_results['obsolescence_analysis']
            removals = obs_analysis.get('high_confidence_removals', 0)
            
            if removals > 0:
                summary['total_issues_found'] += removals
                summary['critical_issues'].append(f"{removals} componentes obsoletos identificados")
                summary['recommended_actions'].append("Remover código obsoleto")
        
        # Analisar manutenibilidade
        if 'maintainability_analysis' in analysis_results and 'error' not in analysis_results['maintainability_analysis']:
            maint_analysis = analysis_results['maintainability_analysis']
            
            if 'refactoring_roadmap' in maint_analysis:
                roadmap = maint_analysis['refactoring_roadmap']
                viable_opportunities = roadmap.get('viable_opportunities', 0)
                
                if viable_opportunities > 0:
                    summary['optimization_potential']['refactoring_opportunities'] = viable_opportunities
                    summary['roi_projections'] = roadmap.get('overall_roi', 0)
        
        # Determinar prioridades
        if summary['total_issues_found'] > 20:
            summary['priority_level'] = 'HIGH'
            summary['recommended_actions'].insert(0, "Iniciar programa de otimização estrutural imediato")
        elif summary['total_issues_found'] > 10:
            summary['priority_level'] = 'MEDIUM'
            summary['recommended_actions'].insert(0, "Planejar otimização estrutural em fases")
        else:
            summary['priority_level'] = 'LOW'
            summary['recommended_actions'].insert(0, "Manter monitoramento contínuo")
        
        return summary
    
    def export_analysis_results(self, results: Dict[str, Any], output_file: str):
        """Exportar resultados da análise para arquivo."""
        import json
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Converter para formato serializável
        serializable_results = self._make_serializable(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        
        print(f"Resultados exportados para: {output_path}")
    
    def _make_serializable(self, obj):
        """Converter objeto para formato serializável JSON."""
        if isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        elif hasattr(obj, '__dict__'):
            return self._make_serializable(obj.__dict__)
        elif isinstance(obj, (str, int, float, bool)) or obj is None:
            return obj
        else:
            return str(obj)