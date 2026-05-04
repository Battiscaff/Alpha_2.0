import json

CONFIG_PATH = "config.json"

class Config:
    """Класс конфига приложения
    
Использование:
```
config = Config()

value = config["key"]["key1"]
```
    """

    def __getitem__(self, key) -> any:
        with open(CONFIG_PATH, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        
        return data[key]