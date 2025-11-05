import os
from pathlib import Path
from dotenv import load_dotenv
from web3 import Web3

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

RPC_HTTP = os.environ["RPC_HTTP"]
RPC_WSS = os.getenv("RPC_WSS")
PRIVATE_KEY = os.environ["PRIVATE_KEY"]
ACCOUNT = Web3.to_checksum_address(os.environ["ACCOUNT"])
CONTRACT_ADDRESS = Web3.to_checksum_address(os.environ["CONTRACT_ADDRESS"])

w3_http = Web3(Web3.HTTPProvider(RPC_HTTP))
if not w3_http.is_connected():
    raise RuntimeError("Can't connect to RPC HTTP")

w3_wss = None
if RPC_WSS:
    w3_wss = Web3(Web3.LegacyWebSocketProvider(RPC_WSS))
