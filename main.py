import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_agent.agent import agent
from langchain_core.messages import HumanMessage

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------
#                            数据类型
# ---------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str

# ---------------------------------------------------------------
#                            导出路由
# ---------------------------------------------------------------
@app.post("/chat")
async def chat(req: ChatRequest) -> ChatResponse:
    response = agent.invoke({"messages": [HumanMessage(content=req.message)]})
    reply_text = response["messages"][-1].content
    return ChatResponse(reply=reply_text)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
