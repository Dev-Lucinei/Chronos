#!/usr/bin/env python3
"""
Teste de validação da implementação.
"""

import sys
sys.path.insert(0, 'src')

from agent_tools.methodology import validate_implementation

def test_validation():
    """Testa a validação de implementação."""
    
    print('✅ VALIDANDO IMPLEMENTAÇÃO...')
    print('='*35)
    
    # Código seguro para validação
    safe_code = '''
from pathlib import Path
from datetime import datetime
import json

class SafeProjectAnalyzer:
    """Analisador seguro do projeto."""
    
    def __init__(self):
        self.project_data = {
            "tools_implemented": 14,
            "documentation_files": 15,
            "python_files": 45,
            "test_files": 12
        }
    
    def calculate_health_score(self):
        """Calcula score de saúde baseado em dados conhecidos."""
        score = 0
        
        # Pontos por ferramentas (máximo 50 pontos)
        if self.project_data["tools_implemented"] >= 14:
            score += 50
        elif self.project_data["tools_implemented"] >= 10:
            score += 35
        else:
            score += 20
        
        # Pontos por documentação (máximo 25 pontos)
        if self.project_data["documentation_files"] >= 15:
            score += 25
        elif self.project_data["documentation_files"] >= 10:
            score += 20
        else:
            score += 10
        
        # Pontos por código (máximo 25 pontos)
        if self.project_data["python_files"] >= 40:
            score += 25
        elif self.project_data["python_files"] >= 20:
            score += 20
        else:
            score += 10
        
        return min(score, 100)
    
    def generate_recommendations(self):
        """Gera recomendações baseadas nos dados."""
        recommendations = []
        
        if self.project_data["tools_implemented"] < 14:
            recommendations.append("Implementar ferramentas restantes")
        
        if self.project_data["test_files"] < 15:
            recommendations.append("Adicionar mais testes unitários")
        
        if self.project_data["documentation_files"] < 20:
            recommendations.append("Expandir documentação")
        
        if not recommendations:
            recommendations.append("Projeto em excelente estado!")
        
        return recommendations
    
    def generate_report(self):
        """Gera relatório completo."""
        health_score = self.calculate_health_score()
        recommendations = self.generate_recommendations()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "health_score": health_score,
            "project_data": self.project_data,
            "recommendations": recommendations,
            "status": "Excellent" if health_score >= 90 else "Good" if health_score >= 70 else "Needs Improvement"
        }
        
        return report

# Executar análise
analyzer = SafeProjectAnalyzer()
report = analyzer.generate_report()

print("🔍 RELATÓRIO DE ANÁLISE SEGURA")
print("="*40)
print(f"📅 Timestamp: {report['timestamp']}")
print(f"📊 Health Score: {report['health_score']}/100")
print(f"🎯 Status: {report['status']}")
print()
print("📋 Dados do Projeto:")
for key, value in report['project_data'].items():
    print(f"  {key}: {value}")
print()
print("💡 Recomendações:")
for rec in report['recommendations']:
    print(f"  - {rec}")
'''
    
    task_description = 'Implementar analisador de projeto com cálculo de health score'
    
    try:
        validation_result = validate_implementation(
            task_description=task_description,
            implementation_code=safe_code
        )
        
        print('✅ Validação concluída!')
        print(f'🎯 Passou: {validation_result.passed}')
        print(f'📊 Score: {validation_result.overall_score:.2f}')
        print(f'📋 Critérios atendidos: {sum(1 for r in validation_result.individual_results if r.passed)}/{len(validation_result.individual_results)}')
        print()
        print('📝 Detalhes da validação:')
        for result in validation_result.individual_results[:5]:  # Mostrar apenas os primeiros 5
            status = '✅' if result.passed else '❌'
            print(f'  {status} {result.criteria_name}: {result.score:.2f}')
            message = result.message[:100] + '...' if len(result.message) > 100 else result.message
            print(f'     {message}')
        
        if validation_result.recommendations:
            print()
            print('💡 Recomendações:')
            for rec in validation_result.recommendations[:3]:  # Mostrar apenas as primeiras 3
                print(f'  - {rec}')
        
        return validation_result.passed
        
    except Exception as e:
        print('❌ Erro:', str(e))
        return False

if __name__ == "__main__":
    test_validation()