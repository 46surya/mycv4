from fastapi.responses import StreamingResponse
import asyncio
import time

async def event_stream():
    while True:
        yield f"Data: Server time is {time.time()}\n\n"
        await asyncio.sleep(1)

def get_sse_response():
    return StreamingResponse(event_stream(), media_type="text/event-stream")

