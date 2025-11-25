import base64
import pathlib
import textwrap
import os
import PIL.Image
import json
import argparse
from openai import OpenAI
# import google.generativeai as genai

# Used to securely store your API key
# from google.colab import userdata

from IPython.display import display
from IPython.display import Markdown
from .prompt import prompt_template
import re


def decision_generation(args):
    with open(args.decision_path, 'r') as file:
        decision = json.load(file)
    # image = PIL.Image.open(args.image_path)
    # genai.configure(api_key = args.api_key)
    # model = genai.GenerativeModel('gemini-pro-vision')
    def image_to_base64(image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    base64_image = image_to_base64(args.image_path)
    model = OpenAI(
        api_key = "sk-75934e2f355d41679837b027f93bff5d",
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
    base_prompt = prompt_template['decision_prompt']
    prompt = f"{base_prompt}\nPlease refer to the prompts and examples above to help me solve the following problem:\nQuestion: {args.query}\n"
    # response = model.generate_content([prompt, image], stream=True, 
    #                                     safety_settings={'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'block_none',
    #                                                     'HARM_CATEGORY_HATE_SPEECH': 'block_none',
    #                                                     'HARM_CATEGORY_HARASSMENT': 'block_none',
    #                                                     'HARM_CATEGORY_DANGEROUS_CONTENT': 'block_none'})
    image = {"type":"image_url", "image_url":{
             "url":f"data:image/jpeg;base64,{base64_image}"
    }}
    completion = model.chat.completions.create(
        model = "qwen-vl-plus",
        messages =[{"role":"user", "content":[
            image,
            {"type":"text","text":prompt}
        ]}]
    )

    if completion.choices[0].message.content:
        print("Decision_Generation:")
        print(completion.choices[0].message.content)
        decision["query"] = args.query
        decision["decision"] = completion.choices[0].message.content
    else:
        decision["decision"] = " "
    with open(args.decision_path, 'w') as json_file:
        json.dump(decision, json_file , indent=4)

    # try:
    #     response.resolve()
    # except:
    #     print(response.prompt_feedback) 
    # else:
    #     try:
    #         print("Decision_Generation:")
    #         print(response.text)
    #         decision["query"] = args.query
    #         decision["decision"] = response.text
    #     except:
    #         decision["decision"] = " "



