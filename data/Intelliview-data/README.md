# 数据爬取模块

## 功能介绍

本模块实现了面试题的自动化爬取功能，支持从以下数据源获取面试题目：

- **GitHub仓库**：爬取知名的面试题仓库，如CS-Notes、JavaGuide等
- **面试网站**：爬取面试鸭等专业面试网站的题目

## 技术栈

- Python 3.7+
- requests：HTTP请求
- beautifulsoup4：HTML解析
- lxml：XML解析

## 目录结构

```
Intelliview-data/
├── crawler.py          # 主爬虫脚本
├── requirements.txt    # 依赖包
├── README.md           # 说明文档
├── check_interviewer_questions.py  # 检查脚本
└── java_interview_complete.md      # 示例输出
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 运行完整爬虫任务

```bash
python crawler.py
```

这将执行以下步骤：
1. 运行所有注册的爬虫
2. 处理爬取的数据（清洗、去重、标准化）
3. 保存数据为Markdown文件
4. 生成汇总文件和统计信息

### 2. 自定义爬虫

可以在 `crawler.py` 中修改以下配置：

- GitHub爬虫：修改 `repos` 列表添加/删除仓库
- 面试网站爬虫：修改 `sites` 列表添加/删除网站
- 数据保存路径：修改 `DataProcessor` 中的 `output_dir`

## 输出结果

### 1. 分类保存

爬取的数据会按照分类保存到对应目录，如：
```
../面试题/
├── Java并发编程.md
├── Spring框架.md
└── ...
```

### 2. 汇总文件

生成 `java_interview_complete.md` 汇总文件，包含所有爬取的题目。

### 3. 统计信息

生成 `crawler_stats.json` 文件，包含数据统计信息。

## 注意事项

1. **速率限制**：爬虫已内置请求延迟，避免触发目标网站的反爬机制
2. **网络依赖**：需要稳定的网络连接
3. **数据质量**：爬取的数据可能需要人工审核
4. **法律合规**：请遵守目标网站的 robots.txt 规则

## 扩展建议

1. 添加更多数据源（如知乎、牛客网等）
2. 实现增量爬取，避免重复数据
3. 添加数据质量评估机制
4. 集成到后端系统，自动导入数据库
