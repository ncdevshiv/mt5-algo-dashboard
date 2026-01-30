from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.mt5_client import mt5_client
from app.api import endpoints
import contextlib
import asyncio
from datetime import datetime

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if mt5_client.connect():
        print("MT5 Connected Successfully on Startup")
    else:
        print("Failed to connect to MT5 on Startup")
    
    # Background Monitor for Master Event Stream
    async def monitor_mt5():
        print("[MONITOR] Starting MT5 State Monitor...")
        last_state = {}
        while True:
            try:
                if not mt5_client.connect():
                    await asyncio.sleep(2)
                    continue

                acc = await mt5_client.get_account_info()
                pos = await mt5_client.get_positions()
                ord_list = await mt5_client.get_orders() # renamed from ord to avoid keyword issues
                
                # Simple change detection
                current_state = {
                    "balance": acc['balance'] if acc else 0,
                    "equity": acc['equity'] if acc else 0,
                    "positions_count": len(pos),
                    "orders_count": len(ord_list)
                }
                
                if current_state != last_state:
                    print(f"[MONITOR] State Change Detected. Broadcasting to {len(endpoints.manager.active_connections)} clients.")
                    await endpoints.manager.broadcast({
                        "type": "state_update",
                        "account": acc,
                        "positions": pos,
                        "orders": ord_list,
                        "timestamp": datetime.now().isoformat()
                    })
                    last_state = current_state
            except Exception as e:
                print(f"[MONITOR ERROR] {e}")
            
            await asyncio.sleep(0.5) 

    monitor_task = asyncio.create_task(monitor_mt5())
    yield
    # Shutdown
    monitor_task.cancel()
    mt5_client.shutdown()

app = FastAPI(title="MT5 Dashboard", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:6968", "http://127.0.0.1:6968"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router, prefix="/api")

@app.get("/")
async def read_root():
    return {"status": "ok", "message": "MT5 Algo API is running. Access frontend at port 6968."}
