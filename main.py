from voice_assistent_core.recognition import init_reco_model
from dotenv import load_dotenv
from app.alpha_agent import AlphaAgent
from app.config import Config
from voice_assistent_core.tts import init_tts_model

config = Config()

def main():
    agent = AlphaAgent(model=config["app"]["agent"]["model"],
                       model_provider=config["app"]["agent"]["model_provider"],
                       checkpointer_path=config["app"]["agent"]["checkpointer_path"],
                       weak_model=config["app"]["agent"]["weak_model"],
                       weak_provider=config["app"]["agent"]["weak_provider"],
                       debug_checkpointer=True)

    recognizer = init_reco_model(config["app"]["reco"]["model"], config["app"]["reco"]["args"])

    tts = init_tts_model(config["app"]["tts"]["model"], config["app"]["tts"]["args"])

    while True:
        print("Слушаю:")
        reco_result = None
        for reco_result in recognizer.listen():
            #if reco_result:
            #    print(reco_result, flush=True)
            pass

        stream = agent.ask_stream(reco_result, config["app"]["agent"]["chat_id"])
        for chunk in stream:
            if "model" in chunk.keys():
                for m in chunk["model"]["messages"]:
                    if m.content != "":
                        print(m.content)
                    for call in m.tool_calls:
                        print(f"Вызвана функция: {call['name']}({call['args']})")
            if "tools" in chunk.keys():
                for m in chunk["tools"]["messages"]:
                    print(f"Результат функции {m.name}: {m.content}")
        
        agent_result = m.content

        #tts.run(agent_result)

    

if __name__ == "__main__":
    load_dotenv()
    try:
        main()
    except KeyboardInterrupt:
        print("Exit")