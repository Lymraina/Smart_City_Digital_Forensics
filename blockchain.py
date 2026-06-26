import hashlib
import json
from datetime import datetime

chain = []

def create_block(data, prev_hash="0"):
    block = {
        "index": len(chain) + 1,
        "timestamp": str(datetime.now()),
        "data": data,
        "prev_hash": prev_hash
    }

    block_string = json.dumps(block, sort_keys=True).encode()
    block["hash"] = hashlib.sha256(block_string).hexdigest()

    chain.append(block)
    return block

def get_last_hash():
    if not chain:
        return "0"
    return chain[-1]["hash"]

def get_chain():
    return chain