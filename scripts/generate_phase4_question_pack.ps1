$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$outputDir = Join-Path $root "data/Intelliview-data/question-pack"
$outputPath = Join-Path $outputDir "phase4-core-question-pack.json"

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

function New-QuestionPackItem {
    param(
        [string]$RoleCode,
        [string]$RoleName,
        [int]$CategoryId,
        [string]$Type,
        [string]$Topic,
        [string]$Difficulty,
        [string[]]$Keywords,
        [string[]]$Tags,
        [string[]]$Resources
    )

    $typeTextMap = @{
        TECHNICAL = "技术知识题"
        PROJECT = "项目深挖题"
        SCENARIO = "场景题"
        BEHAVIORAL = "行为题"
    }

    $interviewFrequencyMap = @{
        TECHNICAL = 8
        PROJECT = 7
        SCENARIO = 6
        BEHAVIORAL = 5
    }

    $skillMap = @{
        TECHNICAL = @("基础原理", "技术深度", "表达结构")
        PROJECT = @("项目复盘", "业务理解", "方案权衡")
        SCENARIO = @("问题拆解", "工程决策", "稳定性意识")
        BEHAVIORAL = @("沟通协作", "复盘意识", "价值观匹配")
    }

    $title = '{0}{1}：{2}' -f $RoleName, $typeTextMap[$Type], $Topic

    $questionTextMap = @{
        TECHNICAL = ('请围绕“{0}”展开回答，说明核心原理、典型应用场景、常见风险，以及你在项目里如何判断方案是否合理。' -f $Topic)
        PROJECT = ('请结合你做过的项目，围绕“{0}”说明项目背景、你的职责、关键决策、遇到的问题、最终结果，以及如果再做一次你会如何优化。' -f $Topic)
        SCENARIO = ('如果你在{0}岗位上遇到“{1}”相关场景，你会如何分析问题、设计方案、评估风险并推进落地？请给出完整思路。' -f $RoleName, $Topic)
        BEHAVIORAL = ('请结合真实经历，围绕“{0}”举一个具体例子，说明当时的情境、你的行动、结果以及你的反思。' -f $Topic)
    }

    $answerPointsMap = @{
        TECHNICAL = @(
            ('先解释{0}的核心概念与关键机制' -f $Topic),
            "补充适用场景、边界条件与常见误区",
            "结合真实项目说明如何落地或排查问题"
        )
        PROJECT = @(
            "交代项目背景、目标与约束条件",
            "明确自己的角色、决策依据和技术动作",
            "说明结果数据、复盘结论和可迁移经验"
        )
        SCENARIO = @(
            "先澄清目标、约束与核心指标",
            "给出分阶段方案并说明优先级和权衡",
            "补充风险预案、监控指标和落地步骤"
        )
        BEHAVIORAL = @(
            "用STAR结构描述事件",
            "突出个人判断、协作方式和影响结果",
            "有反思，有改进动作，有可验证成长"
        )
    }

    $commonMistakesMap = @{
        TECHNICAL = @(
            "只背定义，不解释为什么这样设计",
            "没有场景感，无法结合项目说明",
            "忽略性能、稳定性或边界条件"
        )
        PROJECT = @(
            "把团队成果当成个人成果复述",
            "只讲流程，不讲关键决策和取舍",
            "没有指标和结果，无法证明价值"
        )
        SCENARIO = @(
            "直接给答案，没有拆解问题",
            "只讲技术方案，不讲业务影响",
            "缺少风险意识和回滚方案"
        )
        BEHAVIORAL = @(
            "举例过于空泛，缺少事实细节",
            "把问题都归因给外部环境",
            "没有反思，也没有成长动作"
        )
    }

    $followUpsMap = @{
        TECHNICAL = @(
            "如果线上出现异常，你会如何定位与验证？",
            "在你的项目里，这个点具体是怎么做的？"
        )
        PROJECT = @(
            "如果结果不理想，你认为最关键的问题在哪？",
            "为什么当时没有选择另一种方案？"
        )
        SCENARIO = @(
            "如果资源减半，你会先保什么？",
            "如果第一版效果不好，你下一步怎么迭代？"
        )
        BEHAVIORAL = @(
            "如果再来一次，你会怎么做得更好？",
            "这件事对你之后的工作方式有什么改变？"
        )
    }

    $scoringMap = @{
        TECHNICAL = @("原理准确", "场景匹配", "项目结合", "表达清晰")
        PROJECT = @("背景清楚", "角色明确", "决策有理", "结果可量化")
        SCENARIO = @("拆解完整", "方案合理", "风险可控", "执行可落地")
        BEHAVIORAL = @("例子真实", "逻辑清晰", "反思到位", "价值观稳定")
    }

    [PSCustomObject]@{
        title = $title
        description = '{0}岗位的{1}，主题为{2}。' -f $RoleName, $typeTextMap[$Type], $Topic
        questionText = $questionTextMap[$Type]
        answerText = "请围绕问题结构化作答，优先说明关键判断、技术细节、数据结果与复盘结论。"
        difficulty = $Difficulty
        categoryId = $CategoryId
        questionType = $Type
        primaryJobRoleCode = $RoleCode
        skillDimensionSummary = ($skillMap[$Type] -join "、")
        keywords = $Keywords
        standardAnswerPoints = $answerPointsMap[$Type]
        commonMistakes = $commonMistakesMap[$Type]
        followUpPrompts = $followUpsMap[$Type]
        scoringPoints = $scoringMap[$Type]
        recommendedResources = $Resources
        tags = $Tags
        relatedQuestionIds = @()
        metadata = @{
            phase = "PHASE4"
            reviewStatus = "DRAFT"
            source = "CORE_PACK"
            roleCode = $RoleCode
        }
        isForInterview = $true
        isForPractice = $true
        interviewFrequency = $interviewFrequencyMap[$Type]
        sourceType = "CURATED"
        isVisible = $true
        sortOrder = 0
    }
}

