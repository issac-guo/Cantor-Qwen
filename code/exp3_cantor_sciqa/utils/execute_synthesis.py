import base64
import pathlib
import textwrap
import os
import PIL.Image
import json
import argparse
# import google.generativeai as genai
from openai import OpenAI

# Used to securely store your API key
# from google.colab import userdata
from datasets import load_dataset
from IPython.display import display
from IPython.display import Markdown
from .prompt import prompt_template

def execute_synthesis(args):
    with open(args.decision_path, 'r') as file:
        decision = json.load(file)
    
    supplementary_information = decision["supplementary_information"]
    query = decision["query"]
    base_prompt = prompt_template["execute_synthesis_prompt"]
    prompt =  f"{base_prompt}\nPlease answer the following case:\n Question:{query}\nSupplementary information:{supplementary_information}"

    model = args.model
    image = args.image
    
    if image is not None:
        completion = model.chat.completions.create(
            model = "qwen-vl-plus",
            messages =[{"role":"user", "content":[
                image,
                {"type":"text","text":prompt}
            ]}]
        )
    else:
        completion = model.chat.completions.create(
            model = "qwen-vl-plus",
            messages =[{"role":"user", "content":prompt}]
        )
    
    if completion.choices[0].message.content:
        print("\nExecute_synthesis")
        print(completion.choices[0].message.content)
        decision["response"] = completion.choices[0].message.content
    else:
        decision["response"] = " "
    response = decision["response"]
    return prompt, response
