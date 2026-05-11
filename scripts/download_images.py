#!/usr/bin/env python3
"""
图片下载脚本
从 images/ 目录的4个JSON文件读取图片URL并下载到本地
"""

import json
import os
import time
import urllib.request
from pathlib import Path

# ============ 配置区 ============
IMAGES_DIR = "images"
PRODUCT_FILES = ["饮料图片.json", "牛奶图片.json", "牙膏图片.json", "调味品.json"]
LOCAL_DIR = "images/本地"
MAX_WORKERS = 5  # 并行下载数
REQUEST_DELAY = 0.3  # 请求间隔（秒）
# ===================================


def download_single(url, filepath):
    """下载单张图片"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            with open(filepath, 'wb') as f:
                f.write(response.read())
        return True, filepath
    except Exception as e:
        return False, str(e)


def download_from_json(json_path, category):
    """从单个JSON文件下载图片"""
    if not os.path.exists(json_path):
        print(f"⚠️  找不到 {json_path}，跳过")
        return 0, 0

    with open(json_path, 'r') as f:
        data = json.load(f)

    if not isinstance(data, list):
        print(f"❌ {json_path} 格式错误，应为数组")
        return 0, 0

    # 创建本地目录
    local_category_dir = Path(LOCAL_DIR) / category
    local_category_dir.mkdir(parents=True, exist_ok=True)

    success = 0
    failed = 0

    for i, item in enumerate(data):
        if isinstance(item, str):
            url = item
            filename = f"{i+1}.jpg"
        elif isinstance(item, dict) and "url" in item:
            url = item["url"]
            filename = item.get("filename", f"{i+1}.jpg")
        else:
            failed += 1
            continue

        filepath = local_category_dir / filename

        # 跳过已存在的文件
        if filepath.exists():
            success += 1
            continue

        ok, result = download_single(url, filepath)
        if ok:
            success += 1
            print(f"✅ [{category}] {filename}")
        else:
            failed += 1
            print(f"❌ [{category}] {filename}: {result}")

        time.sleep(REQUEST_DELAY)

    return success, failed


def main():
    print("🚀 图片下载脚本启动")

    total_success = 0
    total_failed = 0

    for json_file in PRODUCT_FILES:
        json_path = Path(IMAGES_DIR) / json_file
        category = json_file.replace("图片.json", "").replace(".json", "")
        print(f"\n📦 处理 {json_file}...")
        success, failed = download_from_json(str(json_path), category)
        total_success += success
        total_failed += failed
        print(f"   完成: 成功 {success}, 失败 {failed}")

    print(f"\n📊 总计: 成功 {total_success}, 失败 {total_failed}")
    print("✅ 下载完成！")


if __name__ == "__main__":
    main()