$roles = @(
    @{
        code = "java_backend"
        name = "Java后端工程师"
        categoryId = 2
        resources = @("Spring 官方文档", "MySQL 官方文档", "Java 并发编程实战")
        technical = @("JVM内存模型与GC", "Spring Boot 自动装配", "Spring 事务传播机制", "MyBatis 执行流程", "MySQL 索引与最左前缀", "Redis 缓存一致性", "消息队列削峰填谷", "线程池参数设计", "Java 锁与并发容器", "分布式事务方案", "接口幂等设计", "登录鉴权与JWT", "服务限流与熔断", "Nginx 反向代理与负载均衡", "数据库慢查询优化", "对象拷贝与序列化", "接口安全与防刷", "大文件上传设计", "定时任务可靠执行", "线上故障排查流程")
        project = @("高并发秒杀系统", "订单状态流转设计", "支付回调幂等处理", "多级缓存架构改造", "日志链路追踪落地", "配置中心改造", "异步任务中心建设", "数据库分库分表实践", "核心接口性能优化", "告警与监控体系搭建")
        scenario = @("接口RT突增", "缓存雪崩处理", "数据库主从延迟", "MQ消息重复消费", "第三方接口超时", "服务发布后异常率升高", "热点Key导致Redis压力过大", "订单重复提交", "慢SQL影响核心链路", "夜间批任务失败")
        behavioral = @("推动跨团队协作", "处理线上高压事故", "面对需求频繁变更", "和产品意见不一致", "指导新人落地任务", "发现并主动修复隐患", "高压下保证交付", "复盘一次失败项目", "在有限时间做技术取舍", "长期推进一项基础建设")
    },
    @{
        code = "frontend"
        name = "Web前端工程师"
        categoryId = 4
        resources = @("MDN", "Vue 官方文档", "JavaScript 高级程序设计")
        technical = @("浏览器渲染流程", "事件循环与任务队列", "闭包与作用域链", "Vue3 响应式原理", "虚拟DOM与Diff", "组件通信方式", "前端路由守卫", "状态管理设计", "性能优化指标", "首屏加载优化", "HTTP缓存策略", "跨域方案", "浏览器存储机制", "CSS布局与BFC", "移动端适配方案", "前端错误监控", "SSR与CSR区别", "Web安全与XSS防护", "打包构建与代码分割", "TypeScript 类型设计")
        project = @("后台管理系统重构", "组件库建设", "低代码页面搭建", "埋点与数据分析接入", "前端监控平台落地", "复杂表单引擎实现", "多端适配项目", "大屏可视化项目", "权限系统前端改造", "性能优化专项")
        scenario = @("首屏白屏时间过长", "线上页面卡顿", "接口慢导致交互阻塞", "大表格渲染性能差", "频繁切页状态丢失", "老浏览器兼容问题", "CSS样式冲突", "前后端联调接口频繁变更", "用户反馈偶发白屏", "构建产物体积过大")
        behavioral = @("协调设计与后端排期", "推动代码规范落地", "面对紧急上线需求", "和测试定位疑难问题", "重构遗留代码", "说服团队接受更优方案", "处理重复性低价值工作", "承担线上故障责任", "快速学习陌生技术栈", "复盘一次沟通失误")
    },
    @{
        code = "python"
        name = "Python开发工程师"
        categoryId = 3
        resources = @("Python 官方文档", "Flask/FastAPI 官方文档", "Effective Python")
        technical = @("Python 解释器机制", "GIL与多线程", "协程与异步编程", "装饰器实现原理", "生成器与迭代器", "列表推导式与性能", "内存管理与垃圾回收", "面向对象特性", "异常处理设计", "模块与包管理", "虚拟环境管理", "FastAPI 请求处理", "Django ORM原理", "Python 日志体系", "爬虫请求反爬策略", "数据清洗流程", "Pandas 常用优化", "任务调度与Celery", "接口鉴权设计", "单元测试与Mock")
        project = @("自动化办公平台", "爬虫数据采集系统", "异步任务处理平台", "数据清洗流水线", "内部API服务建设", "模型服务封装", "脚本平台治理", "告警机器人开发", "报表系统开发", "测试自动化平台")
        scenario = @("异步任务积压", "第三方数据源不稳定", "Pandas 处理大文件内存爆涨", "接口响应波动大", "脚本执行失败难排查", "定时任务重复执行", "反爬导致采集失败", "模型服务超时", "日志量过大影响磁盘", "环境依赖不一致")
        behavioral = @("推进自动化替代人工", "应对临时紧急数据需求", "协调业务方需求优先级", "处理脚本误操作事故", "维护历史遗留服务", "主动建设文档规范", "分享技术方案给团队", "在不确定需求下推进交付", "复盘一次线上告警", "面对重复故障的改进")
    },
    @{
        code = "algorithm"
        name = "人工智能算法工程师"
        categoryId = 1
        resources = @("Deep Learning", "Pattern Recognition and Machine Learning", "PyTorch 官方文档")
        technical = @("监督学习与无监督学习", "偏差方差权衡", "损失函数选择", "常见评估指标", "特征工程方法", "交叉验证设计", "过拟合与正则化", "梯度下降与优化器", "神经网络训练流程", "卷积神经网络原理", "Transformer 基础", "Embedding 理解", "数据标注质量控制", "模型上线流程", "推理性能优化", "模型监控指标", "样本不平衡处理", "A/B测试评估", "错误分析方法", "RAG 基础理解")
        project = @("推荐模型优化", "文本分类模型训练", "OCR识别项目", "检索增强问答系统", "模型蒸馏实践", "特征平台建设", "数据标注闭环", "线上推理服务优化", "召回排序链路改造", "模型效果评估体系建设")
        scenario = @("模型线上效果下降", "训练集和线上分布不一致", "样本数据量不足", "推理延迟过高", "模型结果不稳定", "标注质量参差不齐", "A/B测试结果不显著", "召回率高但精确率低", "模型难以解释给业务方", "数据漂移持续发生")
        behavioral = @("和业务方对齐模型目标", "解释算法结果争议", "推进数据标注规范", "在资源有限下做模型取舍", "面对实验长期无收益", "组织团队复盘失败实验", "跨角色协作推进上线", "承接不确定性高的探索任务", "分享一次关键技术突破", "面对线上指标回撤的应对")
    }
)

