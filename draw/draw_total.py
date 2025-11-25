import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import numpy as np

# ======== 数据加载与预处理 ========
files = {
    "Math_Qwen": "output_qwen_summary.csv",
    "Math_Cantor": "output_cantor3_summary.csv",
    "SciQA_Qwen": "exp2_qwen_sciqa.csv",
    "SciQA_Cantor": "exp3_cantor_sciqa.csv"
}

dfs = []
for model, path in files.items():
    df = pd.read_csv(path)
    df = df.rename(columns={"rantionale_length": "sentence_length", "true_false": "correct"})
    df["Model"] = model
    dfs.append(df)

df = pd.concat(dfs, ignore_index=True)

# ======== 数据筛选 ========
df = df[df["sentence_length"] <= 8000]
# df2 = df[df["sentence_length"] > 8000]

# ======== 分组：0–3500 均分为 9 组，3500–4000 为最后一组 ========
num_bins = 40
bins = np.linspace(0, 8000, num_bins).tolist()     #[0,400,800,...]
df = df.sort_values(by = "sentence_length", ascending=True)
df["bin"] = pd.cut(df["sentence_length"], bins=bins)
print("bin:\n",df)
df["center"] = df["bin"].apply(lambda x: (x.left + x.right) / 2)

# ======== 每组统计 ========
group_stats = df.groupby(["Model", "bin"])["correct"].agg(["mean", "count"])
group_stats = group_stats.reset_index()
group_stats["center"] = group_stats["bin"].apply(lambda x: (x.left + x.right) / 2)

# ======== 绘图风格 ========
sns.set(style="whitegrid", context="paper", font_scale=1.4)
plt.figure(figsize=(22, 7))

palette = {
    "Math_Qwen": "#0072B2",   # 蓝
    "Math_Cantor": "#D55E00",      # 橙
    "SciQA_Qwen": "#009E73",    # 绿
    "SciQA_Cantor": "#CC79A7"       # 紫
}

# 不同模型在Y轴方向的偏移，避免重叠
y_offsets = {
    "Math_Qwen": -0.07,
    "Math_Cantor": -0.010,
    "SciQA_Qwen": -0.12,
    "SciQA_Cantor": -0.15
}

# ======== 绘制折线 + LOESS + 数量标注 ========
for model in group_stats["Model"].unique():
    subset = group_stats[group_stats["Model"] == model]
    color = palette[model]
    
    # 折线
    plt.plot(
        subset["center"], subset["mean"],
        'o-', label=model, color=color,
        markersize=5, linewidth=2.2, alpha=0.9
    )
    
    # LOESS 平滑曲线（每个模型都添加）
    if len(subset) >= 3:
        lowess = sm.nonparametric.lowess(subset["mean"], subset["center"], frac=0.4)
        plt.plot(lowess[:, 0], lowess[:, 1], linestyle='--', color=color, alpha=0.7)
    
    # 样本数量标注（下方不同高度、对应颜色）
    for _, row in subset.iterrows():
        plt.text(
            row["center"], y_offsets[model],  # 不同模型错开
            str(int(row["count"])),
            ha="center", va="top", fontsize=9, color=color, alpha=0.85
        )

# ======== 美化图表 ========
plt.title("Rationale Length vs Accuracy (≤8000, 40 Bins)", fontsize=18, weight="bold", pad=15)
plt.xlabel("Rationale Length", fontsize=14)
plt.ylabel("Accuracy", fontsize=14)
plt.ylim(-0.18, 1.05)
plt.legend(title="Model", frameon=True, fontsize=11)
plt.tight_layout()

# ======== 保存与显示 ========
plt.savefig("vlm_length_accuracy_4models_smooth_nonoverlap.png", dpi=400, bbox_inches="tight")
plt.show()