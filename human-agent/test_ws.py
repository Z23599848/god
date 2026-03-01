import asyncio
import websockets
import json

async def test():
    uri = "ws://localhost:8001/ws"
    async with websockets.connect(uri) as websocket:
        print("Connected to WS")
        
        # Send start command
        await websocket.send(json.dumps({"type": "start", "goal": "Test Goal"}))
        print("Sent start command")
        
        # Listen for events
        try:
            while True:
                response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                data = json.loads(response)
                print(f"Received: {data['type']} - {data.get('message') or data.get('content')}")
                
                if data["type"] == "done":
                    break
        except asyncio.TimeoutError:
            print("Timeout waiting for response")

if __name__ == "__main__":
    asyncio.run(test())
