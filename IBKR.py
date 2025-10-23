
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional, List
import time
import logging
import requests

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)



class IBKRError(Exception):
    """Generic IBKR client error."""


class IBKRRequestError(IBKRError):
    """Raised when an HTTP request to IBKR fails with non-2xx status."""





@dataclass
class Order:
    symbol: str
    qty: float
    side: str 
    order_type: str = "MKT" 
    price: Optional[float] = None
    time_in_force: str = "DAY"

    def to_payload(self) -> Dict[str, Any]:
        payload = {
            "symbol": self.symbol,
            "qty": self.qty,
            "side": self.side,
            "type": self.order_type,
            "time_in_force": self.time_in_force,
        }
        if self.price is not None:
            payload["price"] = self.price0
        return payload


@dataclass
class AccountSummary:
    account_id: str
    currency: str
    net_liquidation: float
    available_cash: Optional[float] = None


class IBKRClient:
 

    def __init__(
        self,
        base_url,
        api_key,
        timeout: int = 10,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
    ) -> None:
        self.apikey=None
        self.base_url = base_url
        self.session = requests.Session()
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff

        if api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.apikey}"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/') }"

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = self._url(path)
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.debug("%s %s (attempt %d)", method, url, attempt)
                resp = self.session.request(method, url, timeout=self.timeout,verify=False, **kwargs)
                print(resp.url)
                print(resp.status_code)
                print(resp.text,'response text ,,,,,,,,,,,,,,,,,')
                if 200 <= resp.status_code < 300:
                    if resp.headers.get("content-type", "").startswith("application/json"):
                        return resp.json()
                    return resp.text
                return None
                # non-2xx
                # raise IBKRRequestError(
                #     f"{method} {url} returned {resp.status_code}: {resp.text}"
                # )
            except (requests.RequestException, IBKRRequestError) as exc:
                last_exc = exc
                logger.warning("Request failed (%s). attempt=%d/%d", exc, attempt, self.max_retries)
                if attempt < self.max_retries:
                    time.sleep(self.retry_backoff * attempt)
                else:
                    logger.error("Giving up after %d attempts", attempt)
        raise last_exc or IBKRError("Unknown request failure")

    def reauthenticate(self) -> Any:
        return self._request("GET", "/iserver/reauthenticate")  

    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        
        payload = {"username": username, "password": password}
        resp = self._request("POST", "/auth/login", json=payload,verify=False)
        token = None
        if isinstance(resp, dict):
            token = resp.get("access_token") or resp.get("token")
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})
        return resp
    
    def authenticatestatus(self) -> Any:
        return self._request("POST", "/iserver/auth/status")



    def logout(self) -> Any:
        return self._request("POST", "/auth/logout")

    def get_account_summary(self, account_id: str) -> AccountSummary:
        data = self._request("GET", f"/portfolio/{account_id}/summary")
       
        if data:
            return data
        return None

    def get_positions(self, account_id: str) -> List[Dict[str, Any]]:
        
        return self._request("GET", f"/portfolio/{account_id}/positions")

    # --- orders ---
    def place_order(self, account_id: str, order: Order) -> Dict[str, Any]:
        self.reauthenticate()
        self.getbrokerper()

        print(order)
        # {'orders': [{'acctId': 'U21124934', 'conid': '208813720', 'secType': 'STK', 'orderType': 'LMT', 'isSingleGroup': True, 'outsideRTH': True, 'price': 0.0, 'side': 'BUY', 'tif': 'DAY', 'referrer': 'QuickTrade', 'quantity': '1', 'useAdaptive': True, 'isCcyConv': True}]}
