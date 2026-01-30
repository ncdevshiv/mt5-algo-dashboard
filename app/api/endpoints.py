from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from app.core.mt5_client import mt5_client
from app.services.backtester import Backtester, prepare_data
import MetaTrader5 as mt5
import asyncio
import json
from datetime import datetime
import pandas as pd
import os
from app.schemas import OrderRequest, ModifyRequest, CloseRequest, BacktestRequest, ToggleRequest

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# --- Info & Streaming ---

@router.get("/symbols")
async def get_symbols(request: Request):
    symbols = await mt5_client.get_visible_symbols()
    return JSONResponse(symbols)

@router.get("/account")
async def get_account(request: Request):
    info = await mt5_client.get_account_info()
    if info:
        return JSONResponse(info)
    return JSONResponse({"error": "Could not retrieve account info"}, status_code=500)
    return {"error": "Could not retrieve account info"}

@router.websocket("/ws/ticks/{symbols}")
async def websocket_endpoint(websocket: WebSocket, symbols: str):
    await websocket.accept()
    symbol_list = [s.strip() for s in symbols.split(",")]
    print(f"WS Client connected for ticks: {symbol_list}")
    try:
        while True:
            # Check connection first
            if not await asyncio.to_thread(mt5_client.connect):
                print("MT5 Disconnected, closing tick stream")
                await websocket.close(code=1001)
                break

            # Process all symbols
            payload = []
            for symbol in symbol_list:
                ticker_info = await mt5_client.get_symbol_info(symbol)
                # Fallback to uppercase
                if not ticker_info:
                    ticker_info = await mt5_client.get_symbol_info(symbol.upper())
                
                if not ticker_info: continue
                
                actual_name = ticker_info['name']
                if not ticker_info['visible']:
                    await mt5_client.toggle_symbol(actual_name, True)
                
                tick = await mt5_client.get_tick(actual_name)
                if tick:
                    payload.append({
                        "symbol": actual_name,
                        "time": datetime.fromtimestamp(tick['time']).strftime('%Y-%m-%d %H:%M:%S'),
                        "bid": tick['bid'],
                        "ask": tick['ask'],
                        "last": tick['last'],
                        "volume": tick['volume']
                    })
            
            if payload:
                await websocket.send_json(payload)
            else:
                # Keep alive
                await websocket.send_json({"heartbeat": True})
                
            await asyncio.sleep(0.5) # Reduced frequency to prevent flooding if multiple clients
    except WebSocketDisconnect:
        print(f"Tick stream disconnected for {symbols}")
    except Exception as e:
        print(f"Tick stream error: {e}")

@router.get("/calculate-lots")
async def calculate_lots(symbol: str, risk_amount: float, sl_distance: float):
    """
    Calculates precise lot size based on account currency and symbol tick data.
    """
    if sl_distance <= 0:
        return {"error": "SL distance must be positive"}
        
    info = await mt5_client.get_symbol_info(symbol)
    if not info:
        return {"error": "Symbol not found"}
        
    # Lots = Risk / ( (SL_Dist / TickSize) * TickValue )
    tick_size = info['trade_tick_size']
    tick_value = info['trade_tick_value'] # Value of 1 lot per tick in account currency
    
    if tick_size == 0 or tick_value == 0:
        return {"error": "Invalid symbol tick data"}
        
    lots = risk_amount / ((sl_distance / tick_size) * tick_value)
    
    # Respect broker limits
    lots = max(info['volume_min'], min(info['volume_max'], lots))
    # Round to volume step
    step = info['volume_step']
    lots = round(lots / step) * step
    
    return {
        "symbol": symbol,
        "lots": round(lots, 2),
        "risk_amount": risk_amount,
        "tick_value": tick_value,
        "tick_size": tick_size
    }

@router.websocket("/ws/master")
async def master_websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Just keep connection alive, actual broadcasting is triggered externally or by timer
            await asyncio.sleep(10)
            await websocket.send_json({"heartbeat": True})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("Master client disconnected")

@router.get("/market/tree")
async def get_market_tree():
    tree = await mt5_client.get_all_symbols_categorized()
    # The tree is already a nested dict structure, we can return it directly as JSON.
    # However, to make it easier for frontend, we might want to standardize it.
    # But for now, returning the raw dict is flexible enough for a recursive frontend component.
    return JSONResponse(tree)

@router.post("/market/toggle")
async def toggle_market_item(req: ToggleRequest):
    success = await mt5_client.toggle_symbol(req.symbol, req.enabled)
    if not success:
        return JSONResponse({"status": "error", "message": "Failed to toggle symbol"}, status_code=400)
    return JSONResponse({"status": "success", "symbol": req.symbol, "enabled": req.enabled})

@router.post("/market/toggle-category")
async def toggle_market_category(category: str = Form(...), enabled: str = Form(None)):
    count = await mt5_client.toggle_category(category, enabled == "on")
    response = HTMLResponse(f"Updated {count} symbols")
    response.headers["HX-Trigger"] = "market-updated"
    return response

