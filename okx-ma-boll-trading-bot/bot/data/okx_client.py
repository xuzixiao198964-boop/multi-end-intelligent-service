"""
OKX API客户端
"""
import time
import hmac
import base64
import hashlib
import requests
from typing import Dict, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class OKXClient:
    """OKX API客户端"""
    
    def __init__(self, api_key: str, api_secret: str, api_passphrase: str, sandbox: bool = False):
        self.api_key = api_key
        self.api_secret = api_secret
        self.api_passphrase = api_passphrase
        self.base_url = "https://www.okx.com"
        if sandbox:
            self.base_url = "https://www.okx.com"  # OKX测试环境URL
        
        self.session = requests.Session()
    
    def _generate_signature(self, timestamp: str, method: str, request_path: str, body: str = "") -> str:
        """生成签名"""
        message = timestamp + method + request_path + body
        mac = hmac.new(
            bytes(self.api_secret, encoding='utf8'),
            bytes(message, encoding='utf8'),
            digestmod=hashlib.sha256
        )
        return base64.b64encode(mac.digest()).decode()
    
    def _get_headers(self, method: str, request_path: str, body: str = "") -> Dict[str, str]:
        """获取请求头"""
        # OKX API要求时间戳格式为 ISO 8601，例如: 2020-12-08T09:08:57.715Z
        timestamp = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        signature = self._generate_signature(timestamp, method, request_path, body)
        
        return {
            'OK-ACCESS-KEY': self.api_key,
            'OK-ACCESS-SIGN': signature,
            'OK-ACCESS-TIMESTAMP': timestamp,
            'OK-ACCESS-PASSPHRASE': self.api_passphrase,
            'Content-Type': 'application/json'
        }
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, data: Optional[Dict] = None) -> Dict:
        """发送请求"""
        url = f"{self.base_url}{endpoint}"
        
        body = ""
        if data:
            import json
            body = json.dumps(data)
        
        headers = self._get_headers(method, endpoint, body)
        
        try:
            if method == "GET":
                response = self.session.get(url, headers=headers, params=params, timeout=10)
            elif method == "POST":
                response = self.session.post(url, headers=headers, json=data, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            if result.get("code") != "0":
                logger.error(f"OKX API Error: {result}")
                raise Exception(f"OKX API Error: {result.get('msg', 'Unknown error')}")
            
            return result.get("data", [])
        except Exception as e:
            logger.error(f"Request failed: {e}")
            raise
    
    def get_candles(self, inst_id: str, bar: str, limit: int = 200) -> List[List]:
        """
        获取K线数据
        GET /api/v5/market/candles
        
        Args:
            inst_id: 交易对，如 ETH-USDT-SWAP
            bar: K线周期，如 5m, 15m, 1H, 1D等
            limit: 返回数量，最大200
        
        Returns:
            K线数据列表，格式: [[ts, open, high, low, close, vol, volCcy, volCcyQuote, confirm]]
        """
        endpoint = "/api/v5/market/candles"
        params = {
            "instId": inst_id,
            "bar": bar,
            "limit": min(limit, 200)
        }
        
        data = self._request("GET", endpoint, params=params)
        
        # 反转数据，使最新的在最后
        if data:
            return list(reversed(data))
        return []
    
    def get_balance(self) -> Dict:
        """
        获取账户余额
        GET /api/v5/account/balance
        """
        endpoint = "/api/v5/account/balance"
        data = self._request("GET", endpoint)
        
        if data:
            return data[0]
        return {}
    
    def get_positions(self, inst_id: Optional[str] = None) -> List[Dict]:
        """
        获取持仓信息
        GET /api/v5/account/positions
        
        Args:
            inst_id: 可选，指定交易对
        """
        endpoint = "/api/v5/account/positions"
        params = {}
        if inst_id:
            params["instId"] = inst_id
        
        return self._request("GET", endpoint, params=params)
    
    def place_order(self, inst_id: str, side: str, sz: str, ord_type: str = "market", 
                   px: Optional[str] = None, sl_trigger_px: Optional[str] = None,
                   sl_ord_px: Optional[str] = None, tp_trigger_px: Optional[str] = None,
                   tp_ord_px: Optional[str] = None, leverage: Optional[str] = None) -> Dict:
        """
        下单
        POST /api/v5/trade/order
        
        Args:
            inst_id: 交易对
            side: buy/sell
            sz: 数量
            ord_type: market/limit
            px: 价格（限价单需要）
            sl_trigger_px: 止损触发价
            sl_ord_px: 止损委托价
            tp_trigger_px: 止盈触发价
            tp_ord_px: 止盈委托价
            leverage: 杠杆倍数
        """
        endpoint = "/api/v5/trade/order"
        
        order_data = {
            "instId": inst_id,
            "tdMode": "cross",  # 全仓模式
            "side": side,
            "ordType": ord_type,
            "sz": sz
        }
        
        if px and ord_type == "limit":
            order_data["px"] = px
        
        if leverage:
            order_data["lever"] = leverage
        
        # 止损止盈
        if sl_trigger_px:
            order_data["slTriggerPx"] = sl_trigger_px
            order_data["slOrdPx"] = sl_ord_px or sl_trigger_px
        
        if tp_trigger_px:
            order_data["tpTriggerPx"] = tp_trigger_px
            order_data["tpOrdPx"] = tp_ord_px or tp_trigger_px
        
        result = self._request("POST", endpoint, data=order_data)
        
        if result:
            return result[0]
        return {}
