from agents import Runner,Agent,OpenAIChatCompletionsModel,AsyncOpenAI,RunConfig
from openai.types.responses import ResponseTextDeltaEvent

import os
from dotenv import load_dotenv
import chainlit as cl

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

external_Client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model=OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_Client
)
config=RunConfig(
    model=model,
    model_provider=external_Client,
    tracing_disabled=True
)
agent = Agent(
    name= "Frontend Expert",
    instructions="You are a frontend expert",
)
@cl.on_chat_start
async def handle_start():
    cl.user_session.set("history",[] )
    await cl.Message(content="Hello From Farhan,How Can i Help You").send()


@cl.on_message
async def handle_massage(massage: cl.Message):
    history = cl.user_session.get("history")
    history.append({"role":"user","content":massage.content})

    msg = cl.Message(content="")
    await msg.send()
    result= Runner.run_streamed(
        agent,
        input=history,
        run_config=config
    )
    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event,ResponseTextDeltaEvent):
            await msg.stream_token(event.data.dalta)

    history.append({"role":"assistant","content":result.final_output})
    cl.user_session.set("history",history)
    await cl.Message(content=result.final_output).send()