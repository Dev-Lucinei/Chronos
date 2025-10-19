"""
Ferramenta de planejamento de projetos.
"""

from datetime import datetime, timedelta
from pathlib import Path

def create_project_plan(task_description: str, project_path: str = ".", duration_weeks: int = 8) -> str:
    """
    Cria um plano detalhado para um projeto de software.
    
    Args:
        task_description: Descrição da tarefa ou projeto
        project_path: Caminho do projeto
        duration_weeks: Duração estimada em semanas
        
    Returns:
        Plano de projeto estruturado
    """
    try:
        if not task_description.strip():
            return "❌ Erro: Descrição da tarefa é obrigatória"
        
        # Calcula datas do projeto
        start_date = datetime.now()
        end_date = start_date + timedelta(weeks=duration_weeks)
        
        # Gera plano estruturado
        return _generate_project_plan(task_description, project_path, duration_weeks, start_date, end_date)
        
    except Exception as e:
        return f"❌ Erro ao criar plano: {str(e)}"

def estimate_project_effort(features: str, complexity: str = "medium") -> str:
    """
    Estima esforço necessário para um projeto baseado nas funcionalidades.
    
    Args:
        features: Lista de funcionalidades do projeto
        complexity: Nível de complexidade (low, medium, high)
        
    Returns:
        Estimativa de esforço detalhada
    """
    try:
        # Mapeia complexidade para multiplicadores
        complexity_multipliers = {
            "low": 1.0,
            "medium": 1.5,
            "high": 2.0
        }
        
        multiplier = complexity_multipliers.get(complexity.lower(), 1.5)
        
        # Estima baseado no número de funcionalidades
        feature_count = len([f for f in features.split('\n') if f.strip()])
        base_weeks = max(2, feature_count * 0.5)  # Mínimo 2 semanas
        estimated_weeks = int(base_weeks * multiplier)
        
        return f"""📊 Estimativa de Esforço do Projeto

🎯 **Funcionalidades Analisadas**: {feature_count}
🔧 **Complexidade**: {complexity.title()}
⏱️ **Estimativa**: {estimated_weeks} semanas

### 📋 Breakdown da Estimativa:

#### **Fases do Projeto**:
- **Planejamento e Design**: {max(1, estimated_weeks // 4)} semanas
- **Desenvolvimento**: {max(2, estimated_weeks // 2)} semanas  
- **Testes e Validação**: {max(1, estimated_weeks // 4)} semanas
- **Deploy e Documentação**: 1 semana

#### **Recursos Necessários**:
- **Desenvolvedor(es)**: 1-2 pessoas
- **Designer**: 0.5 pessoa (se necessário)
- **QA/Tester**: 0.5 pessoa
- **DevOps**: 0.25 pessoa

#### **Fatores de Risco**:
- Mudanças de requisitos: +20% tempo
- Integrações complexas: +30% tempo
- Equipe inexperiente: +40% tempo
- Tecnologia nova: +25% tempo

### ✅ Recomendações:
- Adicionar buffer de 20-30% para imprevistos
- Dividir em sprints de 1-2 semanas
- Fazer revisões semanais de progresso
- Manter comunicação constante com stakeholders

Estimativa gerada com base em {feature_count} funcionalidades e complexidade {complexity}."""
        
    except Exception as e:
        return f"❌ Erro na estimativa: {str(e)}"

