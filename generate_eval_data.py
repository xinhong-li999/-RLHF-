"""
generate_eval_data.py
用本地 Ollama + LLaVA 视觉模型为每张图片生成相关的模型 A/B 描述。
- 模型 B：准确的中文场景描述
- 模型 A：在模型 B 基础上植入空间方位错误、物体幻觉等缺陷
输出 dataset.csv 供 Label Studio 导入。
"""
import os
import csv
import json
import random
import base64
import time
import requests

# ======================== 配置 ========================
from config import (
    IMAGE_DIR, OUTPUT_CSV, OLLAMA_API, OLLAMA_MODEL,
    OLLAMA_TIMEOUT, OLLAMA_TEMPERATURE, OLLAMA_MAX_TOKENS,
    IMAGE_SERVER_URL, SUPPORTED_IMAGE_EXTS, HALLUCINATION_TEXTS,
)

# ======================== 错误注入规则 ========================
ERROR_TRANSFORMS = [
    # 左右互换
    lambda s: s.replace("左边", "TEMP_RIGHT").replace("右边", "TEMP_LEFT")
                 .replace("左侧", "TEMP_RIGHT2").replace("右侧", "TEMP_LEFT2")
                 .replace("TEMP_RIGHT", "右边").replace("TEMP_LEFT", "左边")
                 .replace("TEMP_RIGHT2", "右侧").replace("TEMP_LEFT2", "左侧"),
    # 前后对调
    lambda s: s.replace("前面", "TEMP_BACK").replace("后面", "TEMP_FRONT")
                 .replace("前方", "TEMP_BACK2").replace("后方", "TEMP_FRONT2")
                 .replace("TEMP_BACK", "后面").replace("TEMP_FRONT", "前面")
                 .replace("TEMP_BACK2", "后方").replace("TEMP_FRONT2", "前方"),
    # 颜色替换
    lambda s: s.replace("红色", "蓝色").replace("绿色", "紫色").replace("白色", "灰色"),
    # 添加物体幻觉
    lambda s: s + "。此外，画面中还隐约可见一只飞鸟掠过天空，以及远处地面上散落着若干碎石。",
    # 数字夸大
    lambda s: s.replace("两个人", "五个人").replace("一把", "三把").replace("一张", "四张")
                 .replace("一棵", "六棵").replace("一辆", "八辆"),
    # 空间关系颠倒
    lambda s: s.replace("上方", "TEMP").replace("下方", "上方").replace("TEMP", "下方")
                 .replace("上面", "TEMP2").replace("下面", "上面").replace("TEMP2", "下面"),
]


def image_to_base64(image_path: str) -> str:
    """将图片编码为 base64 字符串"""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def call_llava(image_path: str, prompt: str) -> str:
    """调用 Ollama LLaVA 模型"""
    b64 = image_to_base64(image_path)
    resp = requests.post(OLLAMA_API, json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "images": [b64],
        "stream": False,
        "options": {"temperature": OLLAMA_TEMPERATURE, "num_predict": OLLAMA_MAX_TOKENS}
    }, timeout=OLLAMA_TIMEOUT)
    if resp.status_code != 200:
        raise RuntimeError(f"Ollama error: {resp.status_code} {resp.text[:200]}")
    return resp.json()["response"].strip()


def introduce_errors(text: str) -> str:
    """对描述文本注入错误：必加幻觉 + 随机选 1 个关键词变换"""
    # 始终添加物体幻觉
    text = text.rstrip("。") + random.choice(HALLUCINATION_TEXTS)

    # 随机尝试关键词替换
    keyword_transforms = [
        lambda s: s.replace("左边", "TMP_R").replace("右边", "TMP_L")
                     .replace("左侧", "TMP_R2").replace("右侧", "TMP_L2")
                     .replace("TMP_R", "右边").replace("TMP_L", "左边")
                     .replace("TMP_R2", "右侧").replace("TMP_L2", "左侧"),
        lambda s: s.replace("红色", "蓝色").replace("绿色", "紫色").replace("白色", "灰色"),
        lambda s: s.replace("上面", "TMP2").replace("下面", "上面").replace("TMP2", "下面"),
        lambda s: s.replace("前面", "TMP3").replace("后面", "前面").replace("TMP3", "后面"),
    ]
    tf = random.choice(keyword_transforms)
    result = tf(text)

    # 如果关键词替换没变化，额外加一句错误描述
    if result == text:
        extra_errors = [
            "从另一个角度看，物体之间的空间关系似乎有所不同。",
            "光线方向与所述相反，可能因为拍摄角度造成的视觉误差。",
            "若仔细观察，部分细节与以上描述存在出入。",
        ]
        result += random.choice(extra_errors)

    return result


def main(sample: int = 0):
    """主函数
    Args:
        sample: 只处理前 N 张图片（0 = 全部）
    """
    images = sorted([
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith(SUPPORTED_IMAGE_EXTS)
    ])
    if not images:
        print(f"[ERROR] 未在 {IMAGE_DIR} 中找到图片。")
        return

    if sample > 0:
        images = images[:sample]

    total = len(images)
    est_sec = total * 35
    print(f"找到 {total} 张图片，使用 {OLLAMA_MODEL} 生成描述...")
    print(f"预计耗时: {est_sec // 60} 分 {est_sec % 60} 秒\n")

    start_time = time.time()
    rows = []
    failed = 0

    for i, img_name in enumerate(images):
        img_path = os.path.join(IMAGE_DIR, img_name)
        elapsed = time.time() - start_time
        eta = (elapsed / (i + 1)) * (total - i - 1) if i > 0 else 0

        print(f"[{i+1:03d}/{total}] {img_name}  "
              f"({elapsed:.0f}s elapsed, ETA {eta:.0f}s) ...")

        prompt_b = (
            "请用一段连贯的中文详细描述这张图片的场景，包括："
            "主体对象、色彩光影、空间相对位置关系。"
            "请直接输出描述文本，不要加任何前缀或说明。"
        )

        try:
            desc_b = call_llava(img_path, prompt_b)
            # 清理前缀
            for bad in ["描述：", "回答："]:
                if desc_b.startswith(bad):
                    desc_b = desc_b.split("：", 1)[-1].strip()
            desc_a = introduce_errors(desc_b)

        except Exception as e:
            print(f"  !! 失败: {e}")
            desc_b = f"（生成失败）"
            desc_a = f"（生成失败）"
            failed += 1

        rows.append({
            "image": f"{IMAGE_SERVER_URL}/{img_name}",
            "model_a_response": desc_a,
            "model_b_response": desc_b,
        })

        if (i + 1) % 10 == 0:
            print(f"  -- {i+1}/{total} done, {failed} failed --")
            time.sleep(2)

    # 写入 CSV
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["image", "model_a_response", "model_b_response"],
                                quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)

    total_time = time.time() - start_time
    print(f"\n{'='*50}")
    print(f"[OK] 完成! {OUTPUT_CSV}")
    print(f"     总计 {len(rows)} 条 | 失败 {failed} 条 | "
          f"耗时 {total_time//60:.0f}分{total_time%60:.0f}秒")
    print(f"     下一步: 导入到 Label Studio 项目")
    print(f"{'='*50}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="用 LLaVA 视觉模型生成多模态评测数据")
    parser.add_argument("--sample", "-n", type=int, default=0,
                        help="只处理前 N 张图片（默认 0 = 全部）")
    parser.add_argument("--resume-from", type=int, default=1,
                        help="从第 N 张图片开始（用于断点续跑）")
    args = parser.parse_args()
    main(sample=args.sample)
