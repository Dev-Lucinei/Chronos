#!/usr/bin/env python3
"""
Teste da implementação do analisador de projeto usando execução segura.
"""

import sys
sys.path.insert(0, 'src')

from agent_tools.methodology import execute_safely

def test_project_analyzer():
    """Testa o analisador de projeto."""
    
    print('💻 IMPLEMENTANDO ANALISADOR DE PROJETO...')
    print('='*50)
    
    # Código do analisador
    implementation_code = '''
import os
import json
from pathlib import Path
from datetime import datetime

class ProjectAnalyzer:
    """Analisador básico do projeto Agent Tools Toolkit."""
    
    def __init__(self, project_root="."):
        self.project_root = Path(project_root)
        self.analysis_data = {}
    
    def analyze_project_structure(self):
        """Analisa a estrutura do projeto."""
        structure = {
            "total_files": 0,
            "python_files": 0,
            "markdown_files": 0,
            "directories": 0,
            "main_components": []
        }
        
        # Contar arquivos por tipo
        for root, dirs, files in os.walk(self.project_root):
            structure["directories"] += len(dirs)
            
            for file in files:
                structure["total_files"] += 1
                
                if file.endswith(".py"):
                    structure["python_files"] += 1
                elif file.endswith(".md"):
                    structure["markdown_files"] += 1
        
        # Identificar componentes principais
        main_dirs = ["src", "docs", "tests", ".kiro"]
        for dir_name in main_dirs:
            dir_path = self.project_root / dir_name
            if dir_path.exists():
                structure["main_components"].append(dir_name)
        
        return structure
    
    def analyze_tools(self):
        """Analisa as ferramentas implementadas."""
        tools_info = {
            "basic_tools": 0,
            "methodology_tools": 0,
            "total_tools": 0
        }
        
        # Verificar ferramentas básicas
        tools_dir = self.project_root / "src" / "agent_tools" / "tools"
        if tools_dir.exists():
            tools_info["basic_tools"] = len([f for f in tools_dir.glob("*.py") if f.name != "__init__.py"])
        
        # Verificar ferramentas metodológicas
        methodology_dir = self.project_root / "src" / "agent_tools" / "methodology"
        if methodology_dir.exists():
            methodology_files = [f for f in methodology_dir.glob("*.py") if f.name not in ["__init__.py", "README.md"]]
            tools_info["methodology_tools"] = len(methodology_files)
        
        tools_info["total_tools"] = tools_info["basic_tools"] + tools_info["methodology_tools"]
        
        return tools_info
    
    def generate_basic_report(self):
        """Gera relatório básico da análise."""
        structure = self.analyze_project_structure()
        tools = self.analyze_tools()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "project_structure": structure,
            "tools_analysis": tools,
            "summary": {
                "health_score": self._calculate_health_score(structure, tools),
                "recommendations": self._generate_recommendations(structure, tools)
            }
        }
        
        return report
    
    def _calculate_health_score(self, structure, tools):
        """Calcula score de saúde do projeto (0-100)."""
        score = 0
        
        # Pontos por estrutura
        if structure["python_files"] > 20:
            score += 30
        elif structure["python_files"] > 10:
            score += 20
        else:
            score += 10
        
        # Pontos por documentação
        if structure["markdown_files"] > 10:
            score += 25
        elif structure["markdown_files"] > 5:
            score += 15
        else:
            score += 5
        
        # Pontos por ferramentas
        if tools["total_tools"] >= 14:
            score += 45
        elif tools["total_tools"] >= 10:
            score += 35
        else:
            score += 20
        
        return min(score, 100)
    
    def _generate_recommendations(self, structure, tools):
        """Gera recomendações baseadas na análise."""
        recommendations = []
        
        if structure["python_files"] < 20:
            recommendations.append("Considere expandir a base de código Python")
        
        if structure["markdown_files"] < 10:
            recommendations.append("Adicione mais documentação em Markdown")
        
        if tools["total_tools"] < 14:
            recommendations.append("Implemente as ferramentas restantes")
        
        if not recommendations:
            recommendations.append("Projeto em excelente estado!")
        
        return recommendations

# Executar análise
analyzer = ProjectAnalyzer()
report = analyzer.generate_basic_report()

print("🔍 RELATÓRIO DE ANÁLISE DO PROJETO")
print("="*50)
print(f"📅 Timestamp: {report['timestamp']}")
print()
print("📊 ESTRUTURA DO PROJETO:")
for key, value in report['project_structure'].items():
    print(f"  {key}: {value}")
print()
print("🛠️ ANÁLISE DE FERRAMENTAS:")
for key, value in report['tools_analysis'].items():
    print(f"  {key}: {value}")
print()
print("📈 RESUMO:")
print(f"  Health Score: {report['summary']['health_score']}/100")
print("  Recomendações:")
for rec in report['summary']['recommendations']:
    print(f"    - {rec}")
'''
    
    print('🔒 Executando código de análise em ambiente seguro...')
    
    try:
        result = execute_safely(implementation_code)
        
        print('✅ Execução concluída!')
        print(f'⏱️ Tempo: {result.execution_time:.3f}s')
        print(f'🎯 Sucesso: {result.success}')
        print()
        print('📤 SAÍDA DA ANÁLISE:')
        print('-'*50)
        print(result.output)
        
        if result.error:
            print()
            print('⚠️ ERROS:')
            print(result.error)
        
        return result.success
        
    except Exception as e:
        print('❌ Erro:', str(e))
        return False

if __name__ == "__main__":
    test_project_analyzer()