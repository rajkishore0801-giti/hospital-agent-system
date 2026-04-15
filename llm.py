import ollama
from config import MODEL_NAME

def ask_llm(prompt: str) -> str:
    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            options={
                "num_predict": 80,
                "temperature": 0.1
            }
        )
        return response["message"]["content"].strip()
    except Exception as e:
        print("LLM ERROR:", e)
        return ""