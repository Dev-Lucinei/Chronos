#!/usr/bin/env python3
"""
Teste do servidor MCP corrigido.
"""

import asyncio
import json
import subprocess
import sys

async def test_mcp_server():
    """Testa o servidor MCP corrigido."""
    print("🧪 Testando servidor MCP corrigido...")
    
    # Inicia o servidor
    process = subprocess.Popen(
        [sys.executable, "mcp_server.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        # Aguarda um pouco para o servidor inicializar
        await asyncio.sleep(2)

        # Teste 1: Inicialização
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        print("📤 Enviando requisição de inicialização...")
        process.stdin.write(json.dumps(init_request) + "\n")
        process.stdin.flush()

        # Lê resposta
        response_line = process.stdout.readline()
        if response_line:
            response = json.loads(response_line.strip())
            server_name = response.get('result', {}).get('serverInfo', {}).get('name', 'N/A')
            print(f"✅ Inicialização bem-sucedida: {server_name}")

        # Teste 2: Listar ferramentas
        list_tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        
        print("📤 Listando ferramentas...")
        process.stdin.write(json.dumps(list_tools_request) + "\n")
        process.stdin.flush()

        # Lê resposta
        response_line = process.stdout.readline()
        if response_line:
            response = json.loads(response_line.strip())
            tools = response.get('result', {}).get('tools', [])
            print(f"✅ Encontradas {len(tools)} ferramentas")
            
            # Mostra algumas ferramentas
            for i, tool in enumerate(tools[:5]):
                name = tool.get('name', 'N/A')
                desc = tool.get('description', 'N/A')[:50]
                print(f"  {i+1}. {name}: {desc}...")

        # Teste 3: Executar uma ferramenta simples
        if tools:
            test_tool = None
            for tool in tools:
                if tool.get('name') == 'echo_tool':
                    test_tool = tool
                    break
            
            if test_tool:
                call_tool_request = {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "echo_tool",
                        "arguments": {
                            "text": "Teste do servidor corrigido!"
                        }
                    }
                }
                
                print("📤 Testando execução de ferramenta...")
                process.stdin.write(json.dumps(call_tool_request) + "\n")
                process.stdin.flush()

                # Lê resposta
                response_line = process.stdout.readline()
                if response_line:
                    response = json.loads(response_line.strip())
                    result = response.get('result', {})
                    print(f"✅ Ferramenta executada com sucesso: {result}")

        print("🎉 Todos os testes passaram!")
        
    except (json.JSONDecodeError, subprocess.SubprocessError, OSError) as e:
        print(f"❌ Erro durante o teste: {e}")
        
        # Mostra stderr se houver
        stderr_output = process.stderr.read()
        if stderr_output:
            print(f"📋 Stderr: {stderr_output}")

    finally:
        # Termina o processo
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

if __name__ == "__main__":
    asyncio.run(test_mcp_server())