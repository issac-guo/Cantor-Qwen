from datasets import load_dataset

data = load_dataset('/root/autodl-tmp/data/derek-thomas/ScienceQA',split='test')

example = data[21]
print(example)

example['image'].save('images/sample_15.png')

# print("Answer:", example["choices"][example["answer"]], "\n")
# print("Lecture:", example["lecture"], "\n")
# print("Solution:", example["solution"])

#126/25   158/35   170/39   693/148