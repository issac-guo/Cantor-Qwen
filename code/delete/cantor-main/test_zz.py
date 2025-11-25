import re

# 1. 定义正则模式：匹配 Answer: (B) 这种格式，并捕获括号中的字母
pattern = re.compile(r'[\(（]([A-E])[\)）]')

# 2. 示例文本（你的真实输出可能类似这个）
text = """
Answer: (B) how steady a parachute with a 1 m vent was at 200 km per hour  (A) how steady a parachute with a 1 m vent was at 100 km per hour  (C) how steady a parachute with a 0.5 m vent was at 200 km per hour  (D) how steady a parachute with a 0.5 m vent was at 100 km per hour  (E) how steady a parachute with no vent was at 200 km per hour
"""

# 3. 使用 pattern.search() 在文本中查找第一个匹配
match = pattern.search(text)

#返回所有匹配
# match = pattern.findall(text)
# print(match)
# for i in match:
#     print(i.group)
# print(match.group)

# 4. 如果找到匹配，提取捕获组中的内容（即 B）
if match:
    extracted_answer = match.group(2)  # group(1) 表示第一个括号 () 里的内容
    print("Extracted answer:", extracted_answer)  # 输出: B
else:
    print("Extracted answer: FAILED")