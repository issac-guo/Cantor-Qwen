from datasets import load_dataset

dataset = load_dataset('/root/autodl-tmp/data/AI4Math/MathVista', split="testmini") # choose the test set
#hugging face加载
# dataset = load_dataset("AI4Math/MathVista", "testmini")

# example = data[105]
# print(example)
print(dataset[0])
print(dataset[0]['pid']) # print the problem id
print(dataset[0]['question']) # print the question text
print(dataset[0]['query']) # print the query text
print(dataset[0]['image']) # print the image path
print(dataset[0]['answer']) # print the answer
dataset[0]['decoded_image'].save('sample_image.png') # save the image to a file
print(dataset[0]['decoded_image']) # print the image object