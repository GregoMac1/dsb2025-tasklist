import json
from pathlib import Path
from web3 import Web3
from config import w3_http, CONTRACT_ADDRESS

def _load_abi():
    abi_path = Path(__file__).resolve().parents[2] / "abi" / "TaskList.json"
    with open(abi_path, "r", encoding="utf-8") as f:
        return json.load(f).get("abi")

def get_contract(w3=None):
    w3 = w3 or w3_http
    return w3.eth.contract(address=CONTRACT_ADDRESS, abi=_load_abi())