def _generate_project_plan(task_description: str, project_path: str, duration_weeks: int, start_date: datetime, end_date: datetime) -> str:
    """Gera plano de projeto detalhado."""
    
    # Calcula marcos do projeto
    milestones = _calculate_milestones(start_date, duration_weeks)
    
    plan = f"""🎯 Plano de Projeto Detalhado

## 📋 Informações Gerais
- **Projeto**: {task_description}
- **Diretório**: {Path(project_path).absolute()}
- **Duração**: {duration_weeks} semanas
- **Início**: {start_date.strftime('%d/%m/%Y')}
- **Término**: {end_date.strftime('%d/%m/%Y')}

## 🚀 Fases do Projeto

### Fase 1: 📊 Descoberta e Planejamento ({milestones['planning']['start']} - {milestones['planning']['end']})
**Objetivos**: Definir escopo, requisitos e arquitetura

#### Atividades:
- [ ] Levantamento detalhado de requisitos
- [ ] Análise de stakeholders e usuários
- [ ] Pesquisa de tecnologias e ferramentas
- [ ] Definição de arquitetura técnica
- [ ] Criação de wireframes e protótipos
- [ ] Estimativas de esforço refinadas
- [ ] Definição de critérios de aceite
- [ ] Análise de riscos e mitigações

#### Entregáveis:
- Documento de requisitos
- Arquitetura técnica
- Protótipos de interface
- Plano de projeto detalhado

### Fase 2: 🏗️ Design e Preparação ({milestones['design']['start']} - {milestones['design']['end']})
**Objetivos**: Criar design detalhado e preparar ambiente

#### Atividades:
- [ ] Design de UX/UI detalhado
- [ ] Modelagem de banco de dados
- [ ] Definição de APIs e contratos
- [ ] Setup do ambiente de desenvolvimento
- [ ] Configuração de CI/CD pipeline
- [ ] Definição de padrões de código
- [ ] Criação de templates e boilerplate
- [ ] Planejamento de testes

#### Entregáveis:
- Design system completo
- Modelo de dados
- Documentação de APIs
- Ambiente de desenvolvimento

### Fase 3: 💻 Desenvolvimento Core ({milestones['development']['start']} - {milestones['development']['end']})
**Objetivos**: Implementar funcionalidades principais

#### Atividades:
- [ ] Implementação de autenticação/autorização
- [ ] Desenvolvimento de APIs backend
- [ ] Criação de interfaces de usuário
- [ ] Integração com banco de dados
- [ ] Implementação de lógica de negócio
- [ ] Testes unitários e integração
- [ ] Code reviews contínuos
- [ ] Documentação de código

#### Entregáveis:
- MVP funcional
- Testes automatizados
- Documentação técnica
- APIs implementadas

### Fase 4: 🧪 Testes e Validação ({milestones['testing']['start']} - {milestones['testing']['end']})
**Objetivos**: Garantir qualidade e performance

#### Atividades:
- [ ] Testes de sistema completos
- [ ] Testes de performance e carga
- [ ] Testes de segurança
- [ ] Testes de usabilidade
- [ ] Correção de bugs identificados
- [ ] Otimizações de performance
- [ ] Validação com usuários finais
- [ ] Preparação para produção

#### Entregáveis:
- Sistema testado e validado
- Relatórios de teste
- Correções implementadas
- Documentação atualizada

### Fase 5: 🚀 Deploy e Lançamento ({milestones['deployment']['start']} - {milestones['deployment']['end']})
**Objetivos**: Colocar sistema em produção

#### Atividades:
- [ ] Configuração de ambiente de produção
- [ ] Deploy da aplicação
- [ ] Configuração de monitoramento
- [ ] Testes de smoke em produção
- [ ] Treinamento de usuários
- [ ] Documentação de operação
- [ ] Plano de suporte e manutenção
- [ ] Retrospectiva do projeto

#### Entregáveis:
- Sistema em produção
- Monitoramento ativo
- Usuários treinados
- Documentação completa

## 📊 Métricas e KPIs

### Métricas de Desenvolvimento:
- **Velocity da equipe**: Story points por sprint
- **Burn-down**: Progresso vs planejado
- **Cobertura de testes**: Meta >80%
- **Bugs por funcionalidade**: Meta <2 bugs/feature
- **Code review**: 100% do código revisado

### Métricas de Qualidade:
- **Performance**: Tempo de resposta <2s
- **Disponibilidade**: Meta >99.5%
- **Satisfação do usuário**: Meta >4.5/5
- **Tempo de resolução de bugs**: Meta <24h

## 🔄 Processo de Acompanhamento

### Reuniões Regulares:
- **Daily standup**: Diário (15 min)
- **Sprint planning**: Início de cada sprint (2h)
- **Sprint review**: Final de cada sprint (1h)
- **Retrospectiva**: Final de cada sprint (1h)
- **Checkpoint executivo**: Semanal (30 min)

### Ferramentas de Gestão:
- **Kanban board**: Para acompanhamento de tarefas
- **Burndown charts**: Para visualizar progresso
- **Time tracking**: Para métricas de produtividade
- **Code metrics**: Para qualidade de código

---
✅ **Plano de projeto criado com sucesso!**
Adapte as datas e atividades conforme necessário para seu contexto específico.
"""
    
    return plan

def _calculate_milestones(start_date: datetime, duration_weeks: int) -> dict:
    """Calcula marcos do projeto baseado na duração."""
    
    # Distribui as semanas pelas fases
    planning_weeks = max(1, duration_weeks // 4)
    design_weeks = max(1, duration_weeks // 4)
    development_weeks = max(2, duration_weeks // 2)
    testing_weeks = max(1, duration_weeks // 4)
    deployment_weeks = 1
    
    current_date = start_date
    
    milestones = {}
    
    # Fase de planejamento
    milestones['planning'] = {
        'start': current_date.strftime('%d/%m'),
        'end': (current_date + timedelta(weeks=planning_weeks)).strftime('%d/%m')
    }
    current_date += timedelta(weeks=planning_weeks)
    
    # Fase de design
    milestones['design'] = {
        'start': current_date.strftime('%d/%m'),
        'end': (current_date + timedelta(weeks=design_weeks)).strftime('%d/%m')
    }
    current_date += timedelta(weeks=design_weeks)
    
    # Fase de desenvolvimento
    milestones['development'] = {
        'start': current_date.strftime('%d/%m'),
        'end': (current_date + timedelta(weeks=development_weeks)).strftime('%d/%m')
    }
    current_date += timedelta(weeks=development_weeks)
    
    # Fase de testes
    milestones['testing'] = {
        'start': current_date.strftime('%d/%m'),
        'end': (current_date + timedelta(weeks=testing_weeks)).strftime('%d/%m')
    }
    current_date += timedelta(weeks=testing_weeks)
    
    # Fase de deployment
    milestones['deployment'] = {
        'start': current_date.strftime('%d/%m'),
        'end': (current_date + timedelta(weeks=deployment_weeks)).strftime('%d/%m')
    }
    
    return milestones