import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL"),
    temperature=0,
    max_output_tokens=100
)

response = llm.invoke(
    "Reply with only: Hello!"
)

print("Gemini response:", response.content)