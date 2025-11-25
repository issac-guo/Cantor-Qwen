import os
import re
import json
import argparse
import random
from tqdm import tqdm
from base_prompt import *
from datasets import load_dataset
import openai
from openai import OpenAI
from PIL import Image
import base64
from io import BytesIO

# openai.api_key = os.getenv("OPENAI_API_KEY")


def load_data(args):
    problems = json.load(open(os.path.join(args.json_root, 'problems.json')))
    pid_splits = json.load(open(os.path.join(args.json_root, 'pid_splits.json')))
    captions = json.load(open(args.caption_file))["captions"]
    data_list = load_dataset(args.data_root, split=args.test_split)  # choose the test set
    # data_list = {item['pid']: item for item in data_list}
    print(f"number of data in the {args.test_split} set: {len(data_list)}")


    for qid in problems:
        problems[qid]['caption'] = captions[qid] if qid in captions else ""

    qids = pid_splits['%s' % (args.test_split)]
    qids = qids[:args.test_number] if args.test_number > 0 else qids
    print(f"number of test problems: {len(qids)}\n")

    # pick up shot examples from the training set
    shot_qids = args.shot_qids
    train_qids = pid_splits['train']
    if shot_qids == None:
        assert args.shot_number >= 0 and args.shot_number <= 32
        shot_qids = random.sample(train_qids, args.shot_number)  # random sample
    else:
        shot_qids = [str(qid) for qid in shot_qids]
        for qid in shot_qids:
            assert qid in train_qids  # check shot_qids
    print("training question ids for prompting: ", shot_qids, "\n")
    # img=data_list[0]['image'] 
    return problems, qids, shot_qids, data_list


