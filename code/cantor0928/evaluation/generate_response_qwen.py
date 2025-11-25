import argparse
import base64
import json
import logging
import os
from io import BytesIO
from openai import OpenAI
from PIL import Image
from datasets import load_dataset
from tqdm import tqdm

# 配置日志
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def image_to_base64(image: Image.Image) -> str:
    """将 PIL 图像编码为 base64 字符串"""
    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def call_qwen(client, query: str, image: Image.Image, model: str = "qwen-vl-plus") -> str:
    """调用 Qwen-VL 模型"""
    try:
        base64_image = image_to_base64(image)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": query},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        },
                    ],
                }
            ],
            max_tokens=1024,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Qwen API Error: {e}")
        return f"Response Error: {str(e)}"


def load_json(path: str):
    """安全读取 JSON 文件"""
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_json(data, path):
    """保存结果到 JSON 文件"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser()
    # 数据输入
    parser.add_argument('--dataset_name', type=str, default='/root/autodl-tmp/data/AI4Math/MathVista')
    parser.add_argument('--test_split_name', type=str, default='testmini')
    # 输出配置
    parser.add_argument('--output_dir', type=str, default='../results/qwen')
    parser.add_argument('--output_file', type=str, default='output.json')
    parser.add_argument('--save_every', type=int, default=100)
    parser.add_argument('--max_num_problems', type=int, default=-1)
    # 上下文信息
    parser.add_argument('--use_caption', action='store_true')
    parser.add_argument('--caption_file', type=str, default="")
    parser.add_argument('--use_ocr', action='store_true')
    parser.add_argument('--ocr_file', type=str, default="")
    # 模型参数
    parser.add_argument('--api_key', type=str, default="sk-1a24ae0d54ba4679848995ef5c9ba2a9")
    parser.add_argument('--model', type=str, default="qwen-vl-plus")
    parser.add_argument('--rerun', action='store_true')

    args = parser.parse_args()

    if not args.api_key:
        raise ValueError("API key is required. Set DASHSCOPE_API_KEY env or use --api_key")

    # ----------------------------
    # 1. 加载主数据集
    # ----------------------------
    logger.info(f"Loading dataset '{args.dataset_name}', split '{args.test_split_name}'...")
    data_list = load_dataset(args.dataset_name, split=args.test_split_name)
    data = {item['pid']: item for item in data_list}

    # ----------------------------
    # 2. 加载 caption 和 OCR（可选）
    # ----------------------------
    caption_data = {}
    if args.use_caption:
        raw = load_json(args.caption_file)
        caption_data = raw.get("texts", {}) if isinstance(raw, dict) else {}

    ocr_data = {}
    if args.use_ocr:
        raw = load_json(args.ocr_file)
        ocr_data = raw.get("texts", {}) if isinstance(raw, dict) else {}

    # ----------------------------
    # 3. 初始化 Qwen 客户端
    # ----------------------------
    client = OpenAI(
        api_key=args.api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # ----------------------------
    # 4. 准备输出路径和已有结果
    # ----------------------------
    output_path = os.path.join(args.output_dir, args.output_file)
    os.makedirs(args.output_dir, exist_ok=True)

    if os.path.exists(output_path) and not args.rerun:
        results = load_json(output_path)
        completed_pids = {
            pid for pid, r in results.items()
            if r.get('response') and "Response Error" not in r['response']
        }
        logger.info(f"Found {len(completed_pids)} completed problems. Resuming...")
    else:
        results = {}
        completed_pids = set()

    # ----------------------------
    # 5. 运行推理
    # ----------------------------
    all_pids = list(data.keys())
    if args.max_num_problems > 0:
        all_pids = all_pids[:min(args.max_num_problems, len(all_pids))]

    test_pids = [pid for pid in all_pids if pid not in completed_pids]
    logger.info(f"Processing {len(test_pids)} problems...")

    for i, pid in enumerate(tqdm(test_pids)):
        item = data[pid]
        image: Image.Image = item['decoded_image']  # 假设是 PIL 图像
        question = item.get("question", "").strip()

        # 构造 query
        query = f"Question: {question}"
        if args.use_caption and pid in caption_data:
            query += f"\nCaption: {caption_data[pid]}"
        if args.use_ocr and pid in ocr_data:
            query += f"\nOCR Text: {ocr_data[pid]}"

        # 调用 Qwen
        response = call_qwen(client, query, image, model=args.model)

        # 保存结果（保留原始字段，只添加新内容）
        results[pid] = {
            "pid": pid,
            "question": item["question"],
            "query": query,
            "response": response,
            "image_hash": item.get("image_hash", ""),
        }

        # 定期保存
        if (i + 1) % args.save_every == 0 or i == len(test_pids) - 1:
            save_json(results, output_path)
            logger.info(f"Saved progress to {output_path}")

    logger.info(f"All done. Final results saved to {output_path}")


if __name__ == "__main__":
    main()