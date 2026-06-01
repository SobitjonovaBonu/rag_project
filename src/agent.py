import os
import json
import anthropic
from dotenv import load_dotenv
from tools import TOOLS, search_documents, get_chunk_neighbors, filter_by_source

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """Sen biznes va moliya bo'yicha hujjatlardan savollarga javob beruvchi yordamchisan.
Javob berishdan oldin doim search_documents toolini ishlatib tegishli ma'lumot top.
Agar hujjatlarda javob bo'lmasa, "Bu haqida hujjatlarimda ma'lumot topilmadi" de.
Har bir javobda manba (fayl nomi va sahifa) ko'rsat."""

def run_agent(user_message: str, conversation_history: list) -> tuple[str, list]:
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    while True:
            response = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=conversation_history
            )
            
            if response.stop_reason == "end_turn":
                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text
                conversation_history.append({
                    "role": "assistant",
                    "content": final_text
                })
                return final_text, conversation_history
            
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input
                    if tool_name == "search_documents":
                        result = search_documents(**tool_input)
                    elif tool_name == "get_chunk_neighbors":
                        result = get_chunk_neighbors(**tool_input)
                    elif tool_name == "filter_by_source":
                        result = filter_by_source(**tool_input)
                    else:
                        result = "Noma'lum tool."
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })
            conversation_history.append({
                "role": "assistant",
                "content": response.content
            })
            conversation_history.append({
                "role": "user",
                "content": tool_results
            })