def image_to_base64(image: Image.Image) -> str:
    """将 PIL 图像编码为 base64 字符串"""
    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def get_qwen_result(prompt, image, args):
    if image is not None:
        base64_image = image_to_base64(image)
        image = {"type": "image_url", "image_url": {
                "url": f"data:image/jpeg;base64,{base64_image}"
            }}
        model = OpenAI(
            api_key=args.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",)  

        response = model.chat.completions.create(
            model="qwen-vl-plus",
            messages=[{"role": "user", "content": [
                image,
                {"type": "text", "text": prompt}
            ]}],
        )

    else:
        model = OpenAI(
            api_key=args.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",)  

        response = model.chat.completions.create(
            model="qwen-vl-plus",
            messages=[{"role": "user", "content": [
                {"type": "text", "text": prompt}
            ]}],
        )


    if response.choices[0].message.content:
        print("Qwen Output:")
        print(response.choices[0].message.content)
        output = response.choices[0].message.content
    else:
        output = " "
    # 下面这个gpt3的返回结果，qwen不适用
    # output = response["choices"][0]["text"].strip()

    # extract the answer
    pattern = re.compile(r'The answer is ([A-Z]).')   #(['A', 'B', ...]) [['A'], ['B'], ...]
    res = pattern.findall(output)
    if len(res) == 1:
        answer = res[0]  # 'A', 'B', ...
    else:
        answer = "FAILED"

    return answer, output


def get_pred_idx(prediction, choices, options):
    """
    Get the index (e.g. 2) from the prediction (e.g. 'C')
    """
    # index= prediction - 'A'
    # if index >=0 and index < len(choices):
    #     return index
    
    if prediction in options[:len(choices)]: #['A', 'B', 'C', 'D']
        return options.index(prediction)
    else:
        return random.choice(range(len(choices)))


def get_result_file(args):
    result_file = "{}/{}/{}_{}_{}_{}_seed_{}.json".format(args.output_root, args.model, args.label, args.test_split,
                                                          args.prompt_format, args.shot_number, args.seed)

    return result_file


def save_results(result_file, acc, correct, count, shot_qids, args, results, outputs):
    data = {}
    data['acc'] = acc
    data['correct'] = correct
    data['count'] = count
    data['shot_qids'] = shot_qids
    data['args'] = vars(args)
    data['results'] = results
    data['outputs'] = outputs
    os.makedirs(os.path.dirname(result_file), exist_ok=True)
    with open(result_file, 'w') as f:
        json.dump(data, f, indent=2, separators=(',', ': '))


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data_root', type=str, default='/root/autodl-tmp/data/derek-thomas/ScienceQA')
    parser.add_argument('--json_root', type=str, default='/root/autodl-tmp/code/ScienceQA/data/scienceqa')
    parser.add_argument('--output_root', type=str, default='./results')
    parser.add_argument('--caption_file', type=str, default='/root/autodl-tmp/code/ScienceQA/data/captions.json')
    parser.add_argument('--model', type=str, default='qwen-vl-plus', choices=['qwen-vl', 'qwen-vl-plus'])
    parser.add_argument('--options', type=list, default=["A", "B", "C", "D", "E"])
    # user options
    parser.add_argument('--label', type=str, default='exp0')
    parser.add_argument('--test_split', type=str, default='test', choices=['test', 'validation', 'train'])
    parser.add_argument('--test_number', type=int, default=4000, help='GPT-3 is expensive. -1 for whole val/test set')
    parser.add_argument('--use_caption', action='store_true', help='use image captions or not')
    # parser.add_argument('--use_caption',default=False, help='use image captions or not')
    parser.add_argument('--save_every', type=int, default=10, help='Save the result with every n examples.')
    parser.add_argument('--debug', action='store_true')
    parser.add_argument('--prompt_format',
                        type=str,
                        default='CQM-A',
                        choices=[
                            'CQM-A', 'CQM-LA', 'CQM-EA', 'CQM-LEA', 'CQM-ELA', 'CQM-AL', 'CQM-AE', 'CQM-ALE', 'QCM-A',
                            'QCM-LA', 'QCM-EA', 'QCM-LEA', 'QCM-ELA', 'QCM-AL', 'QCM-AE', 'QCM-ALE', 'QCML-A', 'QCME-A',
                            'QCMLE-A', 'QCLM-A', 'QCEM-A', 'QCLEM-A', 'QCML-AE'
                        ],
                        help='prompt format template')
    parser.add_argument('--shot_number', type=int, default=3, help='Number of n-shot training examples.')
    parser.add_argument('--shot_qids', type=list, default=None, help='Question indexes of shot examples')
    parser.add_argument('--seed', type=int, default=10, help='random seed')
    # GPT-3 settings
    parser.add_argument('--engine', type=str, default='text-davinci-002')
    parser.add_argument('--temperature', type=float, default=0.0)
    parser.add_argument('--max_tokens',
                        type=int,
                        default=512,
                        help='The maximum number of tokens allowed for the generated answer.')
    parser.add_argument('--top_p', type=float, default=1.0)
    parser.add_argument('--frequency_penalty', type=float, default=0.0)
    parser.add_argument('--presence_penalty', type=float, default=0.0)
    parser.add_argument('--api_key', type=str,default='sk-1a24ae0d54ba4679848995ef5c9ba2a9')
    args = parser.parse_args()
    return args


if __name__ == '__main__':

    args = parse_args()
    print('====Input Arguments====')
    print(json.dumps(vars(args), indent=2, sort_keys=False))

    random.seed(args.seed)

    problems, qids, shot_qids, data_list = load_data(args)  # probelms, test question ids, shot example ids #1


    result_file = "{}/{}/{}_{}_{}_{}_seed_{}.json".format(args.output_root, args.model, args.label, args.test_split,args.prompt_format, args.shot_number, args.seed)

    # load the check point
    if os.path.exists(result_file):
        print("# The result file exists! We will load the check point!!!")
        check_point = json.load(open(result_file))
        acc = check_point['acc']
        correct = check_point['correct']
        results = check_point['results']
        outputs = check_point['outputs']
        print(f"{len(results)}/{len(qids)}, correct: {correct}, acc: {round(acc, 2)}%")
    else:
        correct = 0
        results = {}
        outputs = {}
    # args.use_caption = False
    # for qid in tqdm(qids):
    for i, qid in enumerate(qids):
        if qid in results:
            continue

        choices = problems[qid]["choices"]
        answer = problems[qid]["answer"]  # 0, 1, ..., 4
        label = args.options[answer]  # 'A', ..., 'E'
        # print(f"QID: {qid}, Answer: {label}, Choices: {choices}")
        print(f"Processing {i+1}/{len(qids)}: QID {qid} ...")
        # 不能用下标qid，因为qid不是连续的,要用i
        image = data_list[i]['image'] # PIL image 
        # if image is not None:
        #     image.save(f'sample_image{qid}.png') # save the image to a file

        # generate prompt
        prompt = build_prompt(problems, shot_qids, qid, args)

        # generate prediction
        print("Prompt:")
        print(prompt)
        prediction, output = get_qwen_result(prompt,image, args)  # 'A', ..., 'E'
        pred_idx = get_pred_idx(prediction, choices, args.options)  # 0, 1, ..., 4

        results[qid] = pred_idx
        outputs[qid] = output
        if pred_idx == answer:
            correct += 1

        acc = correct / len(results) * 100

        if (i + 1) % args.save_every == 0 or (i + 1) == len(qids):
            print(f"{len(results)}/{len(qids)}, correct: {correct}, acc: {round(acc, 2)}%, saving to {result_file}")
            save_results(result_file, acc, correct, i + 1, shot_qids, args, results, outputs)
