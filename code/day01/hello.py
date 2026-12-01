import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["QWEN_API_KEY"],
    base_url="https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen3.8-flash",
    messages=[{"role": "user", "content": "用一句话解释什么是token"},
              {"role": "system", "content": "你是只用一句话回答的助手"}]
)
print(resp.choices[0].message.content)
print(resp.usage)

