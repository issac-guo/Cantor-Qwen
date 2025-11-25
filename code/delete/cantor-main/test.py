#把本地图片转成base64,不是做网络化
import os
import base64
from openai import OpenAI

# 将本地图片转换为Base64
def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

client = OpenAI(
    api_key="sk-75934e2f355d41679837b027f93bff5d",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

# 本地图片路径
local_image_path = "/root/autodl-tmp/cantor-main/images/image.png"  # 替换为你的图片路径

# 生成Base64编码
base64_image = image_to_base64(local_image_path)

completion = client.chat.completions.create(
    model="qwen-vl-plus",
    messages=[{"role": "user", "content": [
        {"type": "image_url", "image_url": {
            # 使用Base64格式
            "url": f"data:image/jpeg;base64,{base64_image}"
        }},
        {"type": "text", "text": "这是什么"}
    ]}]
)
print(completion.choices[0].message.content)