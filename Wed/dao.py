import json
def load_Loaiphong():
    with open("data/loaiphong.json", encoding="utf-8") as f:
     return json.load(f)