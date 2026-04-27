from PIL import Image
import numpy as np
import os

def detect_diagram(image_path):
    """检测图片中的方法重载与重写对比diagram"""
    print(f"正在检测diagram: {image_path}")
    image = Image.open(image_path)
    width, height = image.size
    
    # 转换为numpy数组进行处理
    img_array = np.array(image)
    
    # 分析图片中的颜色分布，寻找可能的diagram区域
    # 方法重载与重写的diagram通常包含蓝色和橙色区域
    # 我们可以通过颜色阈值来检测这些区域
    
    # 简单的颜色检测逻辑
    blue_regions = []
    orange_regions = []
    
    # 扫描图片的顶部部分，因为diagram通常在页面上方
    scan_height = min(5000, height)
    
    for y in range(0, scan_height, 100):
        for x in range(0, width, 100):
            # 检查像素颜色
            if x + 50 < width and y + 50 < scan_height:
                # 取一个区域的平均颜色
                region = img_array[y:y+50, x:x+50]
                avg_color = np.mean(region, axis=(0, 1))
                
                # 检测蓝色区域（方法重载）
                if avg_color[2] > avg_color[0] and avg_color[2] > avg_color[1] and avg_color[2] > 100:
                    blue_regions.append((x, y))
                # 检测橙色区域（方法重写）
                elif avg_color[0] > avg_color[1] and avg_color[0] > avg_color[2] and avg_color[0] > 100:
                    orange_regions.append((x, y))
    
    # 分析检测到的区域，确定diagram的边界
    if blue_regions and orange_regions:
        # 计算边界
        all_regions = blue_regions + orange_regions
        min_x = min(r[0] for r in all_regions) - 50
        max_x = max(r[0] for r in all_regions) + 150
        min_y = min(r[1] for r in all_regions) - 50
        max_y = max(r[1] for r in all_regions) + 150
        
        # 确保边界在图片范围内
        min_x = max(0, min_x)
        max_x = min(width, max_x)
        min_y = max(0, min_y)
        max_y = min(height, max_y)
        
        print(f"检测到diagram区域: ({min_x}, {min_y}) - ({max_x}, {max_y})")
        return (min_x, min_y, max_x, max_y)
    else:
        print("未检测到diagram区域，使用默认区域")
        # 使用默认区域，覆盖图片的中间部分
        return (100, 1000, width - 100, 4000)

def extract_diagram(image_path, output_path):
    """提取方法重载与重写的对比diagram"""
    image = Image.open(image_path)
    diagram_box = detect_diagram(image_path)
    
    # 裁剪diagram区域
    diagram = image.crop(diagram_box)
    
    # 保存diagram
    diagram.save(output_path)
    print(f"已提取diagram并保存到: {output_path}")
    return output_path

def compress_image(image_path, output_path, quality=85):
    """压缩图片"""
    print(f"正在压缩图片: {image_path}")
    image = Image.open(image_path)
    
    # 压缩并保存
    image.save(output_path, optimize=True, quality=quality)
    print(f"已压缩图片并保存到: {output_path}")
    
    # 显示压缩前后的文件大小
    original_size = os.path.getsize(image_path)
    compressed_size = os.path.getsize(output_path)
    print(f"压缩前: {original_size / 1024:.2f} KB")
    print(f"压缩后: {compressed_size / 1024:.2f} KB")
    print(f"压缩率: {(1 - compressed_size / original_size) * 100:.2f}%")
    
    return output_path

def main():
    # 输入输出路径
    input_image = 'picture/relevant_content.png'
    diagram_output = 'md/example.png'
    compressed_output = 'picture/compressed_content.png'
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(diagram_output), exist_ok=True)
    os.makedirs(os.path.dirname(compressed_output), exist_ok=True)
    
    # 提取diagram
    extract_diagram(input_image, diagram_output)
    
    # 压缩图片
    compress_image(input_image, compressed_output)

if __name__ == "__main__":
    main()
