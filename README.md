# 面视通 Intelliview

面视通是一套面向开发者求职场景的智能面试训练平台，覆盖岗位刷题、题库练习、AI 模拟面试、视频面试、面试报告、学习记录与后台运营管理等流程。项目采用前后端分离架构，用户端聚焦高效备考体验，管理员端提供题库、用户、面试记录与运营数据管理能力。

## 项目亮点

- **岗位化刷题**：按岗位、题库与难度组织面试题，支持题目详情、解析、收藏与练习记录。
- **AI 模拟面试**：支持创建模拟面试、生成面试题、在线作答与面试过程记录。
- **视频面试体验**：结合数字人/语音能力，提供更贴近真实面试的训练场景。
- **面试报告沉淀**：自动汇总面试表现，帮助用户复盘薄弱项与成长轨迹。
- **后台管理闭环**：管理员可维护题库、题目、用户、面试记录，并查看平台数据分析。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 前端 | Vue 3、TypeScript、Vite、Vue Router、Element Plus、Axios、ECharts |
| 后端 | Spring Boot 2.7、Java 17、Spring Security、JWT、MyBatis Plus |
| 数据与检索 | MySQL、Redis、Elasticsearch（可选） |
| AI 能力 | 阿里云百炼/通义接口、语音识别/合成、讯飞数字人配置 |
| 工程工具 | Maven、npm、Vite |

## 项目结构

```text
mianshitong/
├── backend/
│   └── Intelliview-backend/       # Spring Boot 后端服务
├── frontend/
│   └── Intelliview-frontend-web/  # Vue 3 前端项目
├── data/                          # 题库、知识库与示例数据
├── doc/                           # 接口文档、设计文档与项目资料
├── 面视通项目图片/                 # 项目演示截图
└── README.md
```

## 功能模块

### 用户端

- 用户登录、注册与个人资料维护
- 首页推荐、岗位刷题、题库练习与题目详情
- 收藏题目、刷题历史、面试历史
- AI 模拟面试创建、生成、答题与面试总结
- 视频面试与面试报告查看

### 管理员端

- 管理员登录与权限访问
- 数据总览、趋势分析与平台运营指标
- 用户管理、题库管理、题目管理
- 面试记录管理与面试数据分析
- 题库导入、题目维护和内容运营

## 用户端界面展示

### 1. 用户首页

![用户首页](面视通项目图片/用户端/首页.png)

首页聚合学习入口、平台能力与核心功能导航，用户可以快速进入刷题、模拟面试、历史记录等主要流程。

### 2. 岗位刷题页面

![岗位刷题页面](面视通项目图片/用户端/岗位刷题页面.png)

岗位刷题页围绕目标岗位组织练习内容，适合用户按求职方向进行针对性训练，减少无效刷题成本。

### 3. 模拟面试创建

![模拟面试创建](面视通项目图片/用户端/模拟面试创建.png)

用户可选择面试岗位、简历与训练参数，系统据此生成更贴近真实面试场景的问题组合。

### 4. 模拟面试页面

![模拟面试页面](面视通项目图片/用户端/模拟面试页面.png)

模拟面试页承载问答交互、答题记录与面试流程控制，让用户在连续追问中训练表达能力和临场反应。

### 5. 面试报告

![面试报告](面视通项目图片/用户端/面试报告查看页面.png)

面试结束后生成报告，汇总表现评分、能力分析和复盘建议，帮助用户发现薄弱环节并持续改进。

## 管理员端界面展示

### 1. 管理员总览分析

![管理员总览分析](面视通项目图片/后台/管理员-总览分析.png)

总览页展示平台关键指标、用户增长、练习与面试数据，便于管理员快速了解系统运行情况。

### 2. 管理员题目管理

![管理员题目管理](面视通项目图片/后台/管理员-题目管理.png)

题目管理页支持题目检索、筛选、维护与内容运营，是后台题库质量建设的核心入口。

## 环境要求

- Node.js 18+
- npm 9+
- JDK 17+
- Maven 3.8+
- MySQL 8.0+
- Redis 6+（建议开启）
- Elasticsearch 7/8（可选，当前开发配置中默认关闭）

## 运行方式

### 1. 克隆项目

```bash
git clone https://gitcode.com/Li188/mianshitong.git
cd mianshitong
```

### 2. 初始化数据库

创建数据库：

```sql
CREATE DATABASE mianshitong DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

导入后端 SQL：

```bash
mysql -u root -p mianshitong < data/数据库文件/mianshitong.sql
```

默认开发环境数据库配置位于：

```text
backend/Intelliview-backend/src/main/resources/application-dev.yml
```

可通过环境变量覆盖：

```bash
DB_HOST=localhost
DB_PORT=3306
DB_NAME=mianshitong
DB_USERNAME=root
DB_PASSWORD=123456
```

### 3. 启动后端

```bash
cd backend/Intelliview-backend
mvn spring-boot:run
```

后端默认地址：

```text
http://localhost:8080
```

### 4. 启动前端

```bash
cd frontend/Intelliview-frontend-web
npm install
npm run dev
```

前端默认地址：

```text
http://127.0.0.1:5174
```

### 5. 默认账号

系统启动时会初始化两个测试账号：

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | admin | 123456 |
| 普通用户 | user | 123456 |

## 常用命令

前端构建：

```bash
cd frontend/Intelliview-frontend-web
npm run build
```

前端预览：

```bash
npm run preview
```

后端打包：

```bash
cd backend/Intelliview-backend
mvn clean package
```

运行打包产物：

```bash
java -jar target/Intelliview-1.0.0.jar
```

## 配置说明

- 前端接口地址主要配置在 `frontend/Intelliview-frontend-web/src/utils/axios.ts` 与 `vite.config.ts`。
- 后端主配置位于 `backend/Intelliview-backend/src/main/resources/application.yml`。
- 开发环境配置位于 `backend/Intelliview-backend/src/main/resources/application-dev.yml`。
- AI、语音、数字人等第三方能力建议通过环境变量注入密钥，例如 `DASHSCOPE_API_KEY`、`IFLYTEK_AVATAR_APP_ID` 等，避免将真实密钥提交到仓库。

## 文档资料

- 后端 API 文档：`backend/Intelliview-backend/doc/API文档.md`
- 前端技术文档：`frontend/Intelliview-frontend-web/技术文档.md`
- 页面设计资料：`doc/页面设计提示词.md`
- 题库与知识库数据：`data/`

## 贡献指南

欢迎提交 Issue 和 Pull Request。建议在提交前完成以下检查：

```bash
cd frontend/Intelliview-frontend-web
npm run build

cd ../../backend/Intelliview-backend
mvn test
```

## License

本项目仅用于学习、课程设计与竞赛作品展示。如需商业使用，请先确认代码、数据集与第三方服务授权。

