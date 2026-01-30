# MT5 Algo Dashboard

A professional-grade trading dashboard for MetaTrader 5 with real-time charting, backtesting capabilities, and automated trading execution.

## Features

- **Real-time Market Data**: Live tick streaming via WebSocket connections
- **Professional Charting**: Lightweight charts with multiple chart layouts
- **Trading Interface**: Execute, modify, and close positions with risk management
- **Position Sizing Calculator**: Automatic lot calculation based on risk percentage
- **Market Watch**: Categorized symbol tree with search functionality
- **Backtesting Engine**: SMA crossover strategy backtesting with equity curves
- **History Tracking**: View closed trades and deal history
- **Multi-view Dashboard**: Dashboard, Backtest, Settings, and Market views

## Tech Stack

- **Backend**: Python FastAPI, MetaTrader5, Pandas
- **Frontend**: Svelte 5, TypeScript, Vite, TailwindCSS
- **Charting**: Lightweight Charts by TradingView
- **Real-time**: WebSockets for tick and state streaming

## Quick Start

### Prerequisites

- MetaTrader 5 terminal installed
- Python 3.9+
- Node.js 18+
- Bun (recommended) or npm

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd mt5-dashboard
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies**
   ```bash
   cd frontend
   bun install
   ```

4. **Configure MT5**
   - Ensure MetaTrader 5 is running
   - Login to your trading account
   - Enable automated trading (if needed)

### Running the Dashboard

#### Option 1: Launcher (Windows)
```batch
start_dashboard.bat
```

#### Option 2: Manual Start

**Terminal 1 - Backend (Port 6969)**
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 6969 --reload
```

**Terminal 2 - Frontend (Port 6968)**
```bash
cd frontend
bun run dev --port 6968
```

#### Access the Dashboard
- Frontend: http://localhost:6968
- Backend API: http://localhost:6969

## Project Structure

```
mt5-dashboard/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   └── endpoints.py        # API routes and WebSocket handlers
│   ├── core/
│   │   └── mt5_client.py       # MT5 connection and trading operations
│   ├── services/
│   │   └── backtester.py       # Backtesting engine
│   ├── schemas.py              # Pydantic models
│   ├── static/                 # Static assets
│   └── templates/              # HTML templates
├── frontend/
│   ├── src/
│   │   ├── App.svelte          # Main application component
│   │   ├── lib/
│   │   │   ├── api.ts          # API client functions
│   │   │   ├── store.ts        # Svelte stores for state
│   │   │   ├── Navbar.svelte   # Navigation component
│   │   │   ├── Sidebar.svelte  # Sidebar navigation
│   │   │   ├── TradePanel.svelte    # Trading interface
│   │   │   ├── ChartGrid.svelte     # Chart layout
│   │   │   ├── Chart.svelte         # Individual chart
│   │   │   ├── PositionsTable.svelte # Positions management
│   │   │   ├── BacktestView.svelte  # Backtesting interface
│   │   │   ├── MarketView.svelte    # Market watch
│   │   │   └── SettingsView.svelte  # Settings panel
│   │   └── app.css             # Global styles
│   ├── package.json
│   └── vite.config.ts
├── start_dashboard.bat         # Windows launcher
└── requirements.txt            # Python dependencies
```

## API Endpoints

### Trading
- `POST /api/trade/execute` - Execute a new trade
- `POST /api/trade/modify` - Modify SL/TP for a position
- `POST /api/trade/close` - Close a position
- `POST /api/trade/cancel` - Cancel a pending order

### Account & Positions
- `GET /api/account` - Get account information
- `GET /api/positions` - Get open positions
- `GET /api/orders` - Get pending orders

### Market Data
- `GET /api/symbols` - Get visible symbols
- `GET /api/market/tree` - Get categorized symbol tree
- `GET /api/market/search` - Search symbols
- `GET /api/history/{symbol}` - Get OHLC historical data
- `GET /api/history/deals` - Get trade history

### Utilities
- `GET /api/calculate-lots` - Calculate position size
- `GET /api/symbol/specs/{symbol}` - Get symbol specifications
- `GET /api/settings` - Get dashboard settings

### WebSocket
- `ws://host:6969/api/ws/master` - Master state stream (account, positions, orders)
- `ws://host:6969/api/ws/ticks/{symbols}` - Tick stream for specified symbols

### Backtesting
- `POST /api/backtest/run` - Run backtest with parameters
- `POST /api/data/download` - Download historical data as CSV

## Configuration

### Magic Number
The default magic number for trades is `234000`. Configure this in:
- `app/core/mt5_client.py:22`

### Default Settings
Default trading parameters are available at `GET /api/settings`:
- Default risk: 1.0%
- Default volume: 0.10 lots
- Indicators: SMA 20, EMA 50, RSI 14
- Timeframes: M1, M5, M15, M30, H1, H4, D1

## Development

### Running in Development Mode

```bash
# Backend with auto-reload
python -m uvicorn app.main:app --host 127.0.0.1 --port 6969 --reload

# Frontend with hot reload
cd frontend
bun run dev --port 6968
```

### Type Checking (Frontend)
```bash
cd frontend
bun run check
```

### Building for Production

```bash
cd frontend
bun run build
```

The built frontend will be served by FastAPI from `frontend/dist/`.

## Known Issues

See [docs/BUGS.md](docs/BUGS.md) for a list of known bugs and their workarounds.

## License

MIT License