# {'orders': [{'acctId': 'U21124934', 'conid': 208813720, 'secType': 'STK', 'orderType': 'MKT', 'side': 'BUY', 'tif': 'DAY', 'quantity': 1}]}
        data =self.get_market_quote(order['tradingsymbol'],order['instrument'])
        print(order)
        if order['ordertype'].upper()=="MARKET":
            payload= {"orders": [
                    {
                    "acctId": account_id,
                    "conid": int(data[0]['conid']),
                    "secType": data[0]['secType'],
                    "orderType": "MKT",
                    "side": order['transactiontype'],       #must be BUY or SELL
                    "tif": "DAY",
                    "quantity": int(order['quantity'])
                    }
                ]
                }
        else:
            payload = {
                "orders": [{
                    "acctId": account_id,
                    "conid": int(data[0]['conid']),
                    "secType":data[0]['secType'],
                    "orderType": 'LMT' ,#if  order['ordertype']=='LIMIT' else 'MKT',
                    "isSingleGroup": True,
                    "outsideRTH": True,
                    "price": order['ltp'],
                    "side": order['transactiontype'],
                    "tif": "DAY",
                    "referrer": "QuickTrade",
                    "quantity": int(order['quantity']),
                    "useAdaptive": True,
                    "isCcyConv": True,
                    }
                ]}
        
        

        print(payload)
        return self._request("POST", f"/iserver/account/{account_id}/orders", json=payload)
        
        
        # {
        #     "accountId":account_id,
        #     "orders":{
        #     "conid": data[0]['conid'],
        #     "orderType":'LMT' if  order['ordertype']=='LIMIT' else 'MKT',
        #     "price": order['ltp'],
        #     "side": order['transactiontype'],
        #     "quantity": order['quantity'],
        #     "tif": "DAY",
        #     "outsideRTH": True,
        #     "useAdaptive": True,
        #     "isCcyConv": False
        # }}


    def getbrokerper(self):

        return self._request('GET','/iserver/auth/ssodh/init',params={})


    def get_trades(self, account_id: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        self.reauthenticate()
        params = {"status": status} if status else None
        return self._request("GET", f"/iserver/account/trades", params={})

    def get_orders(self, account_id: Optional[str] = None) -> List[Dict[str, Any]]:
        self.reauthenticate()
        self.getbrokerper()
    

        return self._request("GET", f"/iserver/account/{account_id}/orders") 


    def cancel_order(self, account_id: str, order_id: str) -> Dict[str, Any]:
        return self._request("DELETE", f"/iserver/account/{account_id}/orders/{order_id}")

    # --- market data ---

    def modify_order(self, account_id: str, order_id: str, order: Order) -> Dict[str, Any]:
        payload = order.to_payload()
        return self._request("POST", f"/iserver/account/{account_id}/orders/{order_id}", json=payload)
    
    def single_order_status(self, account_id: str, order_id: str) -> Dict[str, Any]:
        return self._request("GET", f"/iserver/account/{account_id}/orders/{order_id}")
    
    def get_market_quote(self, symbol: str,instrument:str) -> Dict[str, Any]:
        instruments='STK' if instrument =='EQ' else 'OPT'
        payload={
            "symbol": symbol,
            "name": True,
            "secType":instruments }
        return self._request("POST", f"/iserver/secdef/search",json=payload)

    def get_historical(self, symbol: str, start: str, end: Optional[str] = None, timeframe: str = "1D") -> Any:
        params = {"start": start, "timeframe": timeframe}
        if end:
            params["end"] = end
        return self._request("GET", f"/market/historical/{symbol}", params=params)


if __name__ == "__main__":
    pass
    # Example usage (won't be executed on import). Replace base_url with your gateway.
    # accountid= 'U21124934'
    client = IBKRClient(base_url="https://localhost:5000/v1/api", api_key=None)
    # client.reauthenticate()
    # client.authenticatestatus()
    # client.get_trades()
    session = requests.Session()
    base_url = "https://localhost:5000"
    response=session.get(f"{base_url}/v1/api/iserver/reauthenticate", verify=False)
    response=session.get(f"{base_url}/v1/api/iserver/auth/ssodh/init", verify=False)

      
    print(response.url)
    
    print(response.status_code)

    print(response.text)
    response = session.post(f"{base_url}/v1/api/iserver/auth/status",timeout=20,verify=False)
    print(response.url)
    
    print(response.status_code)

    print(response.text)
    # response= client.get_trades()
    # print("IBKRClient created; configure and call methods as needed.")
    response = session.get(f"{base_url}/v1/api/one/user",timeout=20,verify=False)
    print(response.url)
    print(response.status_code)

    print(response.text)

    # # response= session.get(f'{base_url}/v1/api/portfolio/{accountid}/summary',timeout=20,verify=False)
    # # print(response.url,response.status_code)
    # # print(response.text)
    # # print('.>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>')
    # # # response = session.post(f"{base_url}/v1/api/sso/validate",timeout=20,verify=False)

    # print(response.url)
    # print(response.text)

 
    # response = session.post(f"{base_url}/v1/api/portfolio/{accountid}/positions",timeout=20,verify=False)
    # print(response.url,response.status_code)
    # print(response.text)
    # # response = session.post(f"{base_url}/v1/api/iserver/account/{accountid}/orders",timeout=20,verify=False)
    # # print(response.url,response.status_code)
    # # print(response.text)

    # response = session.get(f"{base_url}/v1/api/iserver/account/trades",timeout=20,verify=False)
    # print(response.url)
    # print(response.status_code)
    # print(response.text)    

    # print(response.url)
    # print(response.text)
    # print(response.status_code)


