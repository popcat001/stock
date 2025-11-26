import numpy as np
import pandas as pd
import logging
import requests
import os
import base64
import datetime
import threading
import time

# https://pythonassets.com/posts/executing-code-every-certain-time/
# https://stackoverflow.com/questions/22460339/python-function-in-class-that-fires-off-every-n-seconds


"""
Module: cs_utils.py
Description: Utility functions for stock analysis
Author: [Xiang Wu]
Date: [Apr 18, 2024]
"""

Logger = logging.getLogger(__name__)
Logger.info("cs_utils.py loaded")

from dotenv import load_dotenv
load_dotenv('./charles_schwab_credential.txt', override=True)

appKey = os.getenv("appKey")
appSecret = os.getenv("appSecret")
callbackUrl = os.getenv("callbackUrl")
refresh_token = os.getenv("refresh_token")

trader_url = "https://api.schwabapi.com/trader/v1"
mkt_url = "https://api.schwabapi.com/marketdata/v1"

# Refresh the access token
def refresh_access_token():
    data = {'grant_type': 'refresh_token', 'refresh_token': refresh_token}
    headers = {'Authorization': f'Basic {base64.b64encode(bytes(f"{appKey}:{appSecret}", "utf-8")).decode("utf-8")}', 'Content-Type': 'application/x-www-form-urlencoded'}
    response = requests.post('https://api.schwabapi.com/v1/oauth/token', headers=headers, data=data)
    if response.ok:
        access_token_tmp = response.json()['access_token']
        access_token_generation_time = datetime.datetime.now()
        Logger.info(f"Access token generated at {access_token_generation_time}")
        return access_token_tmp
    else:
        errorMessage = "Failed to refresh the access token, maybe the refresh token is expired or invalid. Please check the refresh token."
        Logger.error(errorMessage)
        raise Exception(errorMessage)

# marketing data api
def getQuote(symbol, access_token):
    response = requests.get(f'{mkt_url}/quotes', headers={'Authorization': f'Bearer {access_token}'}, params={'symbols':symbol,'fields':'quote'})
    if response.ok:
        return response.json()[symbol]['quote']['lastPrice']
    else:
        errorMessage = f"Failed to get quote for {symbol}, might need to refresh the access token"
        Logger.error(errorMessage)
        raise Exception(errorMessage)

# Order class, Deprecated (Now using pandas df to store orders)
class Order:
    def __init__(self, orderID, assetType, action, symbol, quantity, orderType, orderStatus, enteredTime):
        self.orderID = orderID
        self.assetType = assetType
        self.action = action
        self.symbol = symbol
        self.quantity = quantity
        self.orderType = orderType
        self.orderStatus = orderStatus
        self.enteredTime = enteredTime
    def __str__(self):
        return f"Order ID: {self.orderID}, Asset Type: {self.assetType}, Action: {self.action}, Symbol: {self.symbol}, Quantity: {self.quantity}, Order Type: {self.orderType}, Order Status: {self.orderStatus}, Entered Time: {self.enteredTime}"
    
