#!/usr/bin/env python3
"""
Exemplo de uso do TemplateApplicator para aplicação automática de templates.

Este script demonstra como usar o sistema de aplicação automática de templates
para padronizar documentação existente.
"""

import os
import sys
from pathlib import Path

# Adicionar o diretório src ao path para importar os módulos
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.template_applicator import TemplateApplicator
from agent_tools.documentation.models import DocumentType


def main():
    """Demonstração do uso do TemplateApplicator."""
    
    print("🔧 Sistema de Aplicação Automática de Templates")
    print("=" * 50)
    
    # Inicializar o aplicador de templates
    applicator = TemplateApplicator(project_root=".")
    
    # 1. Criar configuração de projeto personalizada
    print("\n1. Criando configuração de templates personalizada...")
    config_path = applicator.create_project_template_config()
    print(f"   ✅ Configuração criada em: {config_path}")
    
    # 2. Demonstrar determinação automática de tipo de documento
    print("\n2. Determinação automática de tipos de documento:")
    test_files = [
        "README.md",
        "docs/api/endpoints.md", 
        "docs/user/guide.md",
        "specs/requirements.md",
        "specs/design.md",
        "specs/tasks.md"
    ]
    
    for file_path in test_files:
        doc_type = applicator._determine_document_type(Path(file_path))
        print(f"   📄 {file_path:<25} → {doc_type.value if doc_type else 'Não identificado'}")
    
    # 3. Demonstrar validação de aplicação de template
    print("\n3. Validação de aplicação de templates:")
    
    # Criar um arquivo de exemplo para teste
    test_file = Path("test_readme.md")
    test_content = """# Projeto de Teste

Este é um projeto de exemplo para demonstrar o sistema de templates.

## Instalação

Instruções de instalação aqui.

## Uso

Como usar o projeto.
"""
    
    test_file.write_text(test_content, encoding='utf-8')
    
    # Validar se o template pode ser aplicado
    validation = applicator.validate_template_application(str(test_file), DocumentType.README)
    print(f"   📋 Validação para {test_file}: {'✅ Válido' if validation['valid'] else '❌ Inválido'}")
    
    if validation['errors']:
        for error in validation['errors']:
            print(f"      ❌ Erro: {error}")
    
    if validation['warnings']:
        for warning in validation['warnings']:
            print(f"      ⚠️  Aviso: {warning}")
    
    # 4. Aplicar template preservando conteúdo existente
    print("\n4. Aplicando template com preservação de conteúdo...")
    
    result = applicator.apply_template_to_file(
        str(test_file),
        DocumentType.README,
        preserve_content=True,
        backup=True,
        title="Projeto de Demonstração",
        description="Demonstração do sistema de aplicação automática de templates"
    )
    
    if result['success']:
        print(f"   ✅ Template aplicado com sucesso!")
        print(f"   📁 Backup criado em: {result['backup_path']}")
        print(f"   🔄 Mudanças realizadas: {'Sim' if result['changes_made'] else 'Não'}")
        
        # Mostrar o conteúdo atualizado
        print("\n   📄 Conteúdo atualizado:")
        updated_content = test_file.read_text(encoding='utf-8')
        print("   " + "\n   ".join(updated_content.split('\n')[:10]) + "...")
        
    else:
        print(f"   ❌ Erro ao aplicar template: {result['error']}")
    
    # 5. Demonstrar templates aplicáveis
    print("\n5. Templates aplicáveis para diferentes arquivos:")
    
    sample_files = ["README.md", "api-docs.md", "user-guide.md", "architecture.md"]
    
    for file_name in sample_files:
        applicable = applicator.get_applicable_templates(file_name)
        print(f"   📄 {file_name}:")
        for doc_type, template_name in applicable[:3]:  # Mostrar top 3
            print(f"      • {doc_type.value} ({template_name})")
    
    # 6. Demonstrar aplicação em lote (simulada)
    print("\n6. Simulação de aplicação em lote:")
    
    # Criar alguns arquivos de exemplo
    sample_docs = {
        "docs/api.md": "# API Documentation\n\nAPI endpoints here.",
        "docs/guide.md": "# User Guide\n\nUser instructions here.",
        "specs/requirements.md": "# Requirements\n\nProject requirements here."
    }
    
    # Criar diretórios e arquivos
    for file_path, content in sample_docs.items():
        file_obj = Path(file_path)
        file_obj.parent.mkdir(parents=True, exist_ok=True)
        file_obj.write_text(content, encoding='utf-8')
    
    # Aplicar templates em lote (modo simulação - sem backup para exemplo)
    batch_result = applicator.apply_templates_to_directory(
        "docs",
        preserve_content=True,
        backup=False
    )
    
    print(f"   📊 Arquivos processados: {batch_result['total_files']}")
    print(f"   ✅ Aplicações bem-sucedidas: {batch_result['successful_applications']}")
    
    for result in batch_result['results']:
        status = "✅" if result['success'] else "❌"
        print(f"   {status} {result['file_path']} ({result.get('doc_type', 'N/A')})")
    
    # 7. Limpeza
    print("\n7. Limpeza dos arquivos de exemplo...")
    
    # Remover arquivos de teste
    cleanup_files = [test_file] + [Path(f) for f in sample_docs.keys()]
    cleanup_dirs = [Path("docs"), Path("specs")]
    
    for file_path in cleanup_files:
        if file_path.exists():
            file_path.unlink()
            print(f"   🗑️  Removido: {file_path}")
    
    # Remover backup se existir
    if result.get('backup_path') and Path(result['backup_path']).exists():
        Path(result['backup_path']).unlink()
        print(f"   🗑️  Removido backup: {result['backup_path']}")
    
    for dir_path in cleanup_dirs:
        if dir_path.exists() and not any(dir_path.iterdir()):
            dir_path.rmdir()
            print(f"   🗑️  Removido diretório: {dir_path}")
    
    print("\n🎉 Demonstração concluída!")
    print("\n💡 Próximos passos:")
    print("   • Personalize os templates em .kiro/documentation/templates.json")
    print("   • Configure regras de aplicação específicas do projeto")
    print("   • Execute aplicação em lote na documentação existente")
    print("   • Integre com workflows de CI/CD para padronização automática")


if __name__ == "__main__":
    main()