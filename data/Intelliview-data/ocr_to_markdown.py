import pytesseract
from PIL import Image
import re
import os

# 设置Tesseract OCR路径
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def ocr_image_to_text(image_path):
    """使用OCR识别图像中的文字"""
    image = Image.open(image_path)
    # 使用Tesseract OCR识别文字，启用段落分割
    text = pytesseract.image_to_string(image, lang='chi_sim+eng', config='--psm 6')
    return text

def format_text_to_markdown(text):
    """将识别的文字转换为Markdown格式"""
    lines = text.split('\n')
    markdown_lines = []
    
    # 状态变量
    in_code_block = False
    in_table = False
    table_header = []
    table_rows = []
    
    for line in lines:
        # 去除行尾空格
        line = line.rstrip()
        
        # 处理标题
        if re.match(r'^\s*#{1,6}\s+', line):
            markdown_lines.append(line)
        # 处理列表
        elif re.match(r'^\s*[-*+]\s+', line):
            markdown_lines.append(line)
        elif re.match(r'^\s*\d+\.\s+', line):
            markdown_lines.append(line)
        # 处理代码块
        elif '```' in line:
            in_code_block = not in_code_block
            markdown_lines.append(line)
        # 处理表格
        elif '|' in line:
            if not in_table:
                in_table = True
                table_header = line.split('|')
                markdown_lines.append(line)
            else:
                table_rows.append(line)
                markdown_lines.append(line)
        # 处理空行
        elif line.strip() == '':
            markdown_lines.append('')
        # 处理普通文本
        else:
            markdown_lines.append(line)
    
    return '\n'.join(markdown_lines)

def detect_watermarks(image_path):
    """检测图像中的水印区域"""
    image = Image.open(image_path)
    width, height = image.size
    watermarks = []
    
    # 简单的水印检测逻辑
    # 这里使用文字识别来检测包含"mianshiya"或"面试鸭"的区域
    data = pytesseract.image_to_data(image, lang='chi_sim+eng', output_type=pytesseract.Output.DICT)
    
    for i, text in enumerate(data['text']):
        if 'mianshiya' in text.lower() or '面试鸭' in text:
            x = data['left'][i]
            y = data['top'][i]
            w = data['width'][i]
            h = data['height'][i]
            # 扩展边界以确保捕获完整水印
            x = max(0, x - 10)
            y = max(0, y - 10)
            w = min(width - x, w + 20)
            h = min(height - y, h + 20)
            watermarks.append((x, y, w, h))
    
    return watermarks

def extract_and_save_watermarks(image_path, output_dir):
    """提取并保存水印区域"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    image = Image.open(image_path)
    watermarks = detect_watermarks(image_path)
    watermark_files = []
    
    for i, (x, y, w, h) in enumerate(watermarks):
        # 裁剪水印区域
        watermark = image.crop((x, y, x + w, y + h))
        # 保存水印图像
        watermark_path = os.path.join(output_dir, f'watermark_{i + 1}.png')
        watermark.save(watermark_path)
        watermark_files.append(watermark_path)
    
    return watermark_files

def replace_watermarks_with_references(markdown_text, watermark_files):
    """在Markdown文本中替换水印为图片引用"""
    # 简单的替换逻辑，实际应用中可能需要更复杂的定位
    for i, watermark_file in enumerate(watermark_files):
        # 生成相对路径
        relative_path = os.path.relpath(watermark_file, os.path.dirname('md')).replace('\\', '/')
        # 在文本中查找水印位置并替换
        markdown_text = markdown_text.replace('面试鸭', f'![水印]({relative_path})')
        markdown_text = markdown_text.replace('mianshiya', f'![水印]({relative_path})')
    
    return markdown_text

def main():
    # 输入输出路径
    compressed_image_path = 'picture/compressed_image.png'
    output_markdown_path = 'md/output.md'
    watermark_dir = 'picture/watermarks'
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(output_markdown_path), exist_ok=True)
    os.makedirs(watermark_dir, exist_ok=True)
    
    # 1. OCR识别图像文字
    print("正在进行OCR识别...")
    text = ocr_image_to_text(compressed_image_path)
    
    # 2. 转换为Markdown格式
    print("正在转换为Markdown格式...")
    markdown_text = format_text_to_markdown(text)
    
    # 3. 提取并保存水印
    print("正在处理水印...")
    watermark_files = extract_and_save_watermarks(compressed_image_path, watermark_dir)
    
    # 4. 替换水印为图片引用
    if watermark_files:
        print("正在替换水印为图片引用...")
        markdown_text = replace_watermarks_with_references(markdown_text, watermark_files)
    
    # 5. 保存Markdown文件
    print("正在保存Markdown文件...")
    with open(output_markdown_path, 'w', encoding='utf-8') as f:
        f.write(markdown_text)
    
    print(f"处理完成！Markdown文件已保存到: {output_markdown_path}")
    print(f"水印文件已保存到: {watermark_dir}")

if __name__ == "__main__":
    main()
