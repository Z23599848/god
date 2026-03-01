import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path
import os
import sys

# Add project root to path so we can import core
sys.path.append(str(Path(__file__).parent.parent))

from core.agent import HumanAgent
from core.config import get_config

app = FastAPI()

# Mount static files
ui_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=str(ui_dir / "static")), name="static")

@app.get("/")
async def get():
    with open(ui_dir / "index.html") as f:
        return HTMLResponse(content=f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    print("WS: Connection request")
    await websocket.accept()
    print("WS: Connection accepted")
    
    try:
        print("WS: Initializing agent...")
        agent = HumanAgent()
        print("WS: Agent initialized")
    except Exception as e:
        print(f"WS: Agent init failed: {e}")
        await websocket.close()
        return
    
    # Queue for OUTGOING events (Agent -> UI)
    event_queue = asyncio.Queue()
    
    # Queue for INCOMING commands (UI -> Agent)
    command_queue = asyncio.Queue()
    
    # Override agent methods to send events and check for commands
    original_think = agent._think
    original_act = agent._act
    original_perceive = agent._perceive
    original_decide = agent._decide
    
    async def process_commands(state: dict):
        """Check for commands from UI before proceeding."""
        # Don't block here, just check if something is waiting
        if not command_queue.empty():
            print("WS: Processing command in agent loop")
            cmd = await command_queue.get()
            if cmd["type"] == "pause":
                await event_queue.put({"type": "status", "message": "⏸️ Paused"})
                # Wait for resume
                while True:
                    resume_cmd = await command_queue.get()
                    if resume_cmd["type"] == "resume":
                        await event_queue.put({"type": "status", "message": "▶️ Resuming..."})
                        break
            elif cmd["type"] == "stop":
                raise Exception("Stopped by user")
            elif cmd["type"] == "input":
                 # Inject user input into state/memory
                user_msg = cmd["content"]
                state.setdefault("sensory_input", {})["user_message"] = user_msg
                await event_queue.put({"type": "perception", "content": f"User says: {user_msg}"})
        return state

    async def wrapped_think(state: dict):
        print("Agent: Thinking...")
        state = await process_commands(state)
        await event_queue.put({"type": "status", "message": "🤔 Thinking..."})
        res = await original_think(state)
        await event_queue.put({"type": "thought", "content": res.get("last_thought", "")})
        return res
        
    async def wrapped_act(state: dict):
        print("Agent: Acting...")
        state = await process_commands(state)
        decision = state.get("current_decision", {})
        await event_queue.put({"type": "status", "message": f"🏃 Acting: {decision.get('type')}..."})
        res = await original_act(state)
        await event_queue.put({"type": "action", "content": res.get("last_outcome", {}).get("details", "")})
        return res

    async def wrapped_perceive(state: dict):
        print("Agent: Perceiving...")
        state = await process_commands(state)
        await event_queue.put({"type": "status", "message": "👁️ Perceiving..."})
        res = await original_perceive(state)
        return res

    async def wrapped_decide(state: dict):
        print("Agent: Deciding...")
        state = await process_commands(state)
        await event_queue.put({"type": "status", "message": "⚖️ Deciding..."})
        res = await original_decide(state)
        await event_queue.put({"type": "decision", "content": res.get("current_decision", {}).get("type", "")})
        return res

    agent._think = wrapped_think
    agent._act = wrapped_act
    agent._perceive = wrapped_perceive
    agent._decide = wrapped_decide
    
    # CRITICAL: Rebuild the graph so it uses the overlaid methods!
    agent.graph = agent._build_graph()
    agent.compiled_graph = None

    # Background task to run the agent
    async def run_agent_loop(goal: str = None):
        print(f"WS: Starting agent loop with goal: {goal}")
        try:
            initial_state = None
            if goal:
                initial_state = {
                    "iteration": 0,
                    "energy": 1.0,
                    "goals": [{"type": "user_defined", "description": goal}],
                    "memory": [],
                    "drives": {"curiosity": 0.8, "security": 0.5, "social": 0.5}
                }
                
            await agent.run(max_iterations=50, initial_state=initial_state)
            print("WS: Agent loop complete")
            await event_queue.put({"type": "done", "message": "Run complete!"})
        except Exception as e:
            print(f"WS: Agent loop error: {e}")
            if str(e) == "Stopped by user":
                 await event_queue.put({"type": "done", "message": "Stopped by user"})
            else:
                 await event_queue.put({"type": "error", "message": str(e)})

    agent_task = None

    try:
        while True:
            # Race between receiving WS message and sending Event
            # This is a bit complex in a single loop, so we separate them
            
            # We need a listener task for the websocket
            receive_task = asyncio.create_task(websocket.receive_json())
            
            # And we need to watch the event queue
            send_task = asyncio.create_task(event_queue.get())
            
            done, pending = await asyncio.wait(
                [receive_task, send_task], 
                return_when=asyncio.FIRST_COMPLETED
            )
            
            for task in done:
                if task == receive_task:
                    # Message from UI
                    try:
                        data = task.result()
                        print(f"WS: Received message: {data}")
                        if data["type"] == "start":
                            if agent_task is None or agent_task.done():
                                 agent_task = asyncio.create_task(run_agent_loop(data.get("goal")))
                                 await event_queue.put({"type": "status", "message": "🚀 Starting..."})
                        elif data["type"] in ["pause", "resume", "stop", "input"]:
                            await command_queue.put(data)
                    except WebSocketDisconnect:
                        raise
                    except Exception as e:
                        print(f"WS: Error receiving message: {e}")
                        
                elif task == send_task:
                    # Event from Agent
                    event = task.result()
                    # print(f"WS: Sending event {event['type']}")
                    await websocket.send_json(event)
            
            for task in pending:
                task.cancel()
                
    except WebSocketDisconnect:
        print("WS: Disconnected")
        if agent_task:
            agent_task.cancel()
    except Exception as e:
        print(f"WS: Main loop error: {e}")
    finally:
        print("WS: Closing browser")
        await agent.browser.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
