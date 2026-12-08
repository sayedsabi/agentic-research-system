from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3:4b",
    temperature=0,
    num_predict=40,
    reasoning=False
)

response = llm.invoke(
    "/no_think Reply with only: Hello!"
)

print("OUTPUT:", response.content)
print("TOKENS:", response.response_metadata.get("eval_count"))
print("STOP REASON:", response.response_metadata.get("done_reason"))