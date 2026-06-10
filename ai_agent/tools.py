"""
ai智能体工具函数
"""
from langchain.tools import tool

# 案例函数，帮助编写，后面删除
@tool
def search_courses(
    keyword: str,
    level,
    max_results: int = 5,
    free_only: bool = True,
) -> str:
    """在菜鸟教程 RUNOOB 中搜索课程。

    Args:
        keyword: 搜索关键词
        level: 课程难度级别
        max_results: 最多返回多少条结果
        free_only: 是否只显示免费课程
    """
    # 模拟搜索结果
    courses = {
        ("python", "入门"): "Python3 基础教程（免费）",
        ("python", "进阶"): "Python 数据分析实战（免费）",
        ("python", "高级"): "Python 机器学习进阶（会员）",
        ("html", "入门"): "HTML 基础教程（免费）",
    }
    key = (keyword.lower(), level)
    course = courses.get(key, f"未找到 {level} 级别的 {keyword} 课程")
    if free_only and "会员" in course:
        return f"搜索结果：{course} —— 该课程需要会员，已为你过滤"
    return f"搜索结果：{course}"

# ----------------------------------------------------------------------
#                               工具导出
# ----------------------------------------------------------------------
tools = [
    search_courses,
]