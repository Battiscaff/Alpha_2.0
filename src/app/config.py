import json

CONFIG_PATH = "src\\config.json"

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

    def set(self, key, value):
        """
        Записывает value в JSON-файл по вложенному ключу.
        Например: set("data.json", "keya.keyb.keyc", 123)
        """
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        keys = key.split(".")
        current = data

        # Переходим к последнему вложенному словарю
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        # Устанавливаем значение
        current[keys[-1]] = value

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)