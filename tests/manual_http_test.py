#!/usr/bin/env python3
"""
Teste manual HTTP para o servidor MCP - Task 8.2

Este script testa manualmente os endpoints HTTP do servidor MCP
fazendo requisições reais para um servidor em execução.
"""

import sys
import time

import requests

def test_server_endpoints(base_url="http://localhost:8000"):
    """
    Testa os endpoints do servidor MCP manualmente.

    Args:
        base_url: URL base do servidor MCP
    """
    print(f"🧪 Testando servidor MCP em {base_url}")
    print("=" * 50)
    
    # Teste 1: Health Check
    print("1. 🏥 Testando Health Check")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"   ✅ Status: {health_data.get('status')}")
            print(f"   📊 Ferramentas descobertas: {health_data.get('tools_discovered')}")
            print(f"   🔧 Versão do servidor: {health_data.get('server_version')}")
        else:
            print(f"   ❌ Erro: {response.status_code}")
            return False
    except (requests.RequestException, ConnectionError, TimeoutError) as e:
        print(f"   ❌ Erro de conexão: {e}")
        return False
    
    # Teste 2: Listar Ferramentas
    print("\n2. 📋 Testando Listagem de Ferramentas")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        if response.status_code == 200:
            tools = response.json()
            print(f"   ✅ {len(tools)} ferramentas encontradas")
            
            # Mostra algumas ferramentas
            for tool in tools[:5]:
                print(f"   - {tool['name']}: {tool['description'][:60]}...")
            
            if len(tools) > 5:
                print(f"   ... e mais {len(tools) - 5} ferramentas")
                
        else:
            print(f"   ❌ Erro: {response.status_code}")
            return False
    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"   ❌ Erro: {e}")
        return False
    
    # Teste 3: Executar Ferramenta Real (list_checkpoints)
    print("\n3. 🔧 Testando Execução de Ferramenta Real")
    try:
        test_payload = {
            "args": {}  # list_checkpoints não precisa de argumentos
        }
        
        response = requests.post(f"{base_url}/tools/list_checkpoints", 
                               json=test_payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Resultado: {result}")
        else:
            print(f"   ❌ Erro: {response.status_code} - {response.text}")
            return False
    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"   ❌ Erro: {e}")
        return False
    
    # Teste 4: Testar Ferramenta Inexistente
    print("\n4. 🚫 Testando Ferramenta Inexistente")
    try:
        response = requests.post(f"{base_url}/tools/nonexistent_tool", 
                               json={"args": {}}, timeout=5)
        
        if response.status_code == 404:
            print("   ✅ Erro 404 retornado corretamente")
        else:
            print(f"   ❌ Status inesperado: {response.status_code}")
            return False
    except (requests.RequestException, ValueError) as e:
        print(f"   ❌ Erro: {e}")
        return False
    
    # Teste 5: Testar Parâmetros Inválidos
    print("\n5. ⚠️  Testando Parâmetros Inválidos")
    try:
        invalid_payload = {
            "args": {
                "wrong_param": "test"  # Parâmetro que não existe
            }
        }
        
        response = requests.post(f"{base_url}/tools/list_checkpoints", 
                               json=invalid_payload, timeout=5)
        
        if response.status_code in [400, 422]:
            print(f"   ✅ Erro de validação retornado: {response.status_code}")
        elif response.status_code == 200:
            print(f"   ✅ Ferramenta ignorou parâmetros extras: {response.status_code}")
        else:
            print(f"   ❌ Status inesperado: {response.status_code}")
            return False
    except (requests.RequestException, ValueError) as e:
        print(f"   ❌ Erro: {e}")
        return False
    
    # Teste 6: Testar Múltiplas Ferramentas
    print("\n6. 🔄 Testando Múltiplas Ferramentas")
    try:
        # Primeiro pega a lista de ferramentas
        tools_response = requests.get(f"{base_url}/", timeout=10)
        if tools_response.status_code != 200:
            print("   ❌ Não foi possível obter lista de ferramentas")
            return False
        
        tools = tools_response.json()
        tested_tools = 0
        successful_tools = 0
        
        # Testa ferramentas simples conhecidas
        simple_tools = ['list_checkpoints', 'ensure_dir_exists', 'check_dependencies']
        available_simple_tools = [tool for tool in tools if tool['name'] in simple_tools]
        
        # Testa até 3 ferramentas simples
        for tool in available_simple_tools[:3]:
            tool_name = tool['name']
            tested_tools += 1
            
            # Usa argumentos vazios para ferramentas simples
            args = {}
            
            try:
                response = requests.post(f"{base_url}/tools/{tool_name}", 
                                       json={"args": args}, timeout=10)
                
                if response.status_code == 200:
                    successful_tools += 1
                    print(f"   ✅ {tool_name} executada com sucesso")
                elif response.status_code in [400, 422]:
                    print(f"   ⚠️  {tool_name} - erro de validação (esperado)")
                else:
                    print(f"   ❌ {tool_name} - erro: {response.status_code}")
                    
            except (requests.RequestException, ValueError) as e:
                print(f"   ❌ {tool_name} - erro de conexão: {e}")
        
        # Se não encontrou ferramentas simples, testa as primeiras 3
        if not available_simple_tools:
            for tool in tools[:3]:
                tool_name = tool['name']
                tested_tools += 1
                
                try:
                    response = requests.post(f"{base_url}/tools/{tool_name}", 
                                           json={"args": {}}, timeout=10)
                    
                    if response.status_code == 200:
                        successful_tools += 1
                        print(f"   ✅ {tool_name} executada com sucesso")
                    else:
                        print(f"   ⚠️  {tool_name} - status: {response.status_code}")
                        
                except (requests.RequestException, ValueError) as e:
                    print(f"   ❌ {tool_name} - erro de conexão: {e}")

        print(f"   📊 Testadas: {tested_tools}, Sucessos: {successful_tools}")

    except (requests.RequestException, ValueError, KeyError) as e:
        print(f"   ❌ Erro geral: {e}")
        return False
    
    # Teste 7: Teste de Performance Simples
    print("\n7. ⚡ Teste de Performance Simples")
    try:
        num_requests = 10
        start_time = time.time()
        successful_requests = 0
        
        for i in range(num_requests):
            response = requests.post(f"{base_url}/tools/list_checkpoints", 
                                   json={"args": {}}, 
                                   timeout=5)
            if response.status_code == 200:
                successful_requests += 1
        
        total_time = time.time() - start_time
        avg_time = total_time / num_requests
        
        print(f"   📊 {successful_requests}/{num_requests} requisições bem-sucedidas")
        print(f"   ⏱️  Tempo total: {total_time:.2f}s")
        print(f"   📈 Tempo médio por requisição: {avg_time:.3f}s")
        
        if successful_requests >= num_requests * 0.9:  # 90% de sucesso
            print("   ✅ Performance adequada")
        else:
            print("   ⚠️  Performance abaixo do esperado")
            
    except (requests.RequestException, ValueError) as e:
        print(f"   ❌ Erro no teste de performance: {e}")
        return False
    
    print("\n🎉 Todos os testes manuais concluídos com sucesso!")
    return True

def check_server_availability(base_url="http://localhost:8000"):
    """
    Verifica se o servidor está disponível.
    
    Args:
        base_url: URL base do servidor
        
    Returns:
        True se o servidor estiver disponível
    """
    try:
        response = requests.get(f"{base_url}/health", timeout=3)
        return response.status_code == 200
    except requests.RequestException:
        return False

def main():
    """Função principal do teste manual."""
    base_url = "http://localhost:8000"
    
    print("🔍 Verificando disponibilidade do servidor...")
    
    if not check_server_availability(base_url):
        print(f"❌ Servidor não está disponível em {base_url}")
        print("\n💡 Para iniciar o servidor, execute:")
        print("   python start_mcp_server.py")
        print("   ou")
        print("   uvicorn mcp_server.main:app --host localhost --port 8000")
        sys.exit(1)
    
    print(f"✅ Servidor disponível em {base_url}")
    
    # Executa os testes
    success = test_server_endpoints(base_url)
    
    if success:
        print("\n✅ TODOS OS TESTES MANUAIS PASSARAM!")
        sys.exit(0)
    else:
        print("\n❌ ALGUNS TESTES FALHARAM!")
        sys.exit(1)

if __name__ == "__main__":
    main()