$difficultyCycle = @("EASY", "MEDIUM", "HARD")
$allItems = New-Object System.Collections.Generic.List[object]

foreach ($role in $roles) {
    $typeGroups = @(
        @{ type = "TECHNICAL"; topics = $role.technical; tags = @("技术知识题") },
        @{ type = "PROJECT"; topics = $role.project; tags = @("项目深挖题") },
        @{ type = "SCENARIO"; topics = $role.scenario; tags = @("场景题") },
        @{ type = "BEHAVIORAL"; topics = $role.behavioral; tags = @("行为题") }
    )

    foreach ($group in $typeGroups) {
        for ($i = 0; $i -lt $group.topics.Count; $i++) {
            $topic = $group.topics[$i]
            $difficulty = $difficultyCycle[$i % $difficultyCycle.Count]
            $keywords = @($role.name, $topic, $group.type)
            $tags = @($role.name, $group.type) + $group.tags

            $item = New-QuestionPackItem `
                -RoleCode $role.code `
                -RoleName $role.name `
                -CategoryId $role.categoryId `
                -Type $group.type `
                -Topic $topic `
                -Difficulty $difficulty `
                -Keywords $keywords `
                -Tags $tags `
                -Resources $role.resources

            $allItems.Add($item)
        }
    }
}

$json = $allItems | ConvertTo-Json -Depth 8
Set-Content -Path $outputPath -Value $json -Encoding UTF8

Write-Output "generated=$outputPath"
Write-Output "count=$($allItems.Count)"
