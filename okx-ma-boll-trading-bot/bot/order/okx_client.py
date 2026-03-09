"""
OKX API 客户端封装
"""
import time
import hmac
import base64
import hashlib
import requests
from typing import Dict, List, Optional
from datetime import datetime
import json

from bot.config import OKX_API_KEY, OKX_SECRET_KEY, OKX_PASSPHRASE, OKX_BASE_URL


class OKXClient:
    """OKX API 客户端"""
    
    def __init__(self):
        self.api_key = OKX_API_KEY
        self.secret_key = OKX_SECRET_KEY
        self.passphrase = OKX_PASSPHRASE
        self.base_url = OKX_BASE_URL
        
    def _sign(self, timestamp: str, method: str, request_path: str, body: str = "") -> str:
        """生成签名"""
        message = timestamp + method + request_path + body
        mac = hmac.new(
            bytes(self.secret_key, encoding='utf8'),
            bytes(message, encoding='utf8'),
            digestmod=hashlib.sha256
        )
        return base64.b64encode(mac.digest()).decode()
    
    def _get_headers(self, method: str, request_path: str, body: str = "") -> Dict:
        """获取请求头"""
        timestamp = datetime.utcnow().isoformat()[:-3] + 'Z'
        signature = self._sign(timestamp, method, request_path, body)
        
        return {
            'OK-ACCESS-KEY': self.api_key,
            'OK-ACCESS-SIGN': signature,
            'OK-ACCESS-TIMESTAMP': timestamp,
            'OK-ACCESS-PASSPHRASE': self.passphrase,
            'Content-Type': 'application/json'
        }
    
    def _request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Dict:
        """发送请求"""
        url = f"{self.base_url}{endpoint}"
        body = json.dumps(data) if data else ""
        
        headers = self._get_headers(method, endpoint, body)
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, params=params, timeout=10)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=data, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") == "0":
                return result.get("data", [])
            else:
                raise Exception(f"API Error: {result.get('msg', 'Unknown error')}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def get_candles(self, inst_id: str, bar: str, limit: int = 200) -> List[List]:
        """
        获取K线数据
        GET /api/v5/market/candles
        
        Args:
            inst_id: 交易对，如 ETH-USDT-SWAP
            bar: 周期，如 5m, 1H, 1D
            limit: 返回数量，默认200
            
        Returns:
            K线数据列表，格式: [[ts, open, high, low, close, vol, volCcy, volCcyQuote, confirm]]
        """
        endpoint = "/api/v5/market/candles"
        params = {
            "instId": inst_id,
            "bar": bar,
            "limit": limit
        }
        
        return self._request("GET", endpoint, params=params)
    
    def get_balance(self) -> Dict:
        """
        获取账户余额
        GET /api/v5/account/balance
        
        Returns:
            账户余额信息
        """
        endpoint = "/api/v5/account/balance"
        result = self._request("GET", endpoint)
        return result[0] if result else {}
    
    def get_positions(self, inst_id: str = None) -> List[Dict]:
        """
        获取持仓信息
        GET /api/v5/account/positions
        
        Args:
            inst_id: 交易对，可选
            
        Returns:
            持仓列表
        """
        endpoint = "/api/v5/account/positions"
        params = {}
        if inst_id:
            params["instId"] = inst_id
            
        return self._request("GET", endpoint, params=params)
    
    def place_order(
        self,
        inst_id: str,
        side: str,  # buy or sell
        ord_type: str,  # market, limit
        sz: str,  # 数量
        px: str = None,  # 价格（限价单需要）
        sl_trigger_px: str = None,  # 止损触发价
        sl_ord_px: str = None,  # 止损委托价
        tp_trigger_px: str = None,  # 止盈触发价
        tp_ord_px: str = None,  # 止盈委托价
        td_mode: str = "cross",  # 交易模式：isolated, cross
        pos_side: str = "net"  # 持仓方向：long, short, net
    ) -> Dict:
        """
        下单
        POST /api/v5/trade/order
        
        Args:
            inst_id: 交易对
            side: 买卖方向 buy/sell
            ord_type: 订单类型 market/limit
            sz: 数量
            px: 价格（限价单）
            sl_trigger_px: 止损触发价
            sl_ord_px: 止损委托价
            tp_trigger_px: 止盈触发价
            tp_ord_px: 止盈委托价
            td_mode: 交易模式
            pos_side: 持仓方向
            
        Returns:
            订单信息
        """
        endpoint = "/api/v5/trade/order"
        
        data = {
            "instId": inst_id,
            "tdMode": td_mode,
            "side": side,
            "ordType": ord_type,
            "sz": sz,
            "posSide": pos_side
        }
        
        if px:
            data["px"] = px
            
        if sl_trigger_px:
            data["slTriggerPx"] = sl_trigger_px
            data["slOrdPx"] = sl_ord_px or sl_trigger_px
            
        if tp_trigger_px:
            data["tpTriggerPx"] = tp_trigger_px
            data["tpOrdPx"] = tp_ord_px or tp_trigger_px
        
        return self._request("POST", endpoint, data=data)
    
    def close_position(
        self,
        inst_id: str,
        pos_side: str,  # long or short
        td_mode: str = "cross"
    ) -> Dict:
        """
        平仓
        POST /api/v5/trade/close-position
        
        Args:
            inst_id: 交易对
            pos_side: 持仓方向 long/short
            td_mode: 交易模式
            
        Returns:
            平仓结果
        """
        endpoint = "/api/v5/trade/close-position"
        
        data = {
            "instId": inst_id,
            "tdMode": td_mode,
            "posSide": pos_side
        }
        
        return self._request("POST", endpoint, data=data)
