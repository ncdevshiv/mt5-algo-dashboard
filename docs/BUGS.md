# Known Bugs and Issues

This document lists known bugs, issues, and potential improvements for the MT5 Algo Dashboard.

## Critical Bugs

### 1. Missing `search_symbols` Method

**Location**: `app/api/endpoints.py:172`

**Issue**: The `endpoints.py` calls `mt5_client.search_symbols()` but this method does not exist in `MT5Client` class.

```python
# endpoints.py:172-175
matches = await mt5_client.search_symbols(q)
data = [{"name": s.name, "description": s.description, "visible": s.visible} for s in matches]
return JSONResponse(data)
```

**Error**:
```
Cannot access attribute "search_symbols" for class "MT5Client"
Attribute "search_symbols" is unknown
```

**Impact**: Market search functionality will fail with an AttributeError.

**Fix**: Add the missing `search_symbols` method to `app/core/mt5_client.py`:

```python
async def search_symbols(self, query: str):
    """Search symbols by name."""
    if not await asyncio.to_thread(self.connect):
        return []
    
    all_symbols = await asyncio.to_thread(mt5.symbols_get)
    if not all_symbols:
        return []
    
    # Filter symbols matching query
    matches = [s for s in all_symbols if query.lower() in s.name.lower()]
    return matches
```

---

### 2. Type Mismatch in `execute_order` Parameters

**Location**: `app/api/endpoints.py:234`

**Issue**: The `OrderRequest` schema defines `sl`, `tp`, and `price` as `Optional[float]` with default `0.0`, but the `execute_order` method signature expects `int` type.

```python
# endpoints.py:233-239
result = await mt5_client.execute_order(
    order.symbol, order.action.value, order.volume, order.sl, order.tp, order.price, comment=order.comment
)

# mt5_client.py:221 signature
async def execute_order(self, symbol, action_type, volume, sl=0, tp=0, price=0, deviation=20, comment="Algo Dashboard"):
```

**Error**:
```
Argument of type "float | None" cannot be assigned to parameter "sl" of type "int"
```

**Impact**: Type checking fails, potential runtime issues with float values.

**Fix**: Update `mt5_client.py` method signature to accept floats:

```python
async def execute_order(self, symbol, action_type, volume, sl=0.0, tp=0.0, price=0.0, deviation=20, comment="Algo Dashboard"):
```

---

### 3. Magic Number Attribute Access Error

**Location**: `app/api/endpoints.py:265`

**Issue**: The code accesses `mt5_client.magic_number` but the `MT5Client` class defines it as `cls._instance.magic_number` in `__new__`, which may not be properly accessible.

```python
# endpoints.py:265
"magic": mt5_client.magic_number,
```

**Error**:
```
Cannot access attribute "magic_number" for class "MT5Client"
```

**Impact**: Settings endpoint may fail to return magic number.

**Fix**: The magic number is set in `__new__` method at line 22. Verify attribute is properly initialized. May need to add a getter method or ensure instance exists.

---

### 4. Dead Code After Return Statement

**Location**: `app/api/endpoints.py:48`

**Issue**: Unreachable code after return statement.

```python
# endpoints.py:46-49
if info:
    return JSONResponse(info)
return {"error": "Could not retrieve account info"}  # Unreachable
```

**Impact**: Minor - dead code that will never execute.

**Fix**: Remove line 48 or restructure the logic.

---

### 5. Duplicate Return Statement

**Location**: `app/api/endpoints.py:224`

**Issue**: Duplicate `return orders` statement.

```python
# endpoints.py:221-225
        return HTMLResponse(rows)
    return orders

    return orders  # Duplicate
```

**Impact**: Minor - unreachable code.

**Fix**: Remove line 224.

---

## High Priority Issues

### 6. MT5 Module Type Hints

**Location**: Throughout `app/core/mt5_client.py`

**Issue**: The `MetaTrader5` module is not properly typed, causing numerous "not a known attribute" errors in type checkers.

**Errors**:
- `terminal_info` is not a known attribute
- `initialize` is not a known attribute
- `order_send` is not a known attribute
- etc.

