import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import chainlit as cl
from agent import run_agent
from ingest import load_pdfs, chunk_text, build_index
from pathlib import Path

@cl.on_chat_start
async def start():
    cl.user_session.set("history", [])
    await cl.Message(content="Salom! Men biznes va moliya bo'yicha savollaringizga javob beraman. Nima so'rashni xohlaysiz?").send()

@cl.on_message
async def main(message: cl.Message):
    history = cl.user_session.get("history")

    if message.elements:
        for element in message.elements:
            if hasattr(element, 'path'):
                await cl.Message(content=f"📄 {element.name} yuklanmoqda...").send()
                docs = load_pdfs(Path(element.path).parent)
                all_chunks = []
                for doc in docs:
                    chunks = chunk_text(doc["text"], doc["source"], doc["page"])
                    all_chunks.extend(chunks)
                build_index(all_chunks)
                await cl.Message(content=f"✅ {element.name} yuklandi! Savol bering.").send()
                return

    async with cl.Step(name="Agent ishlayapti...") as step:
        step.input = message.content
        answer, history = run_agent(message.content, history)
        step.output = answer

    cl.user_session.set("history", history)
    await cl.Message(content=answer).send()