# Account class
class Account:
    def __init__(self) -> None:
        self.accountNumber = None
        self.accountNumberEncrypted = None
        self.positions = {}
        self.orders = None # A pandas df to store all orders
        self.access_token = refresh_access_token()
        self._thread = threading.Thread(target=self.token_loop)
        self._thread.start()
        self.get_account_number() # get account number and encrypted account number
        self.get_account_positions() # get account positions

    # generate access token every 30 minutes (using thread)
    def token_loop(self):
        while True:
            time.sleep(30*60-10)
            self.access_token = refresh_access_token()

    # Account numbers in plain text cannot be used outside of headers or request/response bodies. As the first step consumers must invoke this service to retrieve the list of plain text/encrypted value pairs, and use encrypted account values for all subsequent calls for any accountNumber request.
    def get_account_number(self):
        response = requests.get(f'{trader_url}/accounts/accountNumbers', headers={'Authorization': f'Bearer {self.access_token}'})
        self.accountNumber = response.json()[0]['accountNumber']
        self.accountNumberEncrypted = response.json()[0]['hashValue']

    # get account positions (all symbols and quantities in the account)
    # Remember to call this function after placing an order
    def get_account_positions(self):
        self.positions = {}
        response = requests.get(f'{trader_url}/accounts', headers={'Authorization': f'Bearer {self.access_token}'}, params={'fields': 'positions'})
        if response.ok:
            for pos in response.json()[0]['securitiesAccount']['positions']:
                self.positions[pos['instrument']['symbol']] = pos['longQuantity']

    # get position of a symbol in the account
    def get_position(self, symbol):
        if symbol in self.positions:
            return self.positions[symbol]
        else:
            return 0

    # place an order in the account
    def placeOrder(self, symbol, quantity, action, orderType='MARKET'):
        """
        Places an order in the account.

        Parameters:
            symbol (str): The symbol of the stock.
            quantity (int): The quantity of the stock.
            action (str): The action of the order, either 'BUY' or 'SELL'.
            orderType (str): The type of the order, either 'MARKET' or 'LIMIT'.
        """
        orderObject = {'session': 'NORMAL',
                    'duration': 'DAY',
                    'orderType': orderType,
                    'orderStrategyType': 'SINGLE',
                    'orderLegCollection': [{'instruction': action,
                                            'quantity': quantity, 
                                            'instrument': {'symbol': symbol, 'assetType': "EQUITY"}
                                            }]
        }

        response = requests.post(f'{trader_url}/accounts/{self.accountNumberEncrypted}/orders', 
                                headers={'Authorization': f'Bearer {self.access_token}'}, 
                                params={'accountNumber': self.accountNumberEncrypted},
                                json=orderObject)
        if response.ok:
            Logger.info(f'{action} Order placed successfully')
            print(f'{action} Order placed successfully')
    
    # get order by order id
    def get_order(self, order_id = 0):
        response = requests.get(f'{trader_url}/accounts/{self.accountNumberEncrypted}/orders/{order_id}', 
                         headers={'Authorization': f'Bearer {self.access_token}'}, 
                         params={'accountNumber': self.accountNumberEncrypted, 'orderId': order_id}
                        )
        return response.json()
    
    # get all orders within a time range
    def get_all_orders(self, start_time, end_time): # start_time: '2024-03-16T09:44:30Z', end_time: '2024-04-22T09:44:30Z'
        """
        Retrieves all orders for a given account within a time range.
        
        Parameters: 
            start_time (str): The start time of the time range.
            end_time (str): The end time of the time range.
        
        Returns:
        """
        # Get all orders for a given account within a time range
        response = requests.get(f'{trader_url}/accounts/{self.accountNumberEncrypted}/orders', 
                                headers={'Authorization': f'Bearer {self.access_token}'}, 
                                params={'accountNumber': self.accountNumberEncrypted, 'fromEnteredTime': start_time, 'toEnteredTime': end_time}  
                                )
        if response.ok:
            if len(response.json()) > 0:
                tmp = pd.DataFrame(response.json())
                keepCol = ['orderId', 'orderType', 'status', 'enteredTime', 'closeTime', 'orderLegCollection']
                tmp2 = tmp[keepCol].copy()

                tmp2['assetType'] = tmp2['orderLegCollection'].apply(lambda x: x[0]['instrument']['assetType'])
                tmp2['action'] = tmp2['orderLegCollection'].apply(lambda x: x[0]['instruction'])
                tmp2['symbol'] = tmp2['orderLegCollection'].apply(lambda x: x[0]['instrument']['symbol'])
                tmp2['quantity'] = tmp2['orderLegCollection'].apply(lambda x: x[0]['quantity'])
                self.orders = tmp2.drop(columns=['orderLegCollection'])
            else:
                self.orders = pd.DataFrame()
                Logger.info(f'No orders found within the time range')
