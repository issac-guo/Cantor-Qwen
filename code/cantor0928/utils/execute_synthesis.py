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

# def execute_synthesis(args):
#     with open(args.decision_path, 'r') as file:
#         decision = json.load(file)
#     image = PIL.Image.open(args.image_path)
#     genai.configure(api_key = args.api_key)
#     model = genai.GenerativeModel('gemini-pro-vision')
    
#     supplementary_information = decision["supplementary_information"]
    
#     query = decision["query"]
#     base_prompt = prompt_template["execute_synthesis_prompt"]
#     prompt =  f"{base_prompt}\nPlease answer the following case:\n Question:{query}\nSupplementary information:{supplementary_information}"

#     response = model.generate_content([prompt, image], stream=True, 
#                                     safety_settings={'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'block_none',
#                                     'HARM_CATEGORY_HATE_SPEECH': 'block_none',
#                                     'HARM_CATEGORY_HARASSMENT': 'block_none',
#                                     'HARM_CATEGORY_DANGEROUS_CONTENT': 'block_none'})
#     try:
#         response.resolve()
#     except:
#         print(response.prompt_feedback) 
#     else:
#         try:
#             print("\n\nExecute_Synthesis:")
#             print(response.text)
#             decision["response"] = response.text
#         except:
#             decision["response"] = " "

#     with open(args.decision_path, 'w') as json_file:
#         json.dump(decision, json_file , indent=4)

def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
    
def execute_synthesis(args):
    with open(args.decision_path, 'r') as file:
        decision = json.load(file)

    base64_image = image_to_base64(args.image_path)
    image = {"type":"image_url", "image_url":{
             "url":f"data:image/jpeg;base64,{base64_image}"
    }}
    model = OpenAI(
        api_key = "sk-75934e2f355d41679837b027f93bff5d",
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
    
    supplementary_information = decision["supplementary_information"]
    query = decision["query"]
    base_prompt = prompt_template["execute_synthesis_prompt"]
    prompt =  f"{base_prompt}\nPlease answer the following case:\n Question:{query}\nSupplementary information:{supplementary_information}"

    completion = model.chat.completions.create(
    model = "qwen-vl-plus",
    messages =[{"role":"user", "content":[
        image,
        {"type":"text","text":prompt}
    ]}]
    )
    
    if completion.choices[0].message.content:
        print("\nExecute_synthesis")
        print(completion.choices[0].message.content)
        decision["response"].append(completion.choices[0].message.content)
    else:
        decision["response"].append(" ")

    with open(args.decision_path, 'w') as json_file:
        json.dump(decision, json_file , indent=4)