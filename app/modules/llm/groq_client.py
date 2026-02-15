# ./app/modules/llm/groq_client.py

from langchain_groq import ChatGroq

def get_groq_llm(api_key:str, model:str="llama-3.1-8b-instant"):

    return ChatGroq(
        model = model,
        temperature = 0.1,
        api_key = api_key
    )