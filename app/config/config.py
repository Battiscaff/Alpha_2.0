import json

CONFIG_PATH = "config.json"

class Config:
    def __getitem__(self, key) -> any:
        with open(CONFIG_PATH, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        
        return data[key]