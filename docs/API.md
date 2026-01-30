# API Reference

## REST Endpoints

### Trading Endpoints

#### POST /api/trade/execute

Execute a new trade order.

**Request Body** (`OrderRequest`):

```json
{
  "symbol": "EURUSD",
  "action": "buy",
  "volume": 0.10,
  "price": 0.0,
  "sl": 1.0500,
  "tp": 1.0600,
  "comment": "Algo Dashboard"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `symbol` | string | Yes | Trading symbol (e.g., "EURUSD") |
| `action` | string | Yes | Action type: `buy`, `sell`, `buy_limit`, `sell_limit`, `buy_stop`, `sell_stop` |
| `volume` | float | Yes | Lot size (> 0) |
| `price` | float | No | Entry price (market price if 0) |
| `sl` | float | No | Stop Loss price |
| `tp` | float | No | Take Profit price |
| `comment` | string | No | Trade comment |

**Response** (Success):

```json
{
  "status": "success",
  "ticket": 12345678,
  "price": 1.0550
}
```

**Response** (Error):

```json
{
  "status": "error",
  "message": "Exec failed: Trade context is busy (128)"
}
```

---

#### POST /api/trade/modify

Modify Stop Loss and Take Profit for an existing position.

**Request Body** (`ModifyRequest`):

```json
{
  "ticket": 12345678,
  "sl": 1.0500,
  "tp": 1.0600
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ticket` | int | Yes | Position ticket number |
| `sl` | float | Yes | New Stop Loss price |
| `tp` | float | Yes | New Take Profit price |

**Response** (Success):

```json
{
  "status": "modified",
  "ticket": 12345678
}
```

**Response** (Error):

```json
{
  "error": "Position not found"
}
```

---

#### POST /api/trade/close

Close an open position.

**Request Body** (`CloseRequest`):

```json
{
  "ticket": 12345678
}
```

**Response** (Success):

```json
{
  "status": "closed",
  "closed_ticket": 12345679
}
```

---

#### POST /api/trade/cancel

Cancel a pending order.

**Request Body** (`CloseRequest`):

```json
{
  "ticket": 12345678
}
```

**Response** (Success):

```json
{
  "status": "cancelled",
  "ticket": 12345678
}
```

---

### Account & Positions Endpoints

#### GET /api/account

Retrieve current account information.

**Response**:

```json
{
  "login": 12345678,
  "balance": 10000.00,
  "equity": 10000.00,
  "margin": 100.00,
  "free_margin": 9900.00,
  "currency": "USD",
  "server": "MetaQuotes-Demo"
}
```

---

#### GET /api/positions

Get all open positions.

**Query Parameters**:
- `hx-request`: If set, returns HTML table rows for HTMX

**Response** (JSON):

```json
[
  {
    "ticket": 12345678,
    "symbol": "EURUSD",
    "type": 0,
    "volume": 0.10,
    "price_open": 1.0550,
    "sl": 1.0500,
    "tp": 1.0600,
    "profit": 50.00
  }
]
```

---

#### GET /api/orders

Get all pending orders.

**Response** (JSON):

```json
[
  {
    "ticket": 12345679,
    "symbol": "EURUSD",
    "type": 2,
    "volume": 0.10,
    "price_open": 1.0500,
    "sl": 1.0450,
    "tp": 1.0600
  }
]
```

---

### Market Data Endpoints

#### GET /api/symbols

Get all visible symbols in Market Watch.

**Response**:

```json
[
  {
    "name": "EURUSD",
    "bid": 1.0550,
    "ask": 1.0552
  },
  {
    "name": "GBPUSD",
    "bid": 1.2650,
    "ask": 1.2653
  }
]
```

---

#### GET /api/market/tree

Get categorized symbol tree structure.

**Response**:

```json
{
  "Forex": {
    "_total": 50,
    "_enabled": 10,
    "Major": {
      "_total": 10,
      "_enabled": 5,
      "EURUSD": {
        "type": "symbol",
        "visible": true,
        "description": "Euro vs US Dollar"
      }
    }
  },
  "Metals": {
    "_total": 5,
    "_enabled": 2
  }
}
```

---

#### GET /api/market/search

Search symbols by name.

**Query Parameters**:
- `q`: Search query (minimum 2 characters)

**Response**:

```json
[
  {
    "name": "EURUSD",
    "description": "Euro vs US Dollar",
    "visible": true
  }
]
```

---

#### POST /api/market/toggle

Toggle symbol visibility in Market Watch.

**Request Body** (`ToggleRequest`):

```json
{
  "symbol": "EURUSD",
  "enabled": true
}
```

**Response**:

```json
{
  "status": "success",
  "symbol": "EURUSD",
  "enabled": true
}
```

---

#### GET /api/symbol/specs/{symbol}

Get detailed symbol specifications.

**Response**:

```json
{
  "name": "EURUSD",
  "bid": 1.0550,
  "ask": 1.0552,
  "point": 0.00001,
  "trade_tick_size": 0.00001,
  "trade_tick_value": 10.0,
  "volume_min": 0.01,
  "volume_max": 100.0,
  "volume_step": 0.01
}
```

---

### Historical Data Endpoints

#### GET /api/history/{symbol}

Get OHLC candlestick data.

**Path Parameters**:
- `symbol`: Trading symbol (e.g., "EURUSD")

**Query Parameters**:
- `timeframe`: Candle timeframe (default: "D1")
- `n`: Number of candles (default: 500)

**Timeframe Options**: `M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1`

**Response**:

```json
[
  {
    "time": "2024-01-15 00:00:00",
    "open": 1.0550,
    "high": 1.0570,
    "low": 1.0540,
    "close": 1.0560
  }
]
```

---

#### GET /api/history/deals

Get trade history (closed positions).

**Query Parameters**:
- `days`: Number of days to look back (default: 7)

**Response**:

```json
[
  {
    "time": 1705276800,
    "symbol": "EURUSD",
    "profit": 50.00,
    "comment": "Buy EURUSD"
  }
]
```

---

### Utility Endpoints

#### GET /api/calculate-lots

Calculate position size based on risk percentage.

**Query Parameters**:
- `symbol`: Trading symbol
- `risk_amount`: Risk amount in account currency
- `sl_distance`: Stop Loss distance in price

**Response**:

```json
{
  "symbol": "EURUSD",
  "lots": 0.15,
  "risk_amount": 100.0,
  "tick_value": 10.0,
  "tick_size": 0.00001
}
```

---

#### GET /api/settings

Get dashboard configuration settings.

**Response**:

```json
{
  "magic": 234000,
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
```

---

### Backtesting Endpoints

#### POST /api/backtest/run

Run a strategy backtest.

**Request Body** (`BacktestRequest`):

```json
{
  "symbol": "EURUSD",
  "timeframe": "D1",
  "strategy": "sma_crossover",
  "params":_ma": 50,
    " {
    "shortlong_ma": 200
  }
}
```

**Response**:

```json
{
  "initial_capital": 10000,
  "final_equity": 12500.00,
  "total_return_pct": 25.0,
  "trades_count": 45,
  "equity_curve": [
    {"time": "2020-01-01", "value": 10000},
    {"time": "2020-01-02", "value": 10050}
  ],
  "trades": [
    {
      "entry_time": "2020-02-01",
      "exit_time": "2020-02-15",
      "entry_price": 1.1000,
      "exit_price": 1.1200,
      "pnl_pct": 1.82,
      "type": "LONG"
    }
  ]
}
```

---

#### POST /api/data/download

Download historical data as CSV.

**Form Data**:
- `symbol`: Trading symbol
- `timeframe`: Candle timeframe
- `count`: Number of candles

**Response**: HTML success message with filename

---

## WebSocket Endpoints

### Master WebSocket

**Endpoint**: `ws://host:6969/api/ws/master`

**Purpose**: Stream account state, positions, and orders updates.

**Connection**:

```javascript
const ws = new WebSocket('ws://localhost:6969/api/ws/master');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
};
```

**Message Types**:

1. **State Update** (when data changes):

```json
{
  "type": "state_update",
  "account": {
    "balance": 10000,
    "equity": 10050,
    "margin": 100
  },
  "positions": [...],
  "orders": [...],
  "timestamp": "2024-01-15T10:30:00"
}
```

2. **Heartbeat** (every 10 seconds):

```json
{
  "heartbeat": true
}
```

---

### Tick WebSocket

**Endpoint**: `ws://host:6969/api/ws/ticks/{symbols}`

**Purpose**: Stream real-time tick data for specified symbols.

**Connection**:

```javascript
const ws = new WebSocket('ws://localhost:6969/api/ws/ticks/EURUSD,GBPUSD');
ws.onmessage = (event) => {
  const ticks = JSON.parse(event.data);
};
```

**Message** (Array of ticks):

```json
[
  {
    "symbol": "EURUSD",
    "time": "2024-01-15 10:30:00",
    "bid": 1.0550,
    "ask": 1.0552,
    "last": 1.0551,
    "volume": 1500
  }
]
```

**Heartbeat** (when no ticks):

```json
{
  "heartbeat": true
}
```

---

## Error Codes

| Code | Message | Description |
|------|---------|-------------|
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Not applicable (local app) |
| 403 | Forbidden | Access denied |
| 404 | Not Found | Resource not found |
| 500 | Internal Server Error | Server error |

### MT5 Error Messages

| Message | Description |
|---------|-------------|
| `Trade context is busy (128)` | MT5 terminal busy |
| `Trade is disabled (132)` | Automated trading disabled |
| `Invalid stops (145)` | SL/TP too close to current price |
| `Unknown symbol (4106)` | Symbol not found |
| `Trade is allowed only for real (133)` | Demo account required |
| `Not enough money (134)` | Insufficient margin |
