from web3 import Web3
from config import w3_http, PRIVATE_KEY, ACCOUNT
from contract import get_contract

def _eip1559_fees(multiplier: float = 2.0):
    latest = w3_http.eth.get_block("latest")
    base_fee = latest.get("baseFeePerGas", 0)
    if base_fee == 0:
        gp = w3_http.eth.gas_price
        return {"gasPrice": gp}
    max_fee = int(base_fee * multiplier) + w3_http.to_wei(1, "gwei")
    max_priority = w3_http.to_wei(1, "gwei")
    return {"maxFeePerGas": max_fee, "maxPriorityFeePerGas": max_priority}

def _build_and_send(func):
    tx_args = {
        "from": ACCOUNT,
        "nonce": w3_http.eth.get_transaction_count(ACCOUNT),
        "chainId": w3_http.eth.chain_id,
    }
    tx_args.update(_eip1559_fees())
    try:
        tx_args["gas"] = int(func.estimate_gas({"from": ACCOUNT}) * 1.2)
    except Exception:
        tx_args["gas"] = 500_000

    tx = func.build_transaction(tx_args)
    signed = w3_http.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3_http.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3_http.eth.wait_for_transaction_receipt(tx_hash)
    return {
        "txHash": tx_hash.hex(),
        "status": receipt.status,
        "gasUsed": receipt.gasUsed,
        "blockNumber": receipt.blockNumber,
    }

def add_task(title: str, priority: int):
    c = get_contract(w3_http)
    func = c.functions.addTask(title, int(priority))
    return _build_and_send(func)

def update_task(task_id: int, new_title: str, new_priority: int):
    c = get_contract(w3_http)
    func = c.functions.updateTask(int(task_id), new_title, int(new_priority))
    return _build_and_send(func)

def set_status(task_id: int, new_status: int):
    c = get_contract(w3_http)
    func = c.functions.setStatus(int(task_id), int(new_status))
    return _build_and_send(func)

def delete_task(task_id: int):
    c = get_contract(w3_http)
    func = c.functions.deleteTask(int(task_id))
    return _build_and_send(func)

if __name__ == "__main__":
    print("Add:", add_task("First task", 3))
    print("Update:", update_task(0, "First task (edited)", 4))
    print("Status:", set_status(0, 2))
    print("Delete:", delete_task(0))
