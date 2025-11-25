import pandas as pd

# 创建示例数据
data = {'score': [45, 67, 82, 93, 74, 58, 88, 95, 60, 79]}
df = pd.DataFrame(data)

# 使用 cut 进行分箱
bins = [0, 59, 79, 89, 100]
# labels = ['不及格', '及格', '良好', '优秀']

# df['grade'] = pd.cut(df['score'], bins=bins, labels=labels, right=True)
df['grade'] = pd.cut(df['score'], bins=bins, right=True)
df_sorted = df.sort_values(by='score', ascending=True)
print(df_sorted)

print(df)


a = [1, 2, 3]
b = ['x', 'y', 'z']
c = ['!', '@', '#']

result = list(zip(a, b, c))
print(zip(a,b,c))
print(result)
# 输出: [(1, 'x', '!'), (2, 'y', '@'), (3, 'z', '#')]