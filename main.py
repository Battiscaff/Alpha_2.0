from classes.recognition import Recognizer
from dotenv import load_dotenv
from classes.agents import AlphaAgent, Model
from langchain_groq import ChatGroq
from classes.tts import GttsModel

def main():
    strong_model = Model("Алцвлт","vgbh",ChatGroq(model="openai/gpt-oss-120b"))
    strong_agent = AlphaAgent("Alpha", "",strong_model)

    #recognizer = Recognizer("vosk-ru")

    tts = GttsModel("","")

    while True:
        print("Слушаю:")
        #for reco_partial, reco_result in recognizer.listen():
        #    print(reco_partial, end="")
        #print("\n")

        reco_result = input("FGVHB: ")

        stream = strong_agent.ask_stream(reco_result)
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

        tts.run(agent_result)

    

if __name__ == "__main__":
    load_dotenv()
    main()