from voice_assistent_core.recognition import init_reco_model
from dotenv import load_dotenv
from app.alpha_agent import AlphaAgent
from app.config import Config
from voice_assistent_core.tts import init_tts_model

config = Config()

def main():
    agent = AlphaAgent(model=config["app"]["agent_model"],
                       model_provider=config["app"]["agent_model_provider"],
                       checkpointer_path=config["app"]["checkpointer_path"],
                       weak_model=config["app"]["agent_weak_model"],
                       weak_provider=config["app"]["agent_weak_provider"],
                       debug_checkpointer=True)

    #recognizer = init_reco_model(config["app"]["reco_model"], model_path = config["reco"][config["app"]["reco_model"]]["model_path"])

    #tts = init_tts_model(config["app"]["tts_model"])

    while True:
        #print("Слушаю:")
        #for reco_partial, reco_result in recognizer.listen():
        #    print(reco_partial, end="")
        #print("\n")

        reco_result = input("FGVHB: ")

        stream = agent.ask_stream(reco_result, config["app"]["chat_id"])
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