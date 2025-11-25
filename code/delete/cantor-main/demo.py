import pathlib
import textwrap
import os
import PIL.Image
import json
import argparse
import google.generativeai as genai
from IPython.display import display
from IPython.display import Markdown
from utils.decision_generation import decision_generation
from utils.split_task import split_task
from utils.execute_modularization import execute_modularization, summary
from utils.execute_synthesis import execute_synthesis
import base64
from openai import OpenAI




parser = argparse.ArgumentParser()
parser.add_argument('--decision_path', type=str, default='./data/decision.json')
parser.add_argument('--image_path', type=str, default='./images/image.png')
parser.add_argument('--query', type=str, default="Which month is the hottest on average in Detroit?")
parser.add_argument('--api_key', type=str, default='')
args = parser.parse_args()

if not os.path.exists(args.decision_path):
    dic = {}
    with open(args.decision_path, 'w') as json_file:
        json.dump(dic, json_file , indent=4)

def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
        
def run_demo(arg):
    base64_image = image_to_base64(args.image_path)
    model = OpenAI(
        api_key = "sk-75934e2f355d41679837b027f93bff5d",
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    )

    image = {"type":"image_url", "image_url":{
            "url":f"data:image/jpeg;base64,{base64_image}"
    }}

    args.image = image
    args.model = model
    
    decision_generation(args) #1
    split_task(args)
    execute_modularization(args) #2
    summary(args)
    execute_synthesis(args)  #3

run_demo(args)