@router.get("/market/search")
async def search_symbols(q: str = ""):
    if not q or len(q) < 2: return JSONResponse([])
    matches = await mt5_client.search_symbols(q)
    # Convert list of SymbolInfo objects to dicts
    data = [{"name": s.name, "description": s.description, "visible": s.visible} for s in matches]
    return JSONResponse(data)

# --- Trading & Positions ---

@router.get("/positions")
async def get_positions(request: Request):
    positions = await mt5_client.get_positions()
    if "hx-request" in request.headers:
        if not positions:
            return HTMLResponse("<tr><td colspan='6' class='text-center'>No active positions</td></tr>")
        rows = ""
        for p in positions:
            profit_cls = "price-up" if p['profit'] >= 0 else "price-down"
            rows += f"""
            <tr>
                <td>{p['ticket']}</td>
                <td>{p['symbol']}</td>
                <td>{'BUY' if p['type'] == 0 else 'SELL'}</td>
                <td>{p['volume']}</td>
                <td class="{profit_cls}">${p['profit']:.2f}</td>
                <td>
                    <button class="btn-sm btn-danger" hx-post="/api/trade/close" hx-vals='{{"ticket": {p['ticket']}}}'>Close</button>
                    <button class="btn-sm" onclick="openModifyModal({p['ticket']}, {p['sl']}, {p['tp']})">Edit</button>
                </td>
            </tr>
            """
        return HTMLResponse(rows)
    return positions

@router.get("/orders")
async def get_orders(request: Request):
    orders = await mt5_client.get_orders()
    if "hx-request" in request.headers:
        if not orders:
            return HTMLResponse("<tr><td colspan='5' class='text-center'>No pending orders</td></tr>")
        rows = ""
        for o in orders:
            rows += f"""
            <tr>
                <td>{o['ticket']}</td>
                <td>{o['symbol']}</td>
                <td>{o['volume']}</td>
                <td>{o['price_open']}</td>
                <td><button class="btn-sm btn-danger" hx-post="/api/trade/cancel" hx-vals='{{"ticket": {o['ticket']}}}'>Cancel</button></td>
            </tr>
            """
        return HTMLResponse(rows)
    return orders

    return orders

@router.post("/trade/execute")
async def execute_trade(order: OrderRequest):
    # Pre-flight check for visibility
    info = await mt5_client.get_symbol_info(order.symbol)
    if not info or not info['visible']:
        return JSONResponse({"status": "error", "message": f"Symbol {order.symbol} is disabled."}, status_code=400)

    result = await mt5_client.execute_order(
        order.symbol, order.action.value, order.volume, order.sl, order.tp, order.price, comment=order.comment
    )
    
    if "error" in result:
        return JSONResponse({"status": "error", "message": result['error']}, status_code=400)
    return JSONResponse(result)

@router.post("/trade/modify")
async def modify_trade(req: ModifyRequest):
    result = await mt5_client.modify_position(req.ticket, req.sl, req.tp)
    if "error" in result:
        return JSONResponse({"error": result['error']}, status_code=400)
    return JSONResponse({"status": "modified", "ticket": req.ticket})

@router.post("/trade/cancel")
async def cancel_order(req: CloseRequest):
    result = await mt5_client.cancel_order(req.ticket)
    if "error" in result:
        return JSONResponse({"error": result['error']}, status_code=400)
    return JSONResponse({"status": "cancelled", "ticket": req.ticket})

@router.post("/trade/close")
async def close_trade(req: CloseRequest):
    result = await mt5_client.close_position(req.ticket)
    if "error" in result:
        return JSONResponse({"error": result['error']}, status_code=400)
    return JSONResponse({"status": "closed", "ticket": req.ticket})

@router.get("/settings")
async def get_settings():
    return {
        "magic": mt5_client.magic_number,
        "deviation": 20,
        "filling_mode": "IOC",
        "version": "1.0.0-PRO",
        "defaults": {
            "risk": 1.0,
            "volume": 0.10,
            "indicators": [
                {"id": "SMA", "period": 20, "color": "#2196F3"},
                {"id": "EMA", "period": 50, "color": "#FF9800"},
                {"id": "RSI", "period": 14, "color": "#4CAF50"}
            ],
            "timeframes": ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]
        }
    }

@router.get("/ui/indicators/{chart_id}")
async def ui_indicators(chart_id: int):
    # This could eventually come from a user-config database
    indicators = [
        {"name": "SMA 20", "type": "SMA", "period": 20},
        {"name": "EMA 50", "type": "EMA", "period": 50},
        {"name": "RSI 14", "type": "RSI", "period": 14},
    ]
    html = ""
    for ind in indicators:
        html += f'<button class="ctrl-btn" onclick="toggleIndicator({chart_id}, \'{ind["type"]}\', {ind["period"]}, event)">{ind["name"]}</button>'
    html += f'<button id="sync-btn-{chart_id}" class="ctrl-btn" onclick="toggleSync({chart_id})">🔗 SYNC</button>'
    return HTMLResponse(html)

