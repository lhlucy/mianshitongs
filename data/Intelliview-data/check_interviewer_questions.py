import requests
from bs4 import BeautifulSoup

# 检查多个题目页面是否包含面试官追问
question_urls = [
    'https://www.mianshiya.com/bank/1787463103423897602/question/1780933294490152961',
    'https://www.mianshiya.com/bank/1787463103423897602/question/1780933294477570050',
    'https://www.mianshiya.com/bank/1787463103423897602/question/1780933294427238401',
    'https://www.mianshiya.com/bank/1787463103423897602/question/1780933294557261825'
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

print('=== 检查多个题目页面是否包含面试官追问 ===')

for url in question_urls:
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 获取页面标题
        title = soup.find('h1')
        title_text = title.get_text(strip=True) if title else 'No title'
        
        # 检查是否包含关键词
        all_text = soup.get_text()
        has_interviewer = '面试官' in all_text
        has_zhuiwen = '追问' in all_text
        has_answer_focus = '回答重点' in all_text
        
        print(f'\n题目: {title_text}')
        print(f'包含"面试官": {has_interviewer}')
        print(f'包含"追问": {has_zhuiwen}')
        print(f'包含"回答重点": {has_answer_focus}')
        
        # 如果包含面试官或追问，显示内容预览
        if has_interviewer or has_zhuiwen:
            if has_interviewer:
                index = all_text.find('面试官')
                print('面试官内容预览:', all_text[index:index+200])
            if has_zhuiwen:
                index = all_text.find('追问')
                print('追问内容预览:', all_text[index:index+200])
        
    except Exception as e:
        print(f'\n检查 {url} 失败: {e}')

print('\n=== 检查完成 ===')
