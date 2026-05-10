#!/usr/bin/env python3
"""
随机选取图片脚本
发帖时从指定分类随机选取1-3张图片
"""

import json
import random
import sys
from pathlib import Path

# ============ 配置区 ============
IMAGES_DIR = "images"

# 分类文件映射
CLASSIFY_FILES = {
    "饮料": "饮料图片.json",
    "牛奶": "牛奶图片.json",
    "牙膏": "牙膏图片.json",
    "调味品": "调味品.json"
}
# =================================


def pick_random_images(category=None, count=None):
    """
    随机选取图片
    
    Args:
        category: 产品分类（可选，默认随机）
        count: 选取数量（可选，默认1-3）
    
    Returns:
        list: 图片URL列表
    """
    # 确定分类
    if category is None:
        category = random.choice(list(CLASSIFY_FILES.keys()))
    
    if category not in CLASSIFY_FILES:
        print(f"❌ 未知分类: {category}")
        print(f"可用分类: {', '.join(CLASSIFY_FILES.keys())}")
        return []
    
    # 确定数量
    if count is None:
        count = random.randint(1, 3)
    
    # 读取图片列表
    filepath = Path(IMAGES_DIR) / CLASSIFY_FILES[category]
    
    if not filepath.exists():
        print(f"❌ 文件不存在: {filepath}")
        return []
    
    with open(filepath, 'r') as f:
        images = json.load(f)
    
    if not images:
        print(f"⚠️ {category} 分类暂无图片")
        return []
    
    # 随机选取
    selected = random.sample(images, min(count, len(images)))
    
    return selected


def main():
    """命令行入口"""
    # 默认随机
    category = None
    count = None
    
    # 解析参数
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg in CLASSIFY_FILES:
            category = arg
        else:
            print(f"❌ 未知分类: {arg}")
            print(f"可用: {', '.join(CLASSIFY_FILES.keys())}")
            sys.exit(1)
    
    if len(sys.argv) > 2:
        try:
            count = int(sys.argv[2])
        except ValueError:
            print(f"❌ 无效数量: {sys.argv[2]}")
            sys.exit(1)
    
    # 选取
    selected = pick_random_images(category, count)
    
    if selected:
        print(f"📷 选取 {len(selected)} 张图片:")
        for img in selected:
            print(f"  - {img['url']}")
    else:
        print("❌ 没有选中任何图片")


if __name__ == "__main__":
    main()
