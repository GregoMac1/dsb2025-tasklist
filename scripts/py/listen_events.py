import time
from config import w3_http, w3_wss
from contract import get_contract

EVENT_NAMES = ["TaskAdded", "TaskUpdated", "TaskDeleted", "TaskStatusChanged"]

def stream_realtime(poll_interval_sec: float = 2.0):
    if w3_wss is None or not w3_wss.is_connected():
        raise RuntimeError("You need to configure RPC_WSS in .env to listen in real time.")
    c = get_contract(w3_wss)
    filters = [getattr(c.events, name).create_filter(from_block="latest") for name in EVENT_NAMES]
    print("Listening for events... Ctrl+C to exit.")
    while True:
        for f in filters:
            for e in f.get_new_entries():
                event_args = e["args"]
                user_address = event_args["user"]
                task_id = event_args["id"]
                print(f"User: {user_address} | Task ID: {task_id} | Other args: {event_args}")
        time.sleep(poll_interval_sec)

if __name__ == "__main__":
    stream_realtime()
