from typing import Optional, Dict, Any, List
from web3 import Web3
from config import w3_http, ACCOUNT
from contract import get_contract

STATUS = {
    "pending": 0,
    "inprogress": 1,
    "completed": 2,
}

def _status_name(v: int) -> str:
    return {0: "Pending", 1: "InProgress", 2: "Completed"}.get(v, f"Unknown({v})")

def _task_tuple_to_dict(t) -> Dict[str, Any]:
    return {
        "id": int(t[0]),
        "title": t[1],
        "priority": int(t[2]),
        "status": int(t[3]),
        "statusName": _status_name(int(t[3])),
        "createdAt": int(t[4]),
        "exists": bool(t[5]),
    }

def get_task(user: str, task_id: int) -> Dict[str, Any]:
    c = get_contract(w3_http)
    t = c.functions.getTask(Web3.to_checksum_address(user), task_id).call()
    return _task_tuple_to_dict(t)

def get_tasks_count(user: str) -> int:
    c = get_contract(w3_http)
    return int(c.functions.getTasksCount(Web3.to_checksum_address(user)).call())

def list_tasks(
    user: str,
    offset: int = 0,
    limit: int = 20,
    priority: Optional[int] = None,
    status: Optional[int] = None
) -> Dict[str, Any]:
    c = get_contract(w3_http)

    use_priority = priority is not None
    prio_value = int(priority or 0)

    use_status = status is not None
    status_value = int(status or 0)

    page, total = c.functions.listTasks(
        Web3.to_checksum_address(user),
        int(offset),
        int(limit),
        bool(use_priority),
        prio_value,
        bool(use_status),
        status_value
    ).call()

    page_dicts = [_task_tuple_to_dict(t) for t in page]
    return {"total": int(total), "page": page_dicts}

if __name__ == "__main__":
    print("Total tasks:", get_tasks_count(ACCOUNT))
    print("First 5:", list_tasks(ACCOUNT, offset=0, limit=5))
    print("Filter by priority=5:", list_tasks(ACCOUNT, offset=0, limit=10, priority=5))
    print("Filter by status=Completed:", list_tasks(ACCOUNT, status=STATUS["completed"]))
