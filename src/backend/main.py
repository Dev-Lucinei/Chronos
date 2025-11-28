import os
import logging
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

# Configuração de Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Agent Tools IDE Backend", version="2.0.0")

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, restringir para a origem do frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas da API
from .api import filesystem, tools, terminal, search, mcp, performance_routes

app.include_router(filesystem.router)
app.include_router(tools.router)
app.include_router(terminal.router)
app.include_router(search.router)
app.include_router(mcp.router)
app.include_router(performance_routes.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "Agent Tools IDE"}


# WebSocket Endpoint (Exemplo inicial)
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Message received: {data}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")


# Servir Frontend (Arquivos Estáticos)
# Assume que o build do React está em ../agent_tools/gui/frontend/dist
# Ajuste o caminho conforme a estrutura final do monorepo
frontend_path = Path(__file__).parent.parent / "agent_tools" / "gui" / "frontend" / "dist"

if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
else:
    logger.warning(
        f"Frontend build not found at {frontend_path}. Run 'npm run build' in frontend directory."
    )

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
