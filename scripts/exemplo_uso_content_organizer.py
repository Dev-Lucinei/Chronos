#!/usr/bin/env python3
"""
Exemplo de uso do ContentOrganizer melhorado para documentos em português.

Este script demonstra como usar o ContentOrganizer para analisar e organizar
documentação existente em um projeto, com suporte aprimorado para português brasileiro.
"""

import json
from pathlib import Path
from src.agent_tools.documentation.organizer import ContentOrganizer
from src.agent_tools.documentation.models import CategoryType, DocumentType


def main():
    """Demonstrar o uso do ContentOrganizer."""
    print("🔍 Exemplo de Uso do ContentOrganizer - Versão Português BR")
    print("=" * 60)
    
    # Inicializar o organizador com o diretório do projeto
    project_root = Path(__file__).parent
    organizer = ContentOrganizer(str(project_root))
    
    print(f"📁 Analisando projeto: {project_root}")
    print()
    
    # 1. Analisar documentação existente
    print("1️⃣ Analisando documentação existente...")
    inventory = organizer.analyze_existing_docs()
    
    print(f"   ✅ Encontrados {inventory.total_files} documentos")
    print(f"   📊 Tamanho total: {inventory.total_size / 1024:.1f} KB")
    print()
    
    # 2. Mostrar estatísticas por categoria
    print("2️⃣ Estatísticas por categoria:")
    categories = [
        (CategoryType.TECHNICAL, "Técnica", inventory.technical_docs),
        (CategoryType.USER, "Usuário", inventory.user_docs),
        (CategoryType.SPECS, "Especificações", inventory.spec_docs),
        (CategoryType.EXECUTIVE, "Executivo", inventory.executive_docs),
        (CategoryType.CONTRIBUTING, "Contribuição", inventory.contributing_docs),
        (CategoryType.MISC, "Diversos", inventory.misc_docs),
    ]
    
    for category, name, docs in categories:
        if docs:
            avg_quality = sum(doc.quality_score for doc in docs) / len(docs)
            print(f"   📂 {name}: {len(docs)} documentos (qualidade média: {avg_quality:.1f})")
    print()
    
    # 3. Mostrar documentos de alta qualidade
    print("3️⃣ Documentos de alta qualidade (>80 pontos):")
    all_docs = inventory.get_all_documents()
    high_quality_docs = [doc for doc in all_docs if doc.quality_score > 80]
    
    for doc in high_quality_docs[:5]:  # Mostrar apenas os 5 primeiros
        print(f"   ⭐ {doc.title} ({doc.quality_score:.1f} pontos)")
        print(f"      📄 {doc.path}")
        print(f"      🏷️  {doc.doc_type.value} | {doc.category.value}")
    print()
    
    # 4. Detectar documentos obsoletos
    print("4️⃣ Detectando conteúdo obsoleto...")
    outdated_docs = organizer.detect_outdated_content(inventory)
    
    if outdated_docs:
        print(f"   ⚠️  Encontrados {len(outdated_docs)} documentos com problemas:")
        for doc in outdated_docs[:3]:  # Mostrar apenas os 3 primeiros
            print(f"      📄 {doc.title}")
            print(f"         Problemas: {', '.join(doc.validation_issues)}")
    else:
        print("   ✅ Nenhum documento obsoleto detectado!")
    print()
    
    # 5. Identificar duplicatas
    print("5️⃣ Identificando duplicatas...")
    duplicates = organizer.identify_duplicates(inventory)
    
    if duplicates:
        print(f"   🔄 Encontrados {len(duplicates)} grupos de documentos duplicados:")
        for i, dup_group in enumerate(duplicates[:2], 1):  # Mostrar apenas os 2 primeiros grupos
            print(f"      Grupo {i}:")
            for doc in dup_group:
                print(f"        - {doc.title} ({doc.path})")
    else:
        print("   ✅ Nenhuma duplicata detectada!")
    print()
    
    # 6. Criar plano de migração
    print("6️⃣ Criando plano de migração...")
    migration_plan = organizer.create_migration_plan(inventory)
    
    print(f"   📋 Plano criado com {migration_plan.get_total_operations()} operações:")
    print(f"      🔄 {len(migration_plan.moves)} movimentos")
    print(f"      🔗 {len(migration_plan.merges)} mesclagens")
    print(f"      ➕ {len(migration_plan.new_files)} novos arquivos")
    print(f"      ⏱️  Tempo estimado: {migration_plan.estimated_time_minutes} minutos")
    print()
    
    # 7. Mostrar estrutura proposta
    print("7️⃣ Nova estrutura de documentação proposta:")
    new_files = migration_plan.new_files
    if new_files:
        print("   📁 docs/")
        structure_shown = set()
        for new_file in new_files:
            path_parts = Path(new_file.path).parts
            if len(path_parts) >= 2:
                category = path_parts[1]
                if category not in structure_shown:
                    print(f"   ├── 📂 {category}/")
                    structure_shown.add(category)
    print()
    
    # 8. Análise de idioma dos documentos
    print("8️⃣ Análise de idioma dos documentos:")
    language_stats = {'pt-br': 0, 'en': 0, 'unknown': 0}
    
    for doc in all_docs[:10]:  # Analisar apenas os 10 primeiros para exemplo
        try:
            doc_path = project_root / doc.path
            if doc_path.exists():
                with open(doc_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                language = organizer.analyze_content_language(content)
                language_stats[language] += 1
        except Exception:
            language_stats['unknown'] += 1
    
    total_analyzed = sum(language_stats.values())
    if total_analyzed > 0:
        for lang, count in language_stats.items():
            percentage = (count / total_analyzed) * 100
            lang_name = {'pt-br': 'Português BR', 'en': 'Inglês', 'unknown': 'Desconhecido'}[lang]
            print(f"   🌐 {lang_name}: {count} documentos ({percentage:.1f}%)")
    print()
    
    # 9. Salvar inventário para análise posterior
    print("9️⃣ Salvando inventário...")
    inventory_file = project_root / "documentacao_inventory.json"
    inventory.save_to_file(str(inventory_file))
    print(f"   💾 Inventário salvo em: {inventory_file}")
    
    # Salvar plano de migração
    plan_file = project_root / "plano_migracao.json"
    migration_plan.save_to_file(str(plan_file))
    print(f"   💾 Plano de migração salvo em: {plan_file}")
    print()
    
    print("✅ Análise concluída!")
    print("📖 Consulte os arquivos JSON gerados para detalhes completos.")
    print()
    print("🚀 Próximos passos:")
    print("   1. Revisar o plano de migração")
    print("   2. Fazer backup da documentação atual")
    print("   3. Executar a migração")
    print("   4. Validar a nova estrutura")


if __name__ == "__main__":
    main()