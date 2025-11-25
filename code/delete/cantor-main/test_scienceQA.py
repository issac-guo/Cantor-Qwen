from datasets import load_dataset

# data = load_dataset('derek-thomas/ScienceQA', split='test') # choose the test set
data = load_dataset('/root/autodl-tmp/data/derek-thomas/ScienceQA',split='test')

example = data[5]
print(example)

example['image'].save('sample_5.png')

print("Answer:", example["choices"][example["answer"]], "\n")
print("Lecture:", example["lecture"], "\n")
print("Solution:", example["solution"])

# {'image': <PIL.PngImagePlugin.PngImageFile image mode=RGB size=760x506 at 0x7FA7B9379190>, 'question': 'Which of these organisms contains matter that was once part of the lichen?', 'choices': ['bilberry', 'mushroom'], 'answer': 1, 'hint': 'Below is a food web from a tundra ecosystem in Nunavut, a territory in Northern Canada.\nA food web models how the matter eaten by organisms moves through an ecosystem. The arrows in a food web represent how matter moves between organisms in an ecosystem.', 'task': 'closed choice', 'grade': 'grade5', 'subject': 'natural science', 'topic': 'biology', 'category': 'Ecosystems', 'skill': 'Interpret food webs II', 'lecture': 'A food web is a model.\nA food web shows where organisms in an ecosystem get their food. Models can make things in nature easier to understand because models can represent complex things in a simpler way. If a food web showed every organism in an ecosystem, the food web would be hard to understand. So, each food web shows how some organisms in an ecosystem can get their food.\nArrows show how matter moves.\nA food web has arrows that point from one organism to another. Each arrow shows the direction that matter moves when one organism eats another organism. An arrow starts from the organism that is eaten. The arrow points to the organism that is doing the eating.\nAn organism in a food web can have more than one arrow pointing from it. This shows that the organism is eaten by more than one other organism in the food web.\nAn organism in a food web can also have more than one arrow pointing to it. This shows that the organism eats more than one other organism in the food web.', 'solution': 'Use the arrows to follow how matter moves through this food web. For each answer choice, try to find a path of arrows that starts from the lichen.\nNo arrow points to the bilberry. So, in this food web, matter does not move from the lichen to the bilberry.'}
# Answer: mushroom 

# Lecture: A food web is a model.
# A food web shows where organisms in an ecosystem get their food. Models can make things in nature easier to understand because models can represent complex things in a simpler way. If a food web showed every organism in an ecosystem, the food web would be hard to understand. So, each food web shows how some organisms in an ecosystem can get their food.
# Arrows show how matter moves.
# A food web has arrows that point from one organism to another. Each arrow shows the direction that matter moves when one organism eats another organism. An arrow starts from the organism that is eaten. The arrow points to the organism that is doing the eating.
# An organism in a food web can have more than one arrow pointing from it. This shows that the organism is eaten by more than one other organism in the food web.
# An organism in a food web can also have more than one arrow pointing to it. This shows that the organism eats more than one other organism in the food web. 

# Solution: Use the arrows to follow how matter moves through this food web. For each answer choice, try to find a path of arrows that starts from the lichen.
# No arrow points to the bilberry. So, in this food web, matter does not move from the lichen to the bilberry.