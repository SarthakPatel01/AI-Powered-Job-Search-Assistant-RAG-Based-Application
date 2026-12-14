from functools import lru_cache
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.messages import SystemMessage, HumanMessage
from backend.config import settings

@lru_cache(maxsize=1)
def get_chat_model():
    if not settings.hf_token:
        raise RuntimeError("HF_TOKEN is missing. Add your Hugging Face access token to .env.")
    endpoint = HuggingFaceEndpoint(
        repo_id=settings.hf_llm_repo_id,
        huggingfacehub_api_token=settings.hf_token,
        task="text-generation",
        max_new_tokens=700,
        temperature=0.2,
        do_sample=True,
        timeout=120,
    )
    return ChatHuggingFace(llm=endpoint)

def invoke_chat(system_prompt: str, user_prompt: str) -> str:
    model = get_chat_model()
    result = model.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ])
    return str(result.content)
