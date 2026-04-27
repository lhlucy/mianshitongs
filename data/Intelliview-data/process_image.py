#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图像处理脚本
- 提取回答讨论部分以上的内容
- 压缩图片以减小文件体积
- 保持图像质量
"""

import os
from PIL import Image
import numpy as np
import cv2


def load_image(image_path):
    """加载图像"""
    try:
        image = Image.open(image_path)
        print(f"成功加载图像: {image_path}")
        print(f"图像尺寸: {image.size}")
        print(f"图像模式: {image.mode}")
        return image
    except Exception as e:
        print(f"加载图像失败: {e}")
        return None


def detect_discussion_section(image):
    """
    检测回答讨论部分
    注: 由于没有OCR功能，这里使用简化的方法
    假设回答讨论部分在图像的下半部分
    """
    width, height = image.size
    # 假设回答讨论部分在图像的后1/4部分
    discussion_start = int(height * 0.75)
    print(f"检测到回答讨论部分开始位置: {discussion_start}")
    return discussion_start


def crop_image(image, discussion_start):
    """裁剪图像，提取回答讨论部分以上的内容"""
    width, height = image.size
    # 裁剪到回答讨论部分以上
    cropped_image = image.crop((0, 0, width, discussion_start))
    print(f"裁剪后图像尺寸: {cropped_image.size}")
    return cropped_image


def compress_image(image, output_path, quality=85):
    """压缩图像并保存"""
    try:
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 保存压缩后的图像
        image.save(output_path, 'PNG', quality=quality, optimize=True)
        print(f"成功保存压缩图像到: {output_path}")
        
        # 计算文件大小
        original_size = os.path.getsize(output_path)
        print(f"压缩后文件大小: {original_size / 1024:.2f} KB")
        
        return True
    except Exception as e:
        print(f"保存压缩图像失败: {e}")
        return False


def process_image(input_path, output_path):
    """处理图像的主函数"""
    print(f"开始处理图像: {input_path}")
    
    # 加载图像
    image = load_image(input_path)
    if not image:
        return False
    
    # 检测回答讨论部分
    discussion_start = detect_discussion_section(image)
    
    # 裁剪图像
    cropped_image = crop_image(image, discussion_start)
    
    # 压缩并保存图像
    success = compress_image(cropped_image, output_path)
    
    if success:
        print("图像处理完成!")
    else:
        print("图像处理失败!")
    
    return success


if __name__ == "__main__":
    # 输入图像路径
    input_image = "c:\\zjj\\code\\ai-mianshi\\lingshu\\data\\Intelliview-data\\picture\\original_image.png"
    
    # 输出压缩图像路径
    output_image = "c:\\zjj\\code\\ai-mianshi\\lingshu\\data\\Intelliview-data\\picture\\compressed_image.png"
    
    # 处理图像
    process_image(input_image, output_image)
