import json
import matplotlib.pyplot as plt
import numpy as np

# ======== 文件路径（请修改第二个文件名） ========
file1 = "/root/autodl-tmp/code/exp0_qwen_mathvista/results_qwen/scores_output2.json"
file2 = "/root/autodl-tmp/code/exp1_cantor_mathvista/results_cantor/scores_output3.json"  # 你的另一个 JSON 文件路径

# ======== 加载数据 ========
with open(file1, 'r') as f:
    data1 = json.load(f)
with open(file2, 'r') as f:
    data2 = json.load(f)

# ======== 提取 grade 数据 ========
categories = list(data1["category"].keys())
correct1 = [data1["category"][g]["correct"] for g in categories]
total1 = [data1["category"][g]["total"] for g in categories]
correct2 = [data2["category"][g]["correct"] for g in categories]
total2 = [data2["category"][g]["total"] for g in categories]

wrong1 = [t - c for c, t in zip(correct1, total1)]
wrong2 = [t - c for c, t in zip(correct2, total2)]

acc1 = [c / t for c, t in zip(correct1, total1)]
acc2 = [c / t for c, t in zip(correct2, total2)]

# ======== 可视化 ========
x = np.arange(len(categories))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 6))

# 模型1
bars1_correct = ax.bar(x - width/2, correct1, width, label='Cantor Correct', color='#4C72B0')
bars1_wrong = ax.bar(x - width/2, wrong1, width, bottom=correct1, label='Cantor Wrong', color='#A1C9F4')

# 模型2
bars2_correct = ax.bar(x + width/2, correct2, width, label='Qwen Correct', color='#55A868')
bars2_wrong = ax.bar(x + width/2, wrong2, width, bottom=correct2, label='Qwen Wrong', color='#C6E2B3')

# ======== 标注正确率 ========
for i in range(len(x)):
    ax.text(x[i] - width/2, total1[i] + 5, f"{acc1[i]*100:.1f}%", ha='center', va='bottom', fontsize=10, color='#4C72B0', fontweight='bold')
    ax.text(x[i] + width/2, total2[i] + 5, f"{acc2[i]*100:.1f}%", ha='center', va='bottom', fontsize=10, color='#55A868', fontweight='bold')

# ======== 美化 ========
ax.set_ylabel('Count')
ax.set_title('Comparison of Correct / Wrong Counts by Category(MathVista)')
ax.set_xticks(x)
ax.set_xticklabels(categories, rotation=15)
ax.legend()
ax.grid(axis='y', linestyle='--', alpha=0.6)

plt.tight_layout()
plt.show()
plt.savefig("draw_categories.jpg", dpi=400, bbox_inches="tight")