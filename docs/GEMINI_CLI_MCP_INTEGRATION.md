# Guia de Integração Gemini CLI com Servidor MCP

Documentação da API do serviço.

## Visão Geral

Esta API fornece funcionalidades para...

## Autenticação

### Autenticação por Token

Todos os endpoints requerem autenticação via token Bearer.

## Endpoints

### GET /api/v1/endpoint

**Descrição:** Descrição do endpoint

**Parâmetros:**
- `param1` (string): Descrição do parâmetro

**Resposta:**
```json
{
  "status": "success",
  "data": {}
}
```

## Modelos de Dados

### Modelo Principal

```json
{
  "id": "string",
  "name": "string",
  "created_at": "datetime"
}
```

## Tratamento de Erros

### Formato de Erro Padrão

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Descrição do erro",
    "details": {}
  }
}
```

## Exemplos de Uso

### Exemplo de Requisição

```bash
curl -X GET "https://api.example.com/v1/endpoint" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Limitação de Taxa

- 1000 requisições por hora por token
- Headers de rate limit incluídos na resposta

## Códigos de Status HTTP

- `200` - Sucesso
- `400` - Requisição inválida
- `401` - Não autorizado
- `404` - Recurso não encontrado
- `500` - Erro interno do servidor

## Versionamento

A API utiliza versionamento semântico. Versão atual: v1

---

*Versão da API: 1.0*
*Última atualização: 2025-10-17*
