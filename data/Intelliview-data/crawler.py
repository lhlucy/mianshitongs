#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据爬取模块
支持从GitHub和面试网站爬取面试题
"""

import requests
import json
import os
import time
import re
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urljoin

class Crawler:
    """爬虫基类"""
    
    def __init__(self, name):
        self.name = name
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        print(f"初始化爬虫: {self.name}")
    
    def crawl(self):
        """开始爬取"""
        raise NotImplementedError
    
    def get(self, url, **kwargs):
        """发送GET请求"""
        try:
            response = self.session.get(url, timeout=15, **kwargs)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"请求失败: {url}, 错误: {e}")
            return None
    
    def save_data(self, data, filename):
        """保存数据"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"保存数据到: {filename}")


class GitHubCrawler(Crawler):
    """GitHub爬虫"""
    
    def __init__(self):
        super().__init__("GitHub爬虫")
        self.github_api_url = "https://api.github.com"
        self.repos = [
            "CyC2018/CS-Notes",
            "doocs/advanced-java",
            "Snailclimb/JavaGuide",
            "0voice/backend-interview"
        ]
    
    def crawl(self):
        """爬取GitHub仓库"""
        print("开始爬取GitHub仓库...")
        all_data = []
        
        for repo in self.repos:
            try:
                repo_data = self.crawl_repository(repo)
                all_data.extend(repo_data)
                print(f"爬取仓库 {repo} 完成, 抓取 {len(repo_data)} 条数据")
                time.sleep(2)  # 避免请求过快
            except Exception as e:
                print(f"爬取仓库 {repo} 失败: {e}")
        
        print(f"GitHub爬虫完成, 总计抓取 {len(all_data)} 条数据")
        return all_data
    
    def crawl_repository(self, repo):
        """爬取单个仓库"""
        data_list = []
        contents_url = f"{self.github_api_url}/repos/{repo}/contents"
        
        response = self.get(contents_url)
        if not response:
            return data_list
        
        try:
            items = response.json()
            print(f"仓库 {repo} 根目录内容: {[item.get('name') for item in items]}")
            for item in items:
                if item.get('type') == 'dir':
                    dir_name = item.get('name')
                    print(f"检查目录: {dir_name}")
                    if self.is_interview_related(dir_name) or '面试' in dir_name or 'interview' in dir_name.lower():
                        dir_url = item.get('url')
                        print(f"爬取目录: {dir_name}")
                        data_list.extend(self.crawl_directory(dir_url, repo))
                elif item.get('type') == 'file' and item.get('name').endswith('.md'):
                    # 直接检查根目录的Markdown文件
                    if self.is_interview_content(item.get('name'), item.get('name')):
                        file_data = self.crawl_file(item, repo)
                        if file_data:
                            data_list.append(file_data)
        except Exception as e:
            print(f"解析仓库 {repo} 失败: {e}")
        
        return data_list
    
    def crawl_directory(self, dir_url, repo):
        """爬取目录"""
        data_list = []
        response = self.get(dir_url)
        
        if not response:
            return data_list
        
        try:
            items = response.json()
            print(f"目录内容数量: {len(items)}")
            
            for item in items:
                item_name = item.get('name')
                
                # 跳过无关目录和文件
                if self.is_skip_item(item_name):
                    print(f"跳过: {item_name}")
                    continue
                
                if item.get('type') == 'file' and item.get('name').endswith('.md'):
                    print(f"爬取文件: {item_name}")
                    file_data = self.crawl_file(item, repo)
                    if file_data:
                        data_list.append(file_data)
                    time.sleep(1)  # 增加延迟
                elif item.get('type') == 'dir':
                    sub_dir_name = item.get('name')
                    print(f"检查子目录: {sub_dir_name}")
                    if self.is_interview_related(sub_dir_name) or 'Java' in sub_dir_name or '面试' in sub_dir_name:
                        print(f"爬取子目录: {sub_dir_name}")
                        sub_dir_url = item.get('url')
                        data_list.extend(self.crawl_directory(sub_dir_url, repo))
                        time.sleep(2)  # 增加延迟
        except Exception as e:
            print(f"解析目录失败: {e}")
        
        return data_list
    
    def is_skip_item(self, item_name):
        """判断是否跳过项目"""
        skip_patterns = [
            '_style', 'tests', 'test', 'assets', 'images', 'css', 'js',
            'node_modules', '.git', '.github', 'dist', 'build', 'vendor',
            'prism', 'README', 'readme', 'CHANGELOG', 'changelog'
        ]
        return any(pattern in item_name for pattern in skip_patterns)
    
    def crawl_file(self, file_item, repo):
        """爬取文件"""
        file_name = file_item.get('name')
        file_url = file_item.get('html_url')
        download_url = file_item.get('download_url')
        
        print(f"爬取文件: {file_name}")
        
        response = self.get(download_url)
        if not response:
            return None
        
        content = response.text
        title = self.extract_title(content, file_name)
        
        if not self.is_interview_content(content, title):
            return None
        
        data = {
            'title': title,
            'content': content,
            'source': f"GitHub - {repo}",
            'url': file_url,
            'crawled_at': datetime.now().isoformat(),
            'tags': self.extract_tags(content, title),
            'category': '面试题'
        }
        
        return data
    
    def extract_title(self, content, file_name):
        """提取标题"""
        match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
        if match:
            return match.group(1).strip()
        return file_name.replace('.md', '')
    
    def extract_tags(self, content, title):
        """提取标签"""
        tags = []
        keywords = {
            'Java': ['java'],
            'Spring': ['spring'],
            '并发编程': ['并发', 'thread', 'concurrent'],
            'JVM': ['jvm'],
            '数据库': ['数据库', 'mysql', 'database'],
            'Redis': ['redis'],
            '算法': ['算法', 'algorithm'],
            '操作系统': ['操作系统', 'os'],
            '网络': ['网络', 'network', 'tcp', 'ip']
        }
        
        text = (title + ' ' + content).lower()
        for tag, keyword_list in keywords.items():
            for keyword in keyword_list:
                if keyword in text:
                    tags.append(tag)
                    break
        
        return tags
    
    def is_interview_related(self, dir_name):
        """判断是否与面试相关"""
        keywords = ['interview', '面试', '面经', 'questions', '题', 'faq', 'guide', 'notes']
        dir_lower = dir_name.lower()
        result = any(keyword in dir_lower for keyword in keywords) or dir_name in ['docs', '面试题', 'interview']
        print(f"目录 {dir_name} 是否与面试相关: {result}")
        return result
    
    def is_interview_content(self, content, title):
        """判断是否为面试内容"""
        keywords = ['面试', '面经', '问题', '答案', '解析', 'interview', 'question', 'answer']
        text = (title + ' ' + content).lower()
        return any(keyword in text for keyword in keywords)


