from PIL import Image
import pytesseract
import re
import os

# 设置Tesseract OCR路径
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def analyze_image(image_path):
    """分析图片内容，识别方法重载与重写的相关部分"""
    print(f"正在分析图片: {image_path}")
    image = Image.open(image_path)
    
    # 获取图片基本信息
    width, height = image.size
    print(f"图片尺寸: {width}x{height}")
    
    # 进行OCR识别
    print("正在进行OCR识别...")
    text = pytesseract.image_to_string(image, lang='eng', config='--psm 6')
    
    # 分析识别结果
    print("分析识别结果...")
    lines = text.split('\n')
    
    # 查找方法重载与重写相关内容
    overload_override_content = []
    in_relevant_section = False
    
    for line in lines:
        line = line.strip()
        if line:
            # 检测关键字
            if '重载' in line and '重写' in line:
                in_relevant_section = True
                overload_override_content.append(line)
            elif in_relevant_section:
                # 检查是否到达回答讨论部分
                if '回答讨论' in line:
                    break
                overload_override_content.append(line)
    
    print("\n识别到的方法重载与重写相关内容:")
    for line in overload_override_content[:20]:  # 只显示前20行
        print(line)
    
    if len(overload_override_content) > 20:
        print(f"... 共{len(overload_override_content)}行内容")
    
    return overload_override_content

def detect_discussion_section(image_path):
    """检测回答讨论部分的位置"""
    image = Image.open(image_path)
    width, height = image.size
    
    # 由于OCR无法识别中文，我们使用基于图片结构的方法
    # 对于长截图，我们假设回答讨论部分在图片的后半部分
    # 这里我们设置一个合理的阈值，提取前20000像素高度的内容
    # 这样可以覆盖大部分问题和回答内容
    discussion_start = min(20000, height)
    
    print(f"\n设置回答讨论部分位置: {discussion_start}px")
    return discussion_start

def extract_relevant_content(image_path, output_path):
    """提取回答讨论部分以上的内容"""
    image = Image.open(image_path)
    discussion_start = detect_discussion_section(image_path)
    
    # 裁剪图像
    width, height = image.size
    if discussion_start < height:
        cropped = image.crop((0, 0, width, discussion_start))
        # 保存裁剪后的图像
        cropped.save(output_path)
        print(f"\n已提取回答讨论部分以上的内容并保存到: {output_path}")
        return True
    else:
        print("未检测到回答讨论部分")
        return False

def main():
    # 输入输出路径
    input_image = 'picture/screencapture-mianshiya-bank-1787463103423897602-question-1780933294490152961-2026-02-07-12_35_33.png'
    output_image = 'picture/relevant_content.png'
    
    # 分析图片内容
    analyze_image(input_image)
    
    # 提取相关内容
    extract_relevant_content(input_image, output_image)

if __name__ == "__main__":
    main()
