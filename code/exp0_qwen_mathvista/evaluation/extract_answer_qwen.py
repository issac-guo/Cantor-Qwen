import argparse
import logging
import os
import re

from openai import OpenAI  # 使用 OpenAI 兼容客户端
from rich.logging import RichHandler
from tqdm import tqdm

from prompts.ext_ans import demo_prompt
# from models import gpt  # 不再需要
from utilities import read_json, save_json


def verify_extraction(extraction):
    if extraction is None:
        return False
    extraction = str(extraction).strip()
    return extraction != "" and extraction.lower() not in ["none", "n/a"]


def create_test_prompt(demo_prompt, query, response):
    demo_prompt = demo_prompt.strip()
    test_prompt = f"{query}\n\n{response}"
    full_prompt = f"{demo_prompt}\n\n{test_prompt}\n\nExtracted answer: "
    return full_prompt

#新增：Qwen Model 封装类（模拟 gpt.GPT_Model 的 get_response 接口）

class QwenModel:
    def __init__(self, client, model="qwen-turbo"):
        self.client = client
        self.model = model

    def get_response(self, user_prompt):
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": user_prompt}],
                max_tokens=64,
                temperature=0.0,
                stop=["\n"]  # 可选：提前结束
            )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            logging.error(f"Qwen API call failed: {e}")
            return ""


def extract_answer(model, response, problem, quick_extract=False):
    question_type = problem['question_type']
    answer_type = problem['answer_type']
    choices = problem['choices']
    query = problem['query']
    pid = problem['pid']

    if response == "":
        return ""

    # Case 1: 多选题直接匹配选项
    if question_type == 'multi_choice' and response in choices:
        return response

    # Case 2: 整数或浮点数类型直接转换
    if answer_type == "integer":
        try:
            return str(int(float(response)))  # 先转 float 再 int，避免 "4.0" 报错
        except:
            pass

    if answer_type == "float":
        try:
            return str(float(response))
        except:
            pass

    # Case 3: quick_extract 模式下用规则提取
    if quick_extract:
        logging.info("Quickly extracting answer...")
        try:
            # 匹配 The answer is "xxx".
            result = re.search(r'The answer is "(.+?)"\.', response)
            if result:
                return result.group(1).strip()
        except Exception as e:
            pass
        return response.strip()  # fallback

    # Case 4: 使用 Qwen 模型提取（原 GPT 逻辑）
    try:
        full_prompt = create_test_prompt(demo_prompt, query, response)
        extraction = model.get_response(full_prompt)
        return extraction
    except Exception as e:
        logging.warning(f"Error extracting answer for problem {pid}: {e}")
        return ""


def parse_args():
    parser = argparse.ArgumentParser()

    # Input
    parser.add_argument('--response_label', type=str, default='response', help='response label for the input file')
    parser.add_argument('--max_num_problems', type=int, default=-1, help='The max number of problems to run')
    parser.add_argument('--quick_extract', action='store_true', help='use rules to extract answer for some problems')
    parser.add_argument('--rerun', action='store_true', help='rerun the answer extraction')

    # Output
    parser.add_argument('--results_file_path', type=str, default='answer.json')
    parser.add_argument('--save_every', type=int, default=10, help='save every n problems')

    # 替换为 DashScope 配置
    parser.add_argument('--dashscope_api_key', type=str, default=os.getenv("DASHSCOPE_API_KEY"))
    parser.add_argument('--qwen_model', type=str, default="qwen-turbo", help="Qwen model name")

    args = parser.parse_args()

    if not args.dashscope_api_key:
        raise ValueError("DASHSCOPE_API_KEY environment variable must be set or pass via --dashscope_api_key")

    return args


def main():
    logging.info("MathVista: Extract Answers - Start")
    args = parse_args()

    # 初始化 Qwen 客户端（DashScope 兼容 OpenAI 接口）
    client = OpenAI(
        api_key=args.dashscope_api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    model = QwenModel(client=client, model=args.qwen_model)

    logging.info(f"Reading {args.results_file_path}...")
    results = read_json(args.results_file_path)
    full_pids = list(results.keys())

    skip_pids = []
    for pid, problem in results.items():
        extraction = problem.get('extraction')
        if not args.rerun and extraction and verify_extraction(extraction):
            skip_pids.append(pid)

    test_pids = [pid for pid in full_pids if pid not in skip_pids]
    if args.rerun:
        test_pids = full_pids

    if args.max_num_problems > 0:
        test_pids = test_pids[:min(args.max_num_problems, len(test_pids))]
        logging.info(f'Limiting number of problems to {args.max_num_problems}.')

    logging.info(f"Number of test problems to run: {len(test_pids)}")

    for i, pid in enumerate(tqdm(test_pids)):
        problem = results[pid]

        assert args.response_label in problem
        response = problem[args.response_label]
        extraction = extract_answer(model, response, problem, args.quick_extract)
        results[pid]['extraction'] = extraction

        if (i % args.save_every == 0 and i > 0) or i == len(test_pids) - 1:
            save_json(results, args.results_file_path)
            logging.info(f"Saved results to {args.results_file_path}")

    logging.info("MathVista: Extract Answers - Finish")


if __name__ == '__main__':
    logging.basicConfig(
        level=os.environ.get("LOGLEVEL", "INFO").upper(),
        format="[%(name)s] %(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(
                rich_tracebacks=True,
                markup=False,
                show_path=False,
                omit_repeated_times=False,
            )
        ],
    )

    logger_blocklist = [
        "asyncio", "azure", "azureml", "datasets", "httpx",
        "httpcore", "filelock", "fsspec", "msal", "msrest", "openai", "PIL", "urllib3"
    ]
    for module in logger_blocklist:
        logging.getLogger(module).setLevel(logging.WARNING)

    main()