class InterviewSiteCrawler(Crawler):
    """面试网站爬虫"""
    
    def __init__(self):
        super().__init__("面试网站爬虫")
        self.sites = [
            "https://www.mianshiya.com"
        ]
    
    def crawl(self):
        """爬取面试网站"""
        print("开始爬取面试网站...")
        all_data = []
        
        for site in self.sites:
            try:
                site_data = self.crawl_site(site)
                all_data.extend(site_data)
                print(f"爬取网站 {site} 完成, 抓取 {len(site_data)} 条数据")
                time.sleep(2)
            except Exception as e:
                print(f"爬取网站 {site} 失败: {e}")
        
        print(f"面试网站爬虫完成, 总计抓取 {len(all_data)} 条数据")
        return all_data
    
    def crawl_site(self, site):
        """爬取单个网站"""
        data_list = []
        
        if 'mianshiya' in site:
            data_list.extend(self.crawl_mianshiya(site))
        
        return data_list
    
    def crawl_mianshiya(self, site):
        """爬取面试鸭网站"""
        data_list = []
        java_url = f"{site}/category/java"
        
        print(f"爬取面试鸭Java分类: {java_url}")
        response = self.get(java_url)
        if not response:
            return data_list
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 打印页面结构以便调试
        print("页面标题:", soup.title.text if soup.title else "无标题")
        
        # 提取题目列表（使用Ant Design组件的选择器）
        question_elements = soup.select('.ant-card')
        print(f"找到ant-card数量: {len(question_elements)}")
        
        for i, element in enumerate(question_elements):
            try:
                print(f"处理卡片 {i+1}/{len(question_elements)}")
                
                # 尝试不同的选择器找到标题链接
                title_element = None
                selectors = [
                    '.ant-card-meta-title a',
                    '.ant-card-title a',
                    '.ant-typography a',
                    'a[href*="bank"]',  # 题库链接
                    'a[href*="tag"]',    # 标签链接
                    'a'
                ]
                
                for selector in selectors:
                    title_element = element.select_one(selector)
                    if title_element:
                        print(f"使用选择器 '{selector}' 找到标题元素")
                        break
                
                if title_element:
                    print(f"处理题目 {i+1}/{len(question_elements)}")
                    # 首先解析当前卡片
                    question_data = self.parse_mianshiya_question(element, site)
                    if question_data:
                        data_list.append(question_data)
                        print(f"成功抓取题目: {question_data['title']}")
                        time.sleep(1)  # 避免请求过快
                    
                    # 检查是否为题库页面，如果是则深入爬取具体题目
                    title = title_element.text.strip()
                    question_url = urljoin(site, title_element.get('href'))
                    
                    if 'bank' in question_url:
                        print(f"发现题库页面: {title}, 深入爬取具体题目")
                        bank_questions = self.crawl_mianshiya_bank(question_url, site)
                        data_list.extend(bank_questions)
                        print(f"从题库 {title} 中抓取了 {len(bank_questions)} 个具体题目")
                        time.sleep(2)  # 避免请求过快
                else:
                    print(f"卡片 {i+1} 中未找到标题链接")
            except Exception as e:
                print(f"解析面试鸭题目失败: {e}")
        
        # 处理分页（使用Ant Design的分页组件）
        pagination = soup.select('.ant-pagination a')
        print(f"找到分页链接数量: {len(pagination)}")
        for page_link in pagination:
            print(f"分页链接: {page_link.text} -> {page_link.get('href')}")
            if '下一页' in page_link.text:
                next_page_url = urljoin(site, page_link.get('href'))
                if next_page_url:
                    print(f"爬取下一页: {next_page_url}")
                    data_list.extend(self.crawl_mianshiya_page(next_page_url, site))
                break
        
        return data_list
    
    def crawl_mianshiya_bank(self, bank_url, site):
        """爬取题库页面中的具体题目"""
        data_list = []
        print(f"爬取题库页面: {bank_url}")
        
        response = self.get(bank_url)
        if not response:
            return data_list
        
        soup = BeautifulSoup(response.text, 'html.parser')
        print(f"题库页面标题: {soup.title.text if soup.title else '无标题'}")
        
        # 尝试找到题目列表
        question_elements = []
        selectors = [
            '.question-list .question-item',
            '#questionBankList .ant-list-item',
            '.ant-list-item',
            'tr',  # 表格行
            'li'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                question_elements = elements
                print(f"使用选择器 '{selector}' 找到 {len(elements)} 个题目")
                break
        
        if not question_elements:
            print("未找到题目列表")
            return data_list
        
        for i, element in enumerate(question_elements):
            try:
                print(f"处理题库中的题目 {i+1}/{len(question_elements)}")
                
                # 尝试找到题目链接
                question_link = None
                link_selectors = [
                    'a[href*="question"]',
                    'a',
                    '.question-title a'
                ]
                
                for selector in link_selectors:
                    question_link = element.select_one(selector)
                    if question_link:
                        print(f"使用选择器 '{selector}' 找到题目链接")
                        break
                
                if question_link:
                    question_url = urljoin(site, question_link.get('href'))
                    question_title = question_link.text.strip()
                    
                    print(f"爬取具体题目: {question_title}")
                    print(f"题目详情URL: {question_url}")
                    
                    # 爬取题目详情页面
                    question_detail = self.crawl_mianshiya_question_detail(question_url, site)
                    if question_detail:
                        data_list.append(question_detail)
                        print(f"成功抓取题目详情: {question_detail['title']}")
                        time.sleep(1)  # 避免请求过快
            except Exception as e:
                print(f"解析题库题目失败: {e}")
        
        return data_list
    
    def crawl_mianshiya_question_detail(self, question_url, site):
        """爬取具体题目的详细内容"""
        print(f"爬取题目详情: {question_url}")
        
        response = self.get(question_url)
        if not response:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        print(f"详情页标题: {soup.title.text if soup.title else '无标题'}")
        
        # 提取标题
        title_element = soup.select_one('h1') or soup.select_one('.ant-typography') or soup.select_one('.question-title')
        if not title_element:
            return None
        
        title = title_element.text.strip()
        print(f"题目标题: {title}")
        
        # 提取内容
        content_element = None
        selectors = [
            '.question-content',
            '.ant-card-body',
            '.content',
            '.article-content',
            '.post-content',
            '.ant-typography',
            'main',
            '.main',
            '.container',
            'body'
        ]
        
        for selector in selectors:
            content_element = soup.select_one(selector)
            if content_element:
                print(f"使用选择器 '{selector}' 找到内容")
                break
        
        if not content_element:
            print("无法找到内容元素")
            return None
        
        # 提取内容
        content = content_element.get_text(separator='\n', strip=True)
        print(f"提取到内容长度: {len(content)} 字符")
        
        # 确保内容不为空
        if not content or len(content) < 50:
            print(f"内容过短，可能不是有效题目: {content[:100]}...")
            return None
        
        # 转换为Markdown
        content = self.html_to_markdown(content_element.prettify())
        
        # 构建数据结构
        data = {
            'title': title,
            'content': content,
            'source': '面试鸭',
            'url': question_url,
            'crawled_at': datetime.now().isoformat(),
            'tags': self.extract_mianshiya_tags(soup, title),
            'category': '面试题'
        }
        
        print(f"成功构建题目详情数据: {title}")
        return data
    
    def crawl_mianshiya_page(self, page_url, site):
        """爬取分页"""
        data_list = []
        response = self.get(page_url)
        
        if not response:
            return data_list
        
        soup = BeautifulSoup(response.text, 'html.parser')
        question_elements = soup.select('.question-list .question-item')
        
        for element in question_elements:
            try:
                question_data = self.parse_mianshiya_question(element, site)
                if question_data:
                    data_list.append(question_data)
                    time.sleep(1)
            except Exception as e:
                print(f"解析面试鸭题目失败: {e}")
        
        return data_list
    
    def parse_mianshiya_question(self, element, site):
        """解析面试鸭题目"""
        # 从Ant Design卡片中提取标题和链接
        title_element = element.select_one('a')
        if not title_element:
            return None
        
        title = title_element.text.strip()
        question_url = urljoin(site, title_element.get('href'))
        
        print(f"爬取面试鸭题目: {title}")
        print(f"题目URL: {question_url}")
        
        # 检查URL是否有效
        if not question_url or 'http' not in question_url:
            print(f"无效的URL: {question_url}")
            return None
        
        response = self.get(question_url)
        if not response:
            print(f"无法获取题目详情页: {question_url}")
            return None
        
        print(f"成功获取题目详情页，状态码: {response.status_code}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 打印详情页的基本信息
        print(f"详情页标题: {soup.title.text if soup.title else '无标题'}")
        
        # 尝试不同的选择器找到内容
        content_element = None
        selectors = [
            '.question-content',
            '.ant-card-body',
            '.content',
            '.article-content',
            '.post-content',
            '.ant-typography',
            'main',
            '.main',
            '.container',
            'body'
        ]
        
        for selector in selectors:
            content_element = soup.select_one(selector)
            if content_element:
                print(f"使用选择器 '{selector}' 找到内容")
                break
        
        if not content_element:
            print("无法找到内容元素")
            return None
        
        # 提取内容
        content = content_element.get_text(separator='\n', strip=True)
        print(f"提取到内容长度: {len(content)} 字符")
        
        # 确保内容不为空
        if not content or len(content) < 50:
            print(f"内容过短，可能不是有效题目: {content[:100]}...")
            return None
        
        # 转换为Markdown
        content = self.html_to_markdown(content_element.prettify())
        
        # 构建数据结构
        data = {
            'title': title,
            'content': content,
            'source': '面试鸭',
            'url': question_url,
            'crawled_at': datetime.now().isoformat(),
            'tags': self.extract_mianshiya_tags(soup, title),
            'category': '面试题'
        }
        
        print(f"成功构建题目数据: {title}")
        return data
    
    def extract_mianshiya_tags(self, soup, title):
        """提取面试鸭标签"""
        tags = []
        
        # 从页面提取标签
        tag_elements = soup.select('.question-tags .tag')
        for tag_element in tag_elements:
            tags.append(tag_element.text.strip())
        
        # 基于关键词提取
        keywords = {
            'Java': ['java'],
            'Spring': ['spring'],
            '并发编程': ['并发'],
            'JVM': ['jvm'],
            '数据库': ['数据库'],
            'Redis': ['redis']
        }
        
        text = (title + ' ' + soup.get_text()).lower()
        for tag, keyword_list in keywords.items():
            for keyword in keyword_list:
                if keyword in text and tag not in tags:
                    tags.append(tag)
                    break
        
        return tags
    
    def html_to_markdown(self, html):
        """HTML转Markdown"""
        # 简单的转换，实际项目中可以使用更专业的库
        soup = BeautifulSoup(html, 'html.parser')
        
        # 处理标题
        for h1 in soup.find_all('h1'):
            h1.insert_before('# ')
            h1.unwrap()
        for h2 in soup.find_all('h2'):
            h2.insert_before('## ')
            h2.unwrap()
        for h3 in soup.find_all('h3'):
            h3.insert_before('### ')
            h3.unwrap()
        
        # 处理段落
        for p in soup.find_all('p'):
            p.insert_after('\n\n')
        
        # 处理列表
        for ul in soup.find_all('ul'):
            for li in ul.find_all('li'):
                li.insert_before('- ')
            ul.unwrap()
        
        # 处理链接
        for a in soup.find_all('a'):
            href = a.get('href')
            text = a.text
            if href:
                a.replace_with(f"[{text}]({href})")
        
        # 处理代码块
        for pre in soup.find_all('pre'):
            code = pre.find('code')
            if code:
                code_text = code.text
                pre.replace_with(f"```\n{code_text}\n```")
        
        return soup.get_text().strip()


class DataProcessor:
    """数据处理器"""
    
    def __init__(self, output_dir='../'):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
    
    def process_data(self, raw_data):
        """处理数据"""
        print(f"开始处理数据, 共 {len(raw_data)} 条")
        
        processed_data = []
        unique_titles = set()
        
        for data in raw_data:
            try:
                cleaned_data = self.clean_data(data)
                if self.is_unique(cleaned_data, unique_titles):
                    standardized_data = self.standardize_data(cleaned_data)
                    processed_data.append(standardized_data)
            except Exception as e:
                print(f"处理数据失败: {e}")
        
        print(f"数据处理完成, 处理后剩余 {len(processed_data)} 条")
        return processed_data
    
    def clean_data(self, data):
        """清洗数据"""
        # 清洗标题
        data['title'] = data['title'].strip().replace('\s+', ' ').replace('[\r\n]', '')
        
        # 清洗内容
        data['content'] = data['content'].strip().replace('\s+\n', '\n').replace('\n\s+', '\n').replace('\n{3,}', '\n\n')
        
        # 清洗URL
        if data.get('url'):
            data['url'] = data['url'].strip()
        
        # 清洗标签
        if data.get('tags'):
            data['tags'] = [tag.strip() for tag in data['tags'] if tag.strip()]
        
        return data
    
    def is_unique(self, data, unique_titles):
        """去重"""
        title = data['title']
        if title in unique_titles:
            print(f"发现重复数据: {title}")
            return False
        unique_titles.add(title)
        return True
    
    def standardize_data(self, data):
        """标准化数据"""
        # 标准化Markdown
        data['content'] = self.standardize_markdown(data['content'])
        
        # 标准化分类
        if not data.get('category'):
            data['category'] = '面试题'
        
        # 标准化标签
        if not data.get('tags'):
            data['tags'] = []
        
        return data
    
    def standardize_markdown(self, content):
        """标准化Markdown格式"""
        # 确保标题格式
        content = re.sub(r'^\s*#\s*', '# ', content, flags=re.MULTILINE)
        # 确保代码块格式
        content = re.sub(r'```\s*\n', '```\n', content)
        # 确保列表格式
        content = re.sub(r'^\s*-\s*', '- ', content, flags=re.MULTILINE)
        return content
    
    def save_to_markdown(self, data_list):
        """保存为Markdown"""
        print(f"开始保存数据到Markdown, 共 {len(data_list)} 条")
        
        # 按分类保存
        for data in data_list:
            try:
                category = data.get('category', '面试题')
                category_dir = os.path.join(self.output_dir, category)
                os.makedirs(category_dir, exist_ok=True)
                
                filename = self.generate_filename(data['title'])
                filepath = os.path.join(category_dir, f"{filename}.md")
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# {data['title']}\n\n")
                    f.write("## 来源信息\n")
                    f.write(f"- 来源: {data['source']}\n")
                    f.write(f"- 链接: {data['url']}\n")
                    f.write(f"- 爬取时间: {data['crawled_at']}\n\n")
                    
                    if data.get('tags'):
                        f.write("## 标签\n")
                        for tag in data['tags']:
                            f.write(f"- {tag}\n")
                        f.write("\n")
                    
                    f.write("## 内容\n")
                    f.write(data['content'])
                
                print(f"保存文件成功: {filepath}")
            except Exception as e:
                print(f"保存文件失败: {e}")
        
        # 生成汇总文件
        self.generate_summary(data_list)
    
    def generate_summary(self, data_list):
        """生成汇总文件"""
        summary_file = os.path.join(self.output_dir, 'java_interview_complete.md')
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("# Java 面试题完整答案\n\n")
            f.write(f"**爬取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**爬取题目数**: {len(data_list)}\n\n")
            f.write("---\n\n")
            
            for i, data in enumerate(data_list, 1):
                f.write(f"## {i}. {data['title']}\n\n")
                f.write(f"**URL**: {data['url']}\n\n")
                f.write(f"**爬取时间**: {data['crawled_at']}\n\n")
                
                # 提取回答重点（如果有）
                content = data['content']
                if '回答重点' in content:
                    start_idx = content.find('回答重点')
                    end_idx = content.find('\n\n', start_idx)
                    if end_idx == -1:
                        end_idx = len(content)
                    answer_key = content[start_idx:end_idx].strip()
                    f.write("### 回答重点\n\n")
                    f.write(f"{answer_key}\n\n")
                
                f.write("---\n\n")
        
        print(f"生成汇总文件: {summary_file}")
    
    def generate_filename(self, title):
        """生成文件名"""
        filename = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fa5\s]', '', title)
        filename = filename.strip().replace('\s+', ' ')
        if len(filename) > 50:
            filename = filename[:50]
        return filename
    
    def export_statistics(self, data_list):
        """导出统计信息"""
        stats = {
            'total_count': len(data_list),
            'source_stats': {},
            'category_stats': {},
            'tag_stats': {}
        }
        
        for data in data_list:
            # 按来源统计
            source = data.get('source', 'Unknown')
            stats['source_stats'][source] = stats['source_stats'].get(source, 0) + 1
            
            # 按分类统计
            category = data.get('category', 'Unknown')
            stats['category_stats'][category] = stats['category_stats'].get(category, 0) + 1
            
            # 按标签统计
            for tag in data.get('tags', []):
                stats['tag_stats'][tag] = stats['tag_stats'].get(tag, 0) + 1
        
        stats_file = os.path.join(self.output_dir, 'crawler_stats.json')
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        print(f"导出统计信息: {stats_file}")
        print(f"统计信息: {json.dumps(stats, ensure_ascii=False, indent=2)}")
        return stats


class CrawlerScheduler:
    """爬虫调度器"""
    
    def __init__(self):
        self.crawlers = []
        self.data_processor = DataProcessor()
    
    def register_crawler(self, crawler):
        """注册爬虫"""
        self.crawlers.append(crawler)
        print(f"注册爬虫: {crawler.name}")
    
    def run_all_crawlers(self):
        """运行所有爬虫"""
        print(f"开始运行所有爬虫, 共 {len(self.crawlers)} 个")
        all_data = []
        
        for crawler in self.crawlers:
            try:
                data = crawler.crawl()
                all_data.extend(data)
                print(f"爬虫 {crawler.name} 完成, 抓取 {len(data)} 条数据")
            except Exception as e:
                print(f"爬虫 {crawler.name} 失败: {e}")
        
        print(f"所有爬虫运行完成, 总计抓取 {len(all_data)} 条数据")
        return all_data
    
    def run_crawler(self, crawler_name):
        """运行指定爬虫"""
        for crawler in self.crawlers:
            if crawler.name == crawler_name:
                print(f"运行爬虫: {crawler_name}")
                return crawler.crawl()
        print(f"未找到爬虫: {crawler_name}")
        return []
    
    def execute_task(self):
        """执行完整任务"""
        print("开始执行爬虫任务...")
        
        # 运行所有爬虫
        raw_data = self.run_all_crawlers()
        
        # 处理数据
        processed_data = self.data_processor.process_data(raw_data)
        
        # 保存数据
        self.data_processor.save_to_markdown(processed_data)
        
        # 导出统计信息
        self.data_processor.export_statistics(processed_data)
        
        print("爬虫任务执行完成!")


def analyze_mianshiya_structure():
    """分析面试鸭网站结构"""
    print("开始分析面试鸭网站结构...")
    url = "https://www.mianshiya.com/category/java"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        print(f"请求成功，状态码: {response.status_code}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        print(f"页面标题: {soup.title.text}")
        
        # 保存页面内容到文件以便分析
        with open('mianshiya_debug.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        print("页面内容已保存到 mianshiya_debug.html")
        
        # 分析页面结构
        print("\n=== 页面结构分析 ===")
        
        # 打印所有div元素的class
        divs = soup.find_all('div', class_=True)
        print(f"找到 {len(divs)} 个带class的div元素")
        
        # 统计class频率
        class_counts = {}
        for div in divs:
            classes = div.get('class')
            for cls in classes:
                class_counts[cls] = class_counts.get(cls, 0) + 1
        
        # 打印出现次数最多的class
        print("\n出现次数最多的class:")
        sorted_classes = sorted(class_counts.items(), key=lambda x: x[1], reverse=True)
        for cls, count in sorted_classes[:20]:
            print(f"{cls}: {count}")
        
        # 尝试找到可能包含题目的元素
        print("\n=== 尝试找到题目元素 ===")
        
        # 尝试不同的选择器
        selectors = [
            '.question',
            '.item',
            '.list',
            '.content',
            '.article',
            '.post'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                print(f"选择器 '{selector}' 找到 {len(elements)} 个元素")
                # 打印第一个元素的内容预览
                if elements:
                    preview = elements[0].text[:200].strip() + '...'
                    print(f"第一个元素预览: {preview}")
        
    except Exception as e:
        print(f"分析失败: {e}")


if __name__ == "__main__":
    # 分析面试鸭网站结构
    analyze_mianshiya_structure()
    
    # 创建调度器
    scheduler = CrawlerScheduler()
    
    # 注册爬虫
    # 暂时只注册面试网站爬虫，避免GitHub API速率限制
    scheduler.register_crawler(InterviewSiteCrawler())
    
    # 执行任务
    scheduler.execute_task()
