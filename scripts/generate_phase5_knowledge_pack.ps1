$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$outputDir = Join-Path $root "data/Intelliview-data/knowledge-pack"
$documentsPath = Join-Path $outputDir "phase5-knowledge-documents.json"
$chunksPath = Join-Path $outputDir "phase5-knowledge-chunks.json"
$examplesPath = Join-Path $outputDir "phase5-excellent-answer-examples.json"

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

function To-JsonArrayString {
    param([object[]]$Items)
    return ($Items | ConvertTo-Json -Depth 8)
}

$documents = New-Object System.Collections.Generic.List[object]
$chunks = New-Object System.Collections.Generic.List[object]
$examples = New-Object System.Collections.Generic.List[object]
$docId = 1
$chunkId = 1
$exampleId = 1

$roles = @(
    @{
        id = 1
        code = "java_backend"
        name = "Java后端工程师"
        topics = @("JVM", "并发", "Spring", "MySQL", "Redis", "微服务")
    },
    @{
        id = 2
        code = "frontend"
        name = "Web前端工程师"
        topics = @("JavaScript", "TypeScript", "Vue / React", "浏览器与性能", "工程化", "安全")
    },
    @{
        id = 3
        code = "python"
        name = "Python开发工程师"
        topics = @("Python 语言特性", "框架开发", "数据处理", "异步与任务调度", "数据库操作", "服务部署")
    },
    @{
        id = 4
        code = "algorithm"
        name = "人工智能算法工程师"
        topics = @("机器学习基础", "监督与无监督学习", "深度学习网络结构", "损失函数与评估指标", "训练流程与调参", "RAG、向量库、Embedding")
    }
)

$docTypes = @(
    @{ code = "ROLE_GUIDE"; label = "岗位知识说明" },
    @{ code = "TECH_NOTE"; label = "技术点讲解文档" },
    @{ code = "GOOD_ANSWER"; label = "优秀回答范例" },
    @{ code = "BAD_ANSWER"; label = "常见错误示例" },
    @{ code = "SCORING_RULE"; label = "面试官评分规则" },
    @{ code = "FOLLOW_UP"; label = "追问参考语料" }
)

$questionTypes = @("TECHNICAL", "PROJECT", "SCENARIO", "BEHAVIORAL")

foreach ($role in $roles) {
    for ($i = 0; $i -lt $docTypes.Count; $i++) {
        $docType = $docTypes[$i]
        $topic = $role.topics[$i]
        $title = '{0}{1}：{2}' -f $role.name, $docType.label, $topic
        $keywords = @($role.name, $topic, $docType.code)
        $recommendedExamples = @(
            ('用 STAR 或问题拆解结构回答 {0}' -f $topic),
            ('回答时同时覆盖原理、场景、取舍与复盘：{0}' -f $topic)
        )
        $contentSections = @(
            ('【定义与重点】{0} 是 {1} 岗位的高频考点，需要从概念、场景、风险和实践经验四个层面说明。' -f $topic, $role.name),
            ('【高分回答特征】回答 {0} 时，建议先交代核心概念，再说明适用场景、方案权衡、线上经验与复盘结论。' -f $topic),
            ('【失分点】只背概念、不讲项目、不讲边界条件、无法解释为什么这样做，都会明显影响评分。')
        )
        $summary = '{0} 在 {1} 岗位中的核心知识说明，覆盖定义、场景、失分点与回答建议。' -f $topic, $role.name

        $documents.Add([PSCustomObject]@{
            id = $docId
            jobRoleId = $role.id
            jobRoleCode = $role.code
            title = $title
            docType = $docType.code
            topic = $topic
            content = ($contentSections -join "`n`n")
            summary = $summary
            keywords = $keywords
            applicableQuestionTypes = $questionTypes
            difficultyLevel = "MEDIUM"
            recommendedExamples = $recommendedExamples
            sourceType = "CURATED"
            sourceUrl = ""
            status = "ACTIVE"
        })

        for ($chunkIndex = 0; $chunkIndex -lt $contentSections.Count; $chunkIndex++) {
            $chunkContent = $contentSections[$chunkIndex]
            $chunks.Add([PSCustomObject]@{
                id = $chunkId
                documentId = $docId
                jobRoleId = $role.id
                jobRoleCode = $role.code
                chunkIndex = $chunkIndex + 1
                content = $chunkContent
                summary = ('{0} - 第 {1} 段' -f $topic, ($chunkIndex + 1))
                keywords = $keywords
                knowledgePoints = @($topic, $docType.label, $role.name)
                tokenCount = [Math]::Max(40, [Math]::Min(180, $chunkContent.Length))
                embeddingStatus = "PENDING"
                embeddingModel = ""
            })
            $chunkId++
        }

        $docId++
    }

    foreach ($questionType in $questionTypes) {
        for ($j = 1; $j -le 5; $j++) {
            $topic = $role.topics[($j - 1) % $role.topics.Count]
            $examples.Add([PSCustomObject]@{
                id = $exampleId
                questionId = $null
                jobRoleId = $role.id
                jobRoleCode = $role.code
                questionType = $questionType
                topic = $topic
                questionExample = ('请围绕 {0} 说明你的理解、实战经验和方案取舍。' -f $topic)
                title = ('{0}{1}优秀回答示例 {2}' -f $role.name, $questionType, $j)
                answerContent = ('优秀回答会先定义 {0}，再说明项目中的使用场景、关键决策、结果指标和复盘优化，最后补充边界条件与风险控制。' -f $topic)
                answerLevel = "GOOD"
                structureTemplate = "背景 -> 原理/目标 -> 方案 -> 结果 -> 复盘"
                highlightPoints = @(
                    ('回答结构清晰，能够围绕 {0} 展开' -f $topic),
                    "能结合真实项目或业务场景",
                    "能主动说明风险、取舍和优化"
                )
            })
            $exampleId++
        }
    }
}

Set-Content -Path $documentsPath -Value (To-JsonArrayString $documents) -Encoding UTF8
Set-Content -Path $chunksPath -Value (To-JsonArrayString $chunks) -Encoding UTF8
Set-Content -Path $examplesPath -Value (To-JsonArrayString $examples) -Encoding UTF8

Write-Output "documents=$documentsPath"
Write-Output "chunks=$chunksPath"
Write-Output "examples=$examplesPath"
Write-Output "documentCount=$($documents.Count)"
Write-Output "chunkCount=$($chunks.Count)"
Write-Output "exampleCount=$($examples.Count)"
