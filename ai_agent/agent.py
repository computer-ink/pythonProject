import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
try:
    from .tools import tools
except ImportError:
    from tools import tools

# ----------------------------------------------------------------------
#                               模型配置
# ----------------------------------------------------------------------
# 导入env文件
load_dotenv()

# 模型设置
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("DEEPSEEK_API_KEY not found in environment")
#
#
# 没有api_key的处理逻辑
#
#
model = init_chat_model("deepseek:deepseek-v4-flash", temperature=0, api_key=api_key)
system_prompt="你是数据分析助手，帮助用户分析数据"

# ----------------------------------------------------------------------
#                               创建模型
# ----------------------------------------------------------------------
agent = create_agent(
    model=model,
    # tools=tools,
    # system_prompt=system_prompt
)
# 调试代码
# if __name__ == "__main__":
#     response = agent.invoke({"messages": [HumanMessage(content="介绍爬虫")]})
#     print(response["messages"][-1].content)