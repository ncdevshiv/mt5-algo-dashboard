from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

class ActionType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    BUY_LIMIT = "buy_limit"
    SELL_LIMIT = "sell_limit"
    BUY_STOP = "buy_stop"
    SELL_STOP = "sell_stop"

class OrderRequest(BaseModel):
    symbol: str
    action: ActionType
    volume: float = Field(..., gt=0.0)
    price: Optional[float] = 0.0
    sl: Optional[float] = 0.0
    tp: Optional[float] = 0.0
    comment: Optional[str] = "Svelte Dashboard"

class ModifyRequest(BaseModel):
    ticket: int
    sl: float
    tp: float

class CloseRequest(BaseModel):
    ticket: int

class BacktestRequest(BaseModel):
    symbol: str
    timeframe: str = "D1"
    strategy: str = "sma_crossover"
    params: dict = {}

class ToggleRequest(BaseModel):
    symbol: str
    enabled: bool