**Impact**: Type checking doesn't work properly; potential runtime errors not caught at compile time.

**Fix**: Create or install type stubs for MetaTrader5:

```python
# mt5_stubs.py (place in app/core/)
from typing import Any, List, TypedDict

class TerminalInfo(TypedDict):
    name: str
    path: str

class SymbolInfo(TypedDict):
    name: str
    bid: float
    ask: float
    # ... other fields

# At top of mt5_client.py
try:
    import MetaTrader5 as mt5
    from typing import TYPE_CHECKING
    if TYPE_CHECKING:
        from app.core import mt5_stubs
except ImportError:
    pass
```

Or add `# type: ignore` comments where appropriate.

---

### 7. Connection Race Condition

**Location**: `app/core/mt5_client.py:25-40`

**Issue**: The `connect()` method has a race condition where it checks `self.initialized` but doesn't use proper locking. Multiple concurrent calls could cause issues.

```python
def connect(self):
    if self.initialized:
        if mt5.terminal_info() is not None:
            return True
        else:
            print("MT5 Terminal lost. Re-initializing...")
            self.initialized = False

    if not self.initialized:
        if not mt5.initialize():
            return False
        self.initialized = True
```

**Impact**: Race condition during concurrent access; possible double initialization.

**Fix**: Add threading lock:

```python
import threading

class MT5Client:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.initialized = False
                    cls._instance.magic_number = 234000
        return cls._instance
    
    def connect(self):
        with self._lock:
            # existing logic
```

---

### 8. WebSocket Exception Handling

**Location**: `app/api/endpoints.py:27-31`

**Issue**: Bare except clause silently swallows exceptions during WebSocket broadcast.

```python
async def broadcast(self, message: dict):
    for connection in self.active_connections:
        try:
            await connection.send_json(message)
        except:  # noqa: E722
            pass
```

**Impact**: Errors during broadcast are silently ignored; difficult to debug connection issues.

**Fix**: Log exceptions:

```python
async def broadcast(self, message: dict):
    for connection in self.active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            print(f"Broadcast error: {e}")
            self.active_connections.remove(connection)
```

---

## Medium Priority Issues

### 9. Backtester Round Function Type Error

**Location**: `app/services/backtester.py:77-79`

**Issue**: Type mismatch with `round()` function on pandas Series values.

```python
"entry_price": round(entry_price, 5),
"exit_price": round(exit_price, 5),
"pnl_pct": round(pnl, 2),
```

**Error**:
```
No overloads for "round" match the provided arguments
Type "Series | ndarray[...]" is not assignable to type "_SupportsRound2"
```

**Impact**: Type checking fails; runtime works correctly.

**Fix**: Convert to float first:

```python
"entry_price": round(float(entry_price), 5),
"exit_price": round(float(exit_price), 5),
"pnl_pct": round(float(pnl), 2),
```

---

### 10. Missing Error Handling in Backtester

**Location**: `app/services/backtester.py:49-81`

**Issue**: The trade extraction loop has simplified logic that may not capture all trade scenarios (e.g., short trades, partial exits).

```python
# Only handles long entries
if curr_pos == 1 and position == 0:
    position = 1
    entry_price = price
    entry_time = time
elif curr_pos == 0 and position == 1:
    # Close long
```

**Impact**: Short selling and other strategies won't be properly backtested.

**Fix**: Extend logic to handle short positions:

```python
if curr_pos == 1 and position == 0:
    # Open Long
    position = 1
    entry_price = price
    entry_time = time
    entry_type = "LONG"
elif curr_pos == -1 and position == 0:
    # Open Short
    position = -1
    entry_price = price
    entry_time = time
    entry_type = "SHORT"
elif curr_pos == 0 and position != 0:
    # Close position
    exit_price = price
    pnl_pct = (exit_price - entry_price) / entry_price * 100 if position == 1 else (entry_price - exit_price) / entry_price * 100
```

---

### 11. Hardcoded Timeframes in Multiple Places

