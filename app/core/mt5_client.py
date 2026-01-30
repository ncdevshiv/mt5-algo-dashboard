import MetaTrader5 as mt5
import pandas as pd
import asyncio
import logging
from datetime import datetime

# Structured Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("MT5Pro")

class MT5Client:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MT5Client, cls).__new__(cls)
            cls._instance.initialized = False
            cls._instance.magic_number = 234000  # Configurable Magic Number
        return cls._instance

    def connect(self):
        # Even if initialized, check if terminal is still alive
        if self.initialized:
            if mt5.terminal_info() is not None:
                return True
            else:
                print("MT5 Terminal lost. Re-initializing...")
                self.initialized = False

        if not self.initialized:
            if not mt5.initialize():
                print("initialize() failed, error code =", mt5.last_error())
                return False
            self.initialized = True
            print(f"Connected to MT5: {mt5.terminal_info()}")
        return True

    def shutdown(self):
        if self.initialized:
            mt5.shutdown()
            self.initialized = False
            print("MT5 connection shutdown")

    async def get_account_info(self):
        if not await asyncio.to_thread(self.connect):
            return None
        info = await asyncio.to_thread(mt5.account_info)
        if info:
            return info._asdict()
        return None

    async def get_positions(self):
        if not await asyncio.to_thread(self.connect):
            return []
        positions = await asyncio.to_thread(mt5.positions_get)
        if positions is None:
            return []
        return [p._asdict() for p in positions]

    async def get_orders(self):
        if not await asyncio.to_thread(self.connect):
            return []
        orders = await asyncio.to_thread(mt5.orders_get)
        if orders is None:
            return []
        return [o._asdict() for o in orders]

    async def get_visible_symbols(self):
        if not await asyncio.to_thread(self.connect):
            return []
        
        # Get all symbols that are selected in Market Watch
        symbols_info = await asyncio.to_thread(mt5.symbols_get, visible=True)
        if not symbols_info:
            return []
            
        res = []
        for s in symbols_info:
            res.append({
                "name": s.name,
                "bid": s.bid,
                "ask": s.ask,
            })
        return res

    async def get_all_symbols_categorized(self):
        """
        Returns a nested dictionary structure representing the category tree of all symbols.
        Includes recursive counts: { "Forex": { "_total": 50, "_enabled": 10, ... } }
        """
        if not await asyncio.to_thread(self.connect):
            return {}
            
        all_symbols = await asyncio.to_thread(mt5.symbols_get)
        if not all_symbols:
            return {}
            
        tree = {}
        
        def add_to_tree(path_parts, symbol_data):
            current = tree
            for part in path_parts:
                if part not in current:
                    current[part] = {"_total": 0, "_enabled": 0}
                current[part]["_total"] += 1
                if symbol_data['visible']:
                    current[part]["_enabled"] += 1
                current = current[part]
            
            # Use symbol name as key to store leaf data
            current[symbol_data['name']] = {
                "type": "symbol",
                "visible": symbol_data['visible'],
                "description": symbol_data['description']
            }

        for s in all_symbols:
            path_parts = s.path.split('\\')
            add_to_tree(path_parts[:-1], {
                "name": s.name, 
                "visible": s.visible, 
                "description": s.description
            })
            
        return tree

    async def toggle_symbol(self, symbol, enable: bool):
        if not await asyncio.to_thread(self.connect): return False
        return await asyncio.to_thread(mt5.symbol_select, symbol, enable)
    
    async def toggle_category(self, category_name, enable: bool):
        if not await asyncio.to_thread(self.connect): return False
        
        all_symbols = await asyncio.to_thread(mt5.symbols_get)
        if not all_symbols: return False
        
        # This is still a bit heavy, but moving it to thread-executor makes it safe
        def do_toggle():
            count = 0
            for s in all_symbols:
                if category_name in s.path:
                    mt5.symbol_select(s.name, enable)
                    count += 1
            return count
            
        return await asyncio.to_thread(do_toggle)


    async def modify_position(self, ticket, sl, tp):
        if not await asyncio.to_thread(self.connect): return {"error": "MT5 not connected"}
        
        # Check if position exists
        pos = await asyncio.to_thread(mt5.positions_get, ticket=int(ticket))
        if not pos: return {"error": "Position not found"}
        pos = pos[0]

        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": pos.symbol,
            "sl": float(sl),
            "tp": float(tp),
            "position": pos.ticket
        }
        
        result = await asyncio.to_thread(mt5.order_send, request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"Modify Failed: {result.comment}")
            return {"error": f"Modify failed: {result.comment}"}
        
        logger.info(f"Position Modified: {ticket} (SL: {sl}, TP: {tp})")
        return {"status": "success"}

    async def cancel_order(self, ticket):
        if not await asyncio.to_thread(self.connect): return {"error": "MT5 not connected"}
        request = {
            "action": mt5.TRADE_ACTION_REMOVE,
            "order": int(ticket)
        }
        result = await asyncio.to_thread(mt5.order_send, request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"Cancel Failed: {result.comment}")
            return {"error": f"Cancel failed: {result.comment}"}
        
        logger.info(f"Order Cancelled: {ticket}")
        return {"status": "success"}

    async def get_history(self, from_date=None, to_date=None):
        if not await asyncio.to_thread(self.connect): return []
        if from_date is None:
            from_date = datetime(2020, 1, 1) # Default far back
        if to_date is None:
            to_date = datetime.now()
            
        history = await asyncio.to_thread(mt5.history_deals_get, from_date, to_date)
        if history is None: return []
        return [h._asdict() for h in history]

    async def get_symbol_info(self, symbol):
        if not await asyncio.to_thread(self.connect): return None
        info = await asyncio.to_thread(mt5.symbol_info, symbol)
        if info:
            return info._asdict()
        return None

    async def get_tick(self, symbol):
        if not await asyncio.to_thread(self.connect): return None
        tick = await asyncio.to_thread(mt5.symbol_info_tick, symbol)
        if tick:
            return tick._asdict()
        return None

    async def get_rates(self, symbol, timeframe, count):
        if not await asyncio.to_thread(self.connect): return None
        rates = await asyncio.to_thread(mt5.copy_rates_from_pos, symbol, timeframe, 0, count)
        return rates

    async def execute_order(self, symbol, action_type, volume, sl=0, tp=0, price=0, deviation=20, comment="Algo Dashboard"):
        if not await asyncio.to_thread(self.connect): 
            return {"error": "MT5 not connected"}
        
        tick = await asyncio.to_thread(mt5.symbol_info_tick, symbol)
        if not tick:
            return {"error": f"Symbol {symbol} not found"}
        
        # Action Map
        action_map = {
            "buy": mt5.ORDER_TYPE_BUY,
            "sell": mt5.ORDER_TYPE_SELL,
            "buy_limit": mt5.ORDER_TYPE_BUY_LIMIT,
            "sell_limit": mt5.ORDER_TYPE_SELL_LIMIT,
            "buy_stop": mt5.ORDER_TYPE_BUY_STOP,
            "sell_stop": mt5.ORDER_TYPE_SELL_STOP
        }
        
        order_type = action_map.get(action_type.lower())
        if order_type is None: return {"error": "Invalid action type"}

        symbol_info = await asyncio.to_thread(mt5.symbol_info, symbol)
        point = symbol_info.point
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL if "limit" not in action_type and "stop" not in action_type else mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": order_type,
            "price": float(price) if price > 0 else (tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid),
            "sl": float(sl) if sl > 0 else 0.0,
            "tp": float(tp) if tp > 0 else 0.0,
            "deviation": deviation,
            "magic": self.magic_number,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        result = await asyncio.to_thread(mt5.order_send, request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            logger.error(f"Execution Failed: {result.comment} ({result.retcode})")
            return {"error": f"Exec failed: {result.comment} ({result.retcode})"}
        
        logger.info(f"Order Executed: {symbol} {action_type} {volume} @ {result.price}")
        return {
            "status": "success", 
            "ticket": result.order, 
            "price": result.price
        }

    async def close_position(self, ticket_id):
        if not await asyncio.to_thread(self.connect):
            return {"error": "MT5 not connected"}
            
        positions = await asyncio.to_thread(mt5.positions_get, ticket=int(ticket_id))
        if not positions:
            return {"error": "Position not found"}
            
        position = positions[0]
        symbol = position.symbol
        tick = await asyncio.to_thread(mt5.symbol_info_tick, symbol)
        if not tick:
            return {"error": "Symbol tick not available"}
            
        order_type = mt5.ORDER_TYPE_SELL if position.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
        price = tick.bid if position.type == mt5.ORDER_TYPE_BUY else tick.ask
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": position.volume,
            "type": order_type,
            "position": position.ticket,
            "price": price,
            "deviation": 20,
            "magic": position.magic, # Keep same magic
            "comment": "Close Position",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        result = await asyncio.to_thread(mt5.order_send, request)
        if result.retcode != mt5.TRADE_RETCODE_DONE:
             logger.error(f"Close Failed: {result.comment}")
             return {"error": f"Close failed: {result.comment}"}
             
        logger.info(f"Position Closed: {ticket_id}")
        return {"status": "success", "closed_ticket": result.order}

mt5_client = MT5Client()