@router.get("/ui/risk-presets")
async def ui_risk_presets():
    presets = [0.1, 0.25, 0.5, 1.0, 2.0, 5.0]
    html = ""
    for p in presets:
        selected = 'selected' if p == 1.0 else ''
        html += f'<option value="{p}" {selected}>Risk {p}%</option>'
    return HTMLResponse(html)

@router.get("/ui/timeframes")
async def ui_timeframes():
    tfs = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]
    html = ""
    for tf in tfs:
        selected = 'selected' if tf == 'D1' else ''
        html += f'<option value="{tf}" {selected}>{tf}</option>'
    return HTMLResponse(html)

@router.get("/ui/order-types")
async def ui_order_types():
    types = [
        {"val": "buy", "label": "Market BUY"},
        {"val": "sell", "label": "Market SELL"},
        {"val": "buy_limit", "label": "Buy Limit"},
        {"val": "sell_limit", "label": "Sell Limit"},
        {"val": "buy_stop", "label": "Buy Stop"},
        {"val": "sell_stop", "label": "Sell Stop"},
    ]
    html = ""
    for t in types:
        html += f'<option value="{t["val"]}">{t["label"]}</option>'
    return HTMLResponse(html)

@router.get("/ui/account-fields")
async def ui_account_fields():
    fields = [
        {"id": "balance", "label": "Balance"},
        {"id": "equity", "label": "Equity"},
        {"id": "margin", "label": "Margin"},
        {"id": "free_margin", "label": "Free Margin"},
    ]
    html = ""
    for f in fields:
        html += f'<div class="account-stat"><span>{f["label"]}</span> <span id="stat-{f["id"]}" class="stat-value">0.00</span></div>'
    return HTMLResponse(html)

@router.get("/history/deals")
async def get_history_deals(request: Request, days: int = 7):
    from datetime import timedelta
    start = datetime.now() - timedelta(days=days)
    deals = await mt5_client.get_history(from_date=start)
    if "hx-request" in request.headers:
        if not deals: return HTMLResponse("<tr><td colspan='4' class='text-center'>No recent trades</td></tr>")
        rows = ""
        for d in deals:
            p_cls = "price-up" if d['profit'] >= 0 else "price-down"
            # Format timestamp
            dt = datetime.fromtimestamp(d['time'])
            rows += f"""
            <tr>
                <td>{dt.strftime('%m-%d %H:%M')}</td>
                <td>{d['symbol']}</td>
                <td class='{p_cls}'>${d['profit']:.2f}</td>
                <td>{d['comment']}</td>
            </tr>
            """
        return HTMLResponse(rows)
    return deals

@router.get("/symbol/specs/{symbol}")
async def get_specs(symbol: str):
    info = await mt5_client.get_symbol_info(symbol)
    if not info: return {"error": "Not found"}
    return info

# --- History & Backtest ---
# (Rest of history/backtest follows...)

@router.get("/history/{symbol}")
async def get_history(symbol: str, timeframe: str = "D1", n: int = 500):
    tf_map = {
        "M1": mt5.TIMEFRAME_M1, 
        "M5": mt5.TIMEFRAME_M5, 
        "M15": mt5.TIMEFRAME_M15, 
        "M30": mt5.TIMEFRAME_M30, 
        "H1": mt5.TIMEFRAME_H1, 
        "H4": mt5.TIMEFRAME_H4, 
        "D1": mt5.TIMEFRAME_D1
    }
    tf = tf_map.get(timeframe, mt5.TIMEFRAME_D1)
    
    rates = await mt5_client.get_rates(symbol, tf, n)
    if rates is None: return {"error": "No data"}
    
    data = []
    for rate in rates:
        data.append({
            "time": datetime.fromtimestamp(rate['time']).strftime('%Y-%m-%d %H:%M:%S'),
            "open": rate['open'],
            "high": rate['high'],
            "low": rate['low'],
            "close": rate['close'],
        })
    return data

@router.post("/backtest/run")
async def run_backtest(req: BacktestRequest):
    # Fetch Data
    raw_data = await get_history(req.symbol, req.timeframe, n=1000)
    if isinstance(raw_data, dict) and "error" in raw_data:
        return JSONResponse({"error": "Failed to fetch history"}, status_code=400)
    
    df = prepare_data(raw_data)
    
    # Run Engine
    engine = Backtester(df)
    results = engine.run_sma_crossover(short_window=int(req.params.get('short_ma', 50)), long_window=int(req.params.get('long_ma', 200)))
    
    return JSONResponse(results)

@router.post("/data/download")
async def download_data(symbol: str = Form(...), timeframe: str = Form("H1"), count: int = Form(1000)):
    raw_data = await get_history(symbol, timeframe, n=count)
    if isinstance(raw_data, dict) and "error" in raw_data:
        return {"error": "Failed"}
    
    df = pd.DataFrame(raw_data)
    
    # Ensure directory exists
    os.makedirs("data", exist_ok=True)
    filename = f"data/{symbol}_{timeframe}_{datetime.now().strftime('%Y%m%d')}.csv"
    df.to_csv(filename, index=False)
    
    return HTMLResponse(f"<div class='alert-success'>Saved to {filename}</div>")
