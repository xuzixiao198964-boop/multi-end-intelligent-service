"""
OKX API客户端
"""
import ccxt
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import time

class OKXClient:
    """OKX交易所API客户端"""
    
    def __init__(self, api_key: str, secret_key: str, passphrase: str, sandbox: bool = False):
        """
        初始化OKX客户端
        
        Args:
            api_key: API密钥
            secret_key: 密钥
            passphrase: 密码短语
            sandbox: 是否使用沙箱环境
        """
        self.exchange = ccxt.okx({
            'apiKey': api_key,
            'secret': secret_key,
            'password': passphrase,
            'sandbox': sandbox,
            'enableRateLimit': True,
        })
    
    def get_candles(self, inst_id: str, bar: str, limit: int = 200) -> pd.DataFrame:
        """
        获取K线数据
        
        Args:
            inst_id: 交易对，如 ETH-USDT-SWAP
            bar: K线周期，如 5m, 1H, 1D
            limit: 获取数量，默认200
            
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        try:
            # 转换周期格式
            timeframe = self._convert_timeframe(bar)
            
            # 获取K线数据
            ohlcv = self.exchange.fetch_ohlcv(inst_id, timeframe, limit=limit)
            
            # 转换为DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
            df = df.sort_values('timestamp').reset_index(drop=True)
            
            return df
            
        except Exception as e:
            print(f"获取K线数据失败: {e}")
            return pd.DataFrame()
    
    def _convert_timeframe(self, bar: str) -> str:
        """转换周期格式"""
        timeframe_map = {
            '5m': '5m',
            '15m': '15m',
            '30m': '30m',
            '1H': '1h',
            '2H': '2h',
            '4H': '4h',
            '6H': '6h',
            '12H': '12h',
            '1D': '1d',
            '2D': '2d',
            '5D': '5d',
            '1W': '1w',
            '1M': '1M',
        }
        return timeframe_map.get(bar, bar)
    
    def get_balance(self) -> Dict:
        """
        获取账户余额
        
        Returns:
            账户余额信息
        """
        try:
            balance = self.exchange.fetch_balance()
            return balance
        except Exception as e:
            print(f"获取账户余额失败: {e}")
            return {}
    
    def get_positions(self, inst_id: Optional[str] = None) -> List[Dict]:
        """
        获取持仓信息
        
        Args:
            inst_id: 交易对，None表示获取所有持仓
            
        Returns:
            持仓列表
        """
        try:
            positions = self.exchange.fetch_positions([inst_id] if inst_id else None)
            # 过滤掉持仓为0的
            active_positions = [pos for pos in positions if float(pos.get('contracts', 0)) != 0]
            return active_positions
        except Exception as e:
            print(f"获取持仓信息失败: {e}")
            return []
    
    def place_order(self, inst_id: str, side: str, amount: float, 
                   price: Optional[float] = None, order_type: str = 'market',
                   stop_loss: Optional[float] = None, take_profit: Optional[float] = None) -> Dict:
        """
        下单
        
        Args:
            inst_id: 交易对
            side: 方向 'buy' 或 'sell'
            amount: 数量
            price: 价格（限价单需要）
            order_type: 订单类型 'market' 或 'limit'
            stop_loss: 止损价格
            take_profit: 止盈价格
            
        Returns:
            订单信息
        """
        try:
            params = {}
            if stop_loss:
                params['stopLoss'] = stop_loss
            if take_profit:
                params['takeProfit'] = take_profit
            
            if order_type == 'market':
                order = self.exchange.create_market_order(inst_id, side, amount, params=params)
            else:
                order = self.exchange.create_limit_order(inst_id, side, amount, price, params=params)
            
            return order
            
        except Exception as e:
            print(f"下单失败: {e}")
            return {}
    
    def close_position(self, inst_id: str, side: Optional[str] = None) -> Dict:
        """
        平仓
        
        Args:
            inst_id: 交易对
            side: 方向 'buy' 或 'sell'，None表示平所有持仓
            
        Returns:
            订单信息
        """
        try:
            positions = self.get_positions(inst_id)
            if not positions:
                return {'status': 'no_position'}
            
            result = []
            for pos in positions:
                pos_side = 'sell' if pos['side'] == 'long' else 'buy'
                amount = abs(float(pos['contracts']))
                order = self.place_order(inst_id, pos_side, amount, order_type='market')
                result.append(order)
            
            return {'status': 'closed', 'orders': result}
            
        except Exception as e:
            print(f"平仓失败: {e}")
            return {}
