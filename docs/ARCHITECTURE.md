# Architecture Documentation

## System Overview

MT5 Algo Dashboard is a full-stack trading application that bridges MetaTrader 5 with a modern web interface. The architecture follows a **separation of concerns** pattern with a lightweight API layer between the MT5 terminal and the frontend client.

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (Svelte 5)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │  Charts  │  │  Trading │  │  Market  │  │   Backtester     │ │
│  │  (4x)    │  │  Panel   │  │  Watch   │  │   Interface      │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────────────────┘ │
│       │             │             │                              │
│       └─────────────┴─────────────┴──────┐                      │
│                                            │                     │
│  ┌─────────────────────────────────────────▼───────────────────┐ │
│  │                    API Client (api.ts)                       │ │
│  │  • REST endpoints    • WebSocket (Master)    • WebSocket     │ │
│  │    for trading         for state updates       (Ticks)       │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP / WebSocket
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Backend (FastAPI)                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                   Application Layer                         │ │
│  │  • API Endpoints    • WebSocket Handlers    • Lifespan     │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              │                                   │
│  ┌───────────────────────────▼─────────────────────────────────┐ │
│  │                    Services Layer                            │ │
│  │  • MT5Client      • Backtester      • ConnectionManager     │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ MetaTrader5 DLL
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MetaTrader 5 Terminal                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │  Terminal    │  │    Data      │  │    Trading Engine      │ │
│  │  Connection  │  │    Feed      │  │    (Real/Simulation)   │ │
│  └──────────────┘  └──────────────┘  └────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### Backend Layer

#### FastAPI Application (`app/main.py`)

The main application entry point handles:

- **Lifespan Management**: Initializes MT5 connection on startup, runs background monitor task
- **Background Monitor**: Polls MT5 state every 0.5 seconds and broadcasts changes via WebSocket
- **CORS Configuration**: Allows frontend origins for development

```python
@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to MT5
    # Background: Monitor state changes
    # Shutdown: Close connections
```

#### API Endpoints (`app/api/endpoints.py`)

Organized into functional groups:

| Group | Description |
|-------|-------------|
| **Info & Streaming** | Symbols, account info, WebSocket endpoints |
| **Trading & Positions** | Execute, modify, close trades; view positions/orders |
| **Market** | Symbol tree, search, visibility toggle |
| **History & Backtest** | OHLC data, deal history, backtesting |

**WebSocket Architecture**:

1. **Master WebSocket** (`/ws/master`): Single connection for state updates
   - Broadcasts account changes
   - Broadcasts position/order changes
   - Heartbeat every 10 seconds

2. **Tick WebSocket** (`/ws/ticks/{symbols}`): Dynamic connection per symbol set
   - Streams real-time bid/ask/last/volume
   - Heartbeat-based keepalive

#### MT5 Client (`app/core/mt5_client.py`)

Singleton pattern with connection pooling:

```python
class MT5Client:
    _instance = None
    
    def connect(self):
        # Initialize MT5 if needed
        # Check terminal status
        return self.initialized
```

**Key Methods**:

| Method | Description |
|--------|-------------|
| `connect()` | Initialize and verify MT5 connection |
| `get_account_info()` | Retrieve balance, equity, margin |
| `get_positions()` | Fetch open positions |
| `get_orders()` | Fetch pending orders |
| `execute_order()` | Submit trade to MT5 |
| `close_position()` | Close existing position |
| `modify_position()` | Update SL/TP |
| `get_rates()` | Fetch OHLC data |

**Threading Model**: All MT5 operations run in `asyncio.to_thread()` to prevent blocking the async event loop.

#### Backtesting Engine (`app/services/backtester.py`)

Implements SMA Crossover strategy backtesting:

```python
class Backtester:
    def run_sma_crossover(self, short_window=50, long_window=200):
        # Calculate indicators
        # Generate signals
        # Calculate equity curve
        # Extract trade log
```

