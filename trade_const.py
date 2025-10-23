import yaml
import os 
import time
import sys
from IBKR import IBKRClient
import requests
import logging
import traceback
import pathlib
import jwt


client = IBKRClient(base_url="https://localhost:5000/v1/api", api_key=None)
version = "1.01.1"
start_time = time.strftime("%Y%m%d-%H%M%S")
logging.basicConfig(filename=f'log/forsuretrader{version}_{start_time}.log', encoding='utf-8', level=logging.INFO, format='%(levelname)s | %(asctime)s | %(name)s | %(threadName)s | %(message)s')
cwd= pathlib.Path(__file__).parent.absolute()
cwd= os.path.normpath(cwd)
print(cwd,"current working directory") 
def read_liscense_key():
    try:
        with open(cwd+"/config/liscense_key.txt", "r") as f:
            authkey = f.read().strip()
            if not authkey:
                logging.error("Liscense key file is empty.")
                return None
            decodedata= jwt.JWT().decode(authkey, do_verify=False)
            print(decodedata)
            return decodedata
    except Exception as e:
        logging.error(f"Error reading liscense key: {str(e)}")
        logging.error(traceback.format_exc())   
        return None
   
account_data= read_liscense_key()
print(account_data,"account_data from liscense key file")

def server_start(start_time):
    cd= os.getcwd()
    print(cd,"current directory")
    os.system(cd+'/start_gateway.bat')  # Example command to run a batch file
    time.sleep(5)  # Wait for the server to start
    sys.stdout.write(f"IBKR Server started at {start_time}\n")

def getorderstatus_data():
    data =client.get_trades()
    if data is None or len(data)==0:
        data = [
            {
                "execution_id": "string",
                "symbol": "string",
                "side": "B",
                "order_description": "string",
                "trade_time": "string",
                "trade_time_r": 0,
                "size": "string",
                "price": "string",
                "order_ref": "string",
                "submitter": "string",
                "exchange": "string",
                "commission": 0,
                "net_amount": 0,
                "account": "string",
                "acountCode": "string",
                "company_name": "string",
                "contract_description_1": "FB Stock (NASDAQ.NMS)",
                "sec_type": "STK, FUT, OPT",
                "conid": "string",
                "conidex": "string",
                "position": "string",
                "clearing_id": "string",
                "clearing_name": "string",
                "liquidation_trade": 0
            }]
        return data
    return data

def submitdata(data,endpoint):
    CONNECT= None

    with open(cwd+"/config/connection.yaml", "r") as f:
        try:
            CONNECT = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            print(exc)
    print(CONNECT)
    if CONNECT is None:
        return
    url = CONNECT['connect']['BACKEND_URL']
    print(url)
    with open(cwd+"/config/liscense_key.txt", "r") as f:
        liscense_key = f.read().strip()
    print(liscense_key)

    payload = {
        "AUTH_KEY": liscense_key,
        "data": data
    }
    try:
        response = requests.post(url+endpoint, json=payload)
        print(response.status_code)
        print(response.text)
    except requests.RequestException as e:
        print(f"Error during request: {e}")

def getdata(data,endpoint):
    CONNECT= None
    with open(cwd+"/config/connection.yaml", "r") as f:
        try:
            CONNECT = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            print(exc)
    print(CONNECT)
    if CONNECT is None:
        return
    url = CONNECT['connect']['BACKEND_URL']
    print(url)
    with open(cwd+"/config/liscense_key.txt", "r") as f:
        liscense_key = f.read().strip()
    print(liscense_key)

    payload = {
        "AUTH_KEY": liscense_key,
        "data": data
    }
    try:
        response = requests.get(url+endpoint, params=payload)
        print(response.status_code)
        print(response.text)
        return response.json()
    except requests.RequestException as e:
        print(f"Error during request: {e}")
        return None


def orderdata():
    try:

        data =client.get_trades(account_data['accountno'])
        if data is not None and len(data)>0:
            submitdata(data,"api/v1/ibkr/orderdata")
        return data
    except Exception as e:
        logging.error(f"Error in orderdata: {str(e)}")
        logging.error(traceback.format_exc())
        return None
def positiondata():
    try:

        data =client.get_positions(account_data['accountno'])
        if data is not None and len(data)>0:
            submitdata(data,"api/v1/ibkr/positiondata")
        return data
    
    except Exception as e:
        logging.error(f"Error in positiondata: {str(e)}")
        logging.error(traceback.format_exc())
        return None
def holdingsdata():
    try:

        data =client.get_holdings(account_data['accountno'])
        if data is not None and len(data)>0:
            submitdata(data,"api/v1/ibkr/holdingsdata")
        return data
        
    except Exception as e:
        logging.error(f"Error in holdingsdata: {str(e)}")
        logging.error(traceback.format_exc())   
        return None
def getorderrequest():
    try:

        data = getdata({}, "api/v1/ibkr/getorderrequest")
        
        return data
    except Exception as e:
        logging.error(f"Error in getorderrequest: {str(e)}")
        logging.error(traceback.format_exc())   
        return None

def getfund():
    try:

        data = client.get_account_summary(account_data['accountno'])
    
        if data is not None :
            submitdata(data,"api/v1/ibkr/getfund")
     
    
        return data
    
    except Exception as e:
        logging.error(f"Error in getfund: {str(e)}")
        logging.error(traceback.format_exc())   
        return None

