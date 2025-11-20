from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..services.terminal import terminal_manager
import uuid
import json

router = APIRouter(prefix="/api/terminal", tags=["Terminal"])

@router.websocket("/ws")
async def terminal_websocket(websocket: WebSocket):
    await websocket.accept()
    terminal_id = str(uuid.uuid4())
    
    try:
        # Initialize terminal
        await terminal_manager.create_terminal(terminal_id)
        
        # Start reading task
        import asyncio
        read_task = asyncio.create_task(
            terminal_manager.read_from_terminal(terminal_id, websocket)
        )
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message['type'] == 'input':
                terminal_manager.write_to_terminal(terminal_id, message['data'])
            elif message['type'] == 'resize':
                terminal_manager.resize_terminal(
                    terminal_id, 
                    message['rows'], 
                    message['cols']
                )
                
    except WebSocketDisconnect:
        terminal_manager.close_terminal(terminal_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()
