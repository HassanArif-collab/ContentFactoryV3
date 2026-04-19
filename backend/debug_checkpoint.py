import sqlite3
import json
import pickle

def decode_checkpoint(data):
    try:
        # LangGraph checkpoints are often pickled
        return pickle.loads(data)
    except:
        try:
            return json.loads(data)
        except:
            return str(data)

conn = sqlite3.connect('backend/.deer-flow/checkpoints.db')
cur = conn.cursor()
cur.execute("SELECT checkpoint FROM checkpoints WHERE thread_id = '969a5e55-d2d2-4377-ab60-01566cdee794' ORDER BY checkpoint_id DESC LIMIT 1")
row = cur.fetchone()
if row:
    checkpoint = decode_checkpoint(row[0])
    print(json.dumps(checkpoint, indent=2, default=str))
else:
    print("No checkpoint found")
conn.close()