**Metrics Returned**:
- Initial capital
- Final equity
- Total return (%)
- Number of trades
- Equity curve (time-series)
- Trade log (entry/exit details)

### Frontend Layer

#### State Management (`src/lib/store.ts`)

Svelte writable stores for reactive state:

```typescript
export const accountState = writable({ balance: 0, equity: 0, ... });
export const positions = writable<any[]>([]);
export const orders = writable<any[]>([]);
export const chartSymbols = writable<Record<number, string>>({ 1: '', 2: '', 3: '', 4: '' });
```

#### API Client (`src/lib/api.ts`)

Centralized API interaction:

```typescript
export function connectMaster() { /* WebSocket for state */ }
export function connectTicks(symbols: string[]) { /* WebSocket for ticks */ }
export async function executeTrade(payload) { /* REST API */ }
export async function calculateLots(symbol, risk, sl) { /* Position sizing */ }
```

#### Component Architecture

```
App.svelte (Root)
├── Navbar.svelte (Top navigation + account summary)
├── Sidebar.svelte (View navigation)
└── Main Content (conditional based on currentView)
    ├── dashboard (ChartGrid + TradePanel + PositionsTable)
    ├── backtest (BacktestView)
    ├── market (MarketView)
    └── settings (SettingsView)
```

**Key Components**:

| Component | Responsibility |
|-----------|----------------|
| `ChartGrid.svelte` | 4-chart layout management |
| `Chart.svelte` | Lightweight Charts integration |
| `TradePanel.svelte` | Order execution with position sizing |
| `PositionsTable.svelte` | Position/order management |
| `BacktestView.svelte` | Backtest configuration and results |
| `MarketView.svelte` | Symbol tree with search |

## Data Flow

### Real-time Updates (Push Model)

```
MT5 Terminal → MT5Client (poll) → FastAPI → WebSocket → Frontend Store → Components
```

1. Background monitor in `main.py` polls MT5 every 500ms
2. Detects changes in account/positions/orders
3. Broadcasts via `endpoints.manager.broadcast()`
4. Frontend `connectMaster()` receives message
5. Updates Svelte stores, triggering reactive updates

### Tick Streaming (Per-Symbol)

```
Frontend → connectTicks(['EURUSD', 'GBPUSD']) → WebSocket → Backend → MT5 → Frontend
```

1. Frontend subscribes to symbols via chart interactions
2. `connectTicks()` opens WebSocket to `/ws/ticks/{symbols}`
3. Backend fetches current tick for each symbol
4. Frontend dispatches `ticks` CustomEvent
5. Chart components listen and update

### Trading Flow (Request-Response)

```
Frontend → POST /api/trade/execute → MT5 → Result → Frontend
```

1. User clicks BUY/SELL
2. TradePanel validates and calls `executeTrade()`
3. Backend validates symbol visibility
4. MT5Client executes via `order_send()`
5. Result returned to frontend
6. Frontend shows notification and updates position list

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MT5_PATH` | Path to MT5 terminal | System default |
| `MAGIC_NUMBER` | Order magic number | 234000 |
| `API_PORT` | Backend port | 6969 |
| `FRONTEND_PORT` | Frontend port | 6968 |

### Magic Number

The magic number (`234000`) identifies orders placed by this dashboard, allowing differentiation from manual trades or other EAs.

### Filling Modes

Default filling mode is `IOC` (Immediate or Cancel). This can be configured in:
- `app/api/endpoints.py:267` (settings endpoint)
- `app/core/mt5_client.py:257` (order execution)

## Security Considerations

1. **CORS**: Restricted to localhost origins in development
2. **Authentication**: None (local application only)
3. **Validation**: Pydantic schemas for all inputs
4. **Error Handling**: Graceful degradation on MT5 disconnects

## Performance Notes

- **Backend polling**: 500ms interval (2Hz)
- **Tick streaming**: 500ms interval
- **Connection pooling**: Singleton MT5Client
- **Async I/O**: All blocking MT5 calls threaded
- **Frontend rendering**: Svelte 5 with optimized reactivity
