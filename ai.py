import asyncio

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph

import yaml
from dotenv import dotenv_values
model_name = dotenv_values(".env")['MODEL_NAME']

llm = ChatOllama(model=model_name, validate_model_on_init=True)

with open("prompt.yaml", "r") as prompt_file:
   prompts = yaml.safe_load(prompt_file)

prompt_template = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            prompts["default"]["content"],
        ),
        MessagesPlaceholder(variable_name="messages"),
    ]
)

# Define a new graph (langgraph has a build in persitence layer and memory saver saves chat history to memory(RAM))
workflow = StateGraph(state_schema=MessagesState)

def call_model(state: MessagesState):
    prompt = prompt_template.invoke(state)
    response = llm.invoke(prompt)
    return {"messages": response}

# Define the (single) node in the graph
workflow.add_edge(START, "model")
workflow.add_node("model", call_model)

# Add memory
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)




async def langchainChat(query): 
  print('Generating response...')
  
  config = {"configurable": {"thread_id": "abc123"}}
  input_messages = [HumanMessage(query)]

  output = await app.ainvoke({'messages': input_messages}, config)
#   print(output["messages"][-1].content)

  return output["messages"][-1].content
  