def checkconnection():
    try:

        data = client.authenticatestatus()
        if data is not None and data.get("authenticated", False) and data.get('connected', False):
            return True
        return False
    
    except Exception as e:
        logging.error(f"Error in checkconnection: {str(e)}")
        logging.error(traceback.format_exc())   
        return False


def sendlog():
    try:
        version = "1.01.1"
        start_time = time.strftime("%Y%m%d")

        # Construct log file path
        log_path = f'log/forsuretrader{version}_{start_time}.log'

        # Check if log file exists
        if not os.path.exists(log_path):
            logging.warning(f"Log file not found: {log_path}")
            return None

        # Read log file contents
        with open(log_path, 'r', encoding='utf-8') as f:
            log_data = f.read()

        # Prepare payload
        payload = {
            "filename": os.path.basename(log_path),
            "content": log_data
        }

        submitdata(payload, "/api/v1/ibkr/forlogs")

    except Exception as e:
        logging.error(f"Error in sendlog: {str(e)}")
        logging.error(traceback.format_exc())
        return None
    
    
def reauthenticate():
    try:

        data = client.reauthenticate()
        return data
    
    except Exception as e:
        logging.error(f"Error in reauthenticate: {str(e)}")
        logging.error(traceback.format_exc())   
        return None

def processorderrequest(orderreq):
    try:

        if orderreq is None or len(orderreq)==0:
            return
        
        account_id= orderreq.get("accountnumber")
        order_data= orderreq.get("orders")
        if account_id is None or order_data is None:
            return
        order_response= client.place_order(account_id, order_data)
        logging.info(f"Order placed: {order_response}")
    except Exception as e:
        logging.error(f"Error in processorderrequest: {str(e)}")
        logging.error(traceback.format_exc())   
        return None
# def handle_exception(self, e):
#         def restart():
#             self.app.start_button_clicked()
#             self.app.error_count.set(error_count + 1)
        
       

#         logging.error(e)
#         logging.error(traceback.format_exc())
#         if self.app.get_status(self.start_count):
#             logging.info("Exception handling starts")
#             self.app.stop_button_clicked()
#             self.app.write_to_console("Error occurred and program is stopped. Please check error log for more details.")
            
#             error_count = int(self.app.error_count.get())
#             if error_count < 3:
#                 while self.isTrading :
#                     time.sleep(0.1)
                
                
#                     self.app.write_to_console("Restarting all in 5 seconds...")
#                     log.info("Restarting all  in 5 seconds...")
#                     time.sleep(5)
#                     restart()

# read_liscense_key()

def extract_model_data(event):
    payload = event.get("payload", {})
    payment = payload.get("payment", {}).get("entity", {})
    order = payload.get("order", {}).get("entity", {})

    # Safely extract notes from either payment or order
    notes = payment.get("notes") or order.get("notes") or {}

    return {
        "payment_id": payment.get("id", ""),
        "order_id": payment.get("order_id", "") or order.get("id", ""),
        "amount": (payment.get("amount", 0) or order.get("amount", 0)) / 100,
        "currency": payment.get("currency", "") or order.get("currency", ""),
        "status": payment.get("status", "") or order.get("status", ""),
        "method": payment.get("method", ""),
        "email": payment.get("email", "") or notes.get("email", ""),
        "contact": payment.get("contact", "") or notes.get("phone", ""),
        "fee": payment.get("fee", 0),
        "tax": payment.get("tax", 0),
        "created_at": payment.get("created_at", 0) or order.get("created_at", 0),
        "description": payment.get("description", "") or order.get("description", ""),
        
        "error_code": payment.get("error_code", ""),
        "error_description": payment.get("error_description", ""),
        "error_reason": payment.get("error_reason", ""),
        "error_source": payment.get("error_source", ""),
        "error_step": payment.get("error_step", ""),
        
        "notes": {
            "address": notes.get("address", ""),
            "city": notes.get("city", ""),
            "country": notes.get("country", ""),
            "email": notes.get("email", ""),
            "name": notes.get("name", ""),
            "phone": notes.get("phone", ""),
            "pincode": notes.get("pincode", ""),
            "state": notes.get("state", ""),
            "totalbroker": notes.get("verify_broker", ""),
            "totallot": notes.get("verify_lot", ""),
            "totalamount": (payment.get("amount", 0) or order.get("amount", 0)) / 100,
        },

        "acquirer_data": {
            "auth_code": payment.get("acquirer_data", {}).get("auth_code", ""),
            "rrn": payment.get("acquirer_data", {}).get("rrn", ""),
            "upi_transaction_id": payment.get("acquirer_data", {}).get("upi_transaction_id", ""),
            "bank_transaction_id": payment.get("acquirer_data", {}).get("bank_transaction_id", ""),
        },

        "card": {
            "id": payment.get("card", {}).get("id", ""),
            "last4": payment.get("card", {}).get("last4", ""),
            "network": payment.get("card", {}).get("network", ""),
            "type": payment.get("card", {}).get("type", ""),
            "issuer": payment.get("card", {}).get("issuer", "")
        },

        "upi": {
            "vpa": payment.get("upi", {}).get("vpa", ""),
            "flow": payment.get("upi", {}).get("flow", "")
        }
    }


import json


with open('C:/Users/sumit/Projects/Tradeforsure/v1.01.01/v1.01.01/exampledata.json', 'r') as f:
    data = json.load(f)

extract_model_= extract_model_data(data)
print(extract_model_)