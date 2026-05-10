#!/usr/bin/env python3
"""
图片下载脚本
从 巡检图片.json 下载图片并按产品分类保存
"""

import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# ============ 配置区 ============
SOURCE_FILE = "巡检图片.json"
OUTPUT_DIR = "images"
MAX_WORKERS = 5  # 并行下载数
REQUEST_DELAY = 0.3  # 请求间隔（秒）

# 产品分类映射（可根据实际任务调整）
PRODUCT_MAP = {
    "饮料": ["饮料图片.json"],
    "牛奶": ["牛奶图片.json"],
    "牙膏": ["牙膏图片.json"],
    "调味品": ["调味品.json"]
}
# =================================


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


def init_images_json():
    """初始化图片JSON文件"""
    for filename in PRODUCT_MAP.values():
        for f in filename:
            filepath = Path(OUTPUT_DIR) / f
            if not filepath.exists():
                filepath.write_text("[]")
                print(f"📄 创建: {f}")


def main():
    print("🚀 图片下载脚本启动")
    
    # 初始化JSON文件
    init_images_json()
    
    # 读取源数据
    if not os.path.exists(SOURCE_FILE):
        print(f"❌ 找不到 {SOURCE_FILE}")
        return
    
    with open(SOURCE_FILE, 'r') as f:
        data = json.load(f)
    
    task_count = len(data)
    total_images = sum(len(v) for v in data.values())
    print(f"📦 发现 {task_count} 个任务，共 {total_images} 张图片")
    
    # 统计
    stats = {name: {"total": 0, "success": 0, "failed": 0} for name in PRODUCT_MAP.keys()}
    stats["未分类"] = {"total": 0, "success": 0, "failed": 0}
    
    # 遍历任务下载
    for task_id, urls in data.items():
        for i, url in enumerate(urls, 1):
            filename = f"{task_id}_{i}.jpg"
            
            # 随机分配到某个分类（实际使用时可根据任务属性分配）
            category = list(PRODUCT_MAP.keys())[i % len(PRODUCT_MAP)]
            target_file = Path(OUTPUT_DIR) / PRODUCT_MAP[category][0]
            
            stats[category]["total"] += 1
            
            # 下载
            ok, result = download_single(url, f"{OUTPUT_DIR}/temp_{filename}")
            
            if ok:
                stats[category]["success"] += 1
                print(f"✅ [{category}] {filename}")
                
                # 移动到临时目录
                os.rename(f"{OUTPUT_DIR}/temp_{filename}", f"{OUTPUT_DIR}/{category}_{filename}")
            else:
                stats[category]["failed"] += 1
                print(f"❌ [{category}] {filename}: {result}")
            
            time.sleep(REQUEST_DELAY)
    
    # 输出统计
    print("\n📊 下载统计:")
    for name, stat in stats.items():
        if stat["total"] > 0:
            print(f"  {name}: {stat['success']}/{stat['total']} 成功")
    
    print("\n✅ 下载完成！")


if __name__ == "__main__":
    main()
