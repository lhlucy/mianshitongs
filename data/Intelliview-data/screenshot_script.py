#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用Playwright截取网页长图（支持用户登录）
"""

from playwright.sync_api import sync_playwright
import time
import traceback


def capture_full_page_screenshot(url, output_file):
    """截取网页长图直到回答讨论部分"""
    print(f"开始截取网页: {url}")
    print(f"保存截图到: {output_file}")
    
    try:
        with sync_playwright() as p:
            # 启动浏览器
            browser = p.chromium.launch(
                headless=False,  # 非无头模式，便于用户登录
                slow_mo=50  # 慢动作，便于观察
            )
            
            # 创建新页面
            page = browser.new_page()
            
            try:
                # 导航到目标页面
                print("正在打开网页...")
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                
                # 等待页面加载完成
                time.sleep(2)
                
                # 提示用户操作
                print("\n=== 操作提示 ===")
                print("请在打开的浏览器中完成以下操作:")
                print("1. 完成登录（如果需要）")
                print("2. 滚动到回答讨论部分")
                print("3. 确保要截图的内容都在页面上可见")
                print("\n准备就绪后，按Enter键开始截图...")
                input()
                
                # 等待用户操作完成
                time.sleep(1)
                
                # 直接截取长图，不进行任何页面操作
                print("\n正在截取长图...")
                
                # 使用try-except捕获截图过程中的错误
                try:
                    page.screenshot(
                        path=output_file,
                        full_page=True,
                        type="png"
                    )
                    print(f"\n截图成功保存到: {output_file}")
                    print("\n=== 操作完成 ===")
                except Exception as screenshot_error:
                    print(f"\n截图过程中发生错误: {screenshot_error}")
                    print("尝试使用备用截图方法...")
                    
                    # 备用方法：使用默认视口大小
                    try:
                        page.set_viewport_size({"width": 1366, "height": 768})
                        time.sleep(1)
                        page.screenshot(
                            path=output_file,
                            full_page=True,
                            type="png"
                        )
                        print(f"\n备用方法截图成功，保存到: {output_file}")
                        print("\n=== 操作完成 ===")
                    except Exception as backup_error:
                        print(f"\n备用方法也失败了: {backup_error}")
                        print("\n=== 操作失败 ===")
                        
            except Exception as e:
                print(f"\n发生错误: {e}")
                print("错误详情:")
                traceback.print_exc()
                print("\n=== 操作失败 ===")
            finally:
                # 关闭浏览器
                try:
                    browser.close()
                    print("浏览器已关闭")
                except:
                    pass
            
    except Exception as e:
        print(f"\n初始化失败: {e}")
        print("错误详情:")
        traceback.print_exc()


if __name__ == "__main__":
    # 目标URL
    target_url = "https://www.mianshiya.com/bank/1787463103423897602/question/1780933294490152961#heading-0"
    
    # 输出文件路径
    output_file = "c:\\zjj\\code\\ai-mianshi\\lingshu\\data\\Intelliview-data\\screenshot.png"
    
    # 执行截图
    capture_full_page_screenshot(target_url, output_file)
