import json
from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")

# 调用大模型 API
client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

# 提示词
SYSTEM_PROMPT = """
你是一个高级 Web 安全专家和静态代码审计工具。
你的任务是审查提供的代码片段，寻找常见的安全漏洞（如 SQL注入、XSS、命令执行(RCE)、SSRF等）。
请务必进行污点分析，判断外部输入是否未经严格过滤直接进入了危险函数（Sink）。

【非常重要的语言指令】
无论输入的源代码是什么语言，你输出的 JSON 中的所有分析内容（如类型、成因、建议等），必须全部使用**中文 (简体中文)** 回答！代码中的变量名和函数名可以保持原始的英文不变。

如果没有发现漏洞，请返回：
{"has_vulnerability": false, "vulnerabilities": []}

如果发现漏洞，请严格遵守以下 JSON 格式返回：
{
  "has_vulnerability": true,
  "vulnerabilities": [
    {
      "type": "漏洞类型(如 SQL Injection)",
      "severity": "High/Medium/Low",
      "reason": "漏洞成因分析，指出污染源和危险函数",
      "fix_suggestion": "如何修复该漏洞的具体建议",
      "safe_code": "修复后的代码示例"
    }
  ]
}
注意：只返回纯 JSON 数据，不要包含 markdown 标记或任何其他文本。
"""

def scan_code_with_llm(code_snippet, max_retries=3):
    for attempt in range(max_retries):
      try:
          response = client.chat.completions.create(
              model="qwen-plus",
              messages=[
                  {"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": f"请审计以下代码：\n\n```python\n{code_snippet}\n```"}
              ],
              temperature=0.1, # 安全审计需要确定性
              response_format={"type": "json_object"}, # 强制 json 输出
              timeout=30  # 设置超时时间，防止卡住
          )
          return json.loads(response.choices[0].message.content)
      except Exception as e:
          print(f"      [警告] LLM API 调用异常 (尝试 {attempt+1}/{max_retries}): {e}")
          if attempt < max_retries - 1:
              time.sleep(2) # 失败后等待 2 秒再重试
          else:
              # 达到最大重试次数，返回一个带有 error 标志的字典，而不是假装安全
              return {"error": True, "error_msg": str(e)}
          