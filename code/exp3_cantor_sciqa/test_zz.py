import re

# 1. 定义正则模式：匹配 Answer: (B) 这种格式，并捕获括号中的字母
pattern = re.compile(r'[\(（]([A-E])[\)）]')

# 2. 示例文本（你的真实输出可能类似这个）
text = """
Rationale:\n\nTo determine which organism contains matter that was once part of the lichen, we need to trace the flow of matter through the food web. The arrows in the food web represent the direction of matter transfer between organisms.\n\n1. **Identify the starting point**: Lichen is shown as a primary producer at the base of the food web. It does not have any arrows pointing toward it, indicating it is at the bottom of the food chain.\n\n2. **Follow the arrow from lichen**: The arrow originating from \"lichen\" points directly to \"collared lemming.\" This indicates that the collared lemming consumes lichen.\n\n3. **Check the options**:\n   - **(A) Bilberry**: There is no arrow pointing from lichen to bilberry. Therefore, bilberry does not receive matter directly from lichen.\n   - **(B) Mushroom**: There is no arrow pointing from lichen to mushroom. Mushrooms are decomposers and do not directly consume lichen.\n\nSince the collared lemming is the only organism with an arrow pointing from lichen, it is the organism that contains matter that was once part of the lichen.\n\n### Answer:\n**(B) mushroom**"
"""

import re

pattern = re.compile(r'[\(（]([A-E])[\)）]')
last_match = None
for m in pattern.finditer(text):
    last_match = m

if last_match:
    # 最后一次匹配到的括号内字母
    letter = last_match.group(1)
    # last_match.start(), last_match.end() 等也都可用
else:
    letter = None
if letter:
    print("Extracted answer:", letter)  # 输出: B