**Location**:
- `app/api/endpoints.py:306` (ui_timeframes)
- `app/api/endpoints.py:277` (settings defaults)
- `app/api/endpoints.py:376` (get_history tf_map)

**Issue**: Timeframe strings are duplicated across multiple files.

**Impact**: Inconsistency risk; difficult to maintain.

**Fix**: Define constants:

```python
# app/core/constants.py
TIMEFRAMES = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]
TIMEFRAME_MAP = {
    "M1": mt5.TIMEFRAME_M1,
    "M5": mt5.TIMEFRAME_M5,
    # ...
}
```

---

### 12. No Rate Limiting on WebSocket Ticks

**Location**: `app/api/endpoints.py:94`

**Issue**: Tick stream sends data every 0.5 seconds regardless of actual tick frequency.

```python
await asyncio.sleep(0.5)  # Fixed interval
```

**Impact**: Unnecessary CPU usage when no ticks occur; potential network congestion.

**Fix**: Use adaptive timing or only send on tick change.

---

## Low Priority Issues

### 13. Inconsistent Return Types

**Location**: Multiple endpoints

**Issue**: Some endpoints return `JSONResponse`, some return raw dicts, some return `HTMLResponse`.

**Impact**: Inconsistent API behavior; harder to maintain.

**Fix**: Standardize on `JSONResponse` for REST endpoints.

---

### 14. Missing Input Validation

**Location**: Various endpoints

**Issue**: Limited validation of input parameters (e.g., negative volumes, invalid symbols).

**Impact**: Potential crashes or unexpected behavior.

**Fix**: Add more comprehensive Pydantic validation.

---

### 15. No Authentication/Authorization

**Issue**: The dashboard has no authentication mechanism.

**Impact**: Anyone with access to the ports can execute trades.

**Fix**: Add authentication layer if deploying remotely.

---

### 16. No Logging Configuration

**Location**: `app/core/mt5_client.py:8-13`

**Issue**: Basic logging is configured but not used consistently.

```python
logging.basicConfig(...)
logger = logging.getLogger("MT5Pro")
# But many places use print() instead
```

**Impact**: Inconsistent logging; harder to debug in production.

**Fix**: Replace `print()` calls with `logger.info/error/warning`.

---

### 17. HTMX-Specific HTML Responses

**Location**: `app/api/endpoints.py` (multiple endpoints)

**Issue**: Some endpoints return HTML fragments specifically for HTMX:

```python
if "hx-request" in request.headers:
    return HTMLResponse("<tr>...")
return positions  # JSON
```

**Impact**: Mixed responsibilities; harder to maintain.

**Fix**: Separate HTMX-specific endpoints or create dedicated view handlers.

---

## Feature Requests

### 18. Multiple Chart Layouts

**Current**: Fixed 4-chart grid

**Request**: Allow user to customize layout (1, 2, 3, 4 charts, different arrangements)

---

### 19. More Backtesting Strategies

**Current**: Only SMA crossover

**Request**: Add RSI, MACD, Bollinger Bands, custom strategy support

---

### 20. Paper Trading Mode

**Current**: All trades go to live account

**Request**: Add simulation mode for testing strategies without real money

---

## Summary Table

| Bug ID | Severity | Status | Component |
|--------|----------|--------|-----------|
| #1 | Critical | Open | MT5Client |
| #2 | Critical | Open | MT5Client |
| #3 | Critical | Open | MT5Client |
| #4 | Low | Open | Endpoints |
| #5 | Low | Open | Endpoints |
| #6 | High | Open | MT5Client |
| #7 | High | Open | MT5Client |
| #8 | High | Open | Endpoints |
| #9 | Low | Open | Backtester |
| #10 | Medium | Open | Backtester |
| #11 | Low | Open | Multiple |
| #12 | Low | Open | Endpoints |
| #13 | Low | Open | Endpoints |
| #14 | Medium | Open | Endpoints |
| #15 | High | Open | Security |
| #16 | Low | Open | Logging |
| #17 | Low | Open | Architecture |
