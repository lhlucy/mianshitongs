$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$outputDir = Join-Path $root "data/Intelliview-data/knowledge-pack"
$documentsPath = Join-Path $outputDir "real-java-backend-knowledge-documents.json"
$chunksPath = Join-Path $outputDir "real-java-backend-knowledge-chunks.json"
$examplesPath = Join-Path $outputDir "real-java-backend-excellent-answer-examples.json"

New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

function Read-Markdown {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "知识源文件不存在: $Path"
    }
    return (Get-Content -LiteralPath $Path -Raw -Encoding UTF8).Replace("`r", "").Trim()
}

function Strip-Markdown {
    param([string]$Text)
    $clean = $Text
    $clean = [regex]::Replace($clean, '(?ms)```.*?```', ' ')
    $clean = [regex]::Replace($clean, '(?m)^#{1,6}\s*', '')
    $clean = [regex]::Replace($clean, '(?m)^\-\s*', '')
    $clean = [regex]::Replace($clean, '\|', ' ')
    $clean = [regex]::Replace($clean, '\s+', ' ')
    return $clean.Trim()
}

function Get-FirstParagraph {
    param([string]$Text)
    $clean = Strip-Markdown $Text
    if ($clean.Length -le 140) {
        return $clean
    }
    return $clean.Substring(0, 140).Trim() + "..."
}

function Get-AnswerSection {
    param([string]$Text)
    $pattern = '(?ms)^##\s*回答重点\s*(.+?)(?=^##\s|\z)'
    $match = [regex]::Match($Text, $pattern)
    if ($match.Success) {
        return (Strip-Markdown $match.Groups[1].Value)
    }
    return (Strip-Markdown $Text)
}

function Split-MarkdownIntoChunks {
    param(
        [string]$Topic,
        [string]$Text
    )

    $sections = New-Object System.Collections.Generic.List[string]
    $matches = [regex]::Matches($Text, '(?ms)^##\s+.*?(?=^##\s|\z)')
    foreach ($match in $matches) {
        $section = $match.Value.Trim()
        if ($section.Length -gt 0) {
            [void]$sections.Add($section)
        }
    }

    if ($sections.Count -eq 0) {
        [void]$sections.Add($Text)
    }

    $chunks = New-Object System.Collections.Generic.List[object]
    $chunkIndex = 1
    foreach ($section in $sections) {
        $summaryLine = ($section -split "`n" | Select-Object -First 1).Trim()
        $chunks.Add([PSCustomObject]@{
            chunkIndex = $chunkIndex
            content = $section
            summary = if ($summaryLine) { "$Topic - $summaryLine" } else { "$Topic - 第 $chunkIndex 段" }
            tokenCount = [Math]::Max(60, [Math]::Min(1200, (Strip-Markdown $section).Length))
        })
        $chunkIndex++
    }

    return $chunks
}

$topicConfigs = @(
    @{
        topic = "HashMap 扩容机制"
        file = "data\Java热门面试题两百道（1)\Java HashMap扩容机制详解.md"
        difficulty = "HARD"
        docType = "TECH_NOTE"
        questionType = "TECHNICAL"
        questionExample = "请详细说明 HashMap 的扩容触发条件、rehash 规则，以及 JDK 1.8 在扩容搬迁上的优化。"
        keywords = @("HashMap", "扩容", "rehash", "JDK 1.8", "集合")
        highlightPoints = @("能说清触发条件", "能解释 1.8 搬迁规则", "能结合位运算说明优化")
    },
    @{
        topic = "synchronized 和 ReentrantLock 区别"
        file = "data\java热门面试题两百道（2）\491. Synchronized 和 ReentrantLock 有什么区别.md"
        difficulty = "MEDIUM"
        docType = "TECH_NOTE"
        questionType = "TECHNICAL"
        questionExample = "请说明 synchronized 和 ReentrantLock 的核心区别，并结合场景说说你会怎么选型。"
        keywords = @("synchronized", "ReentrantLock", "锁", "并发", "JUC")
        highlightPoints = @("能做功能维度比较", "能说明选型标准", "能解释可重入和高级能力")
    },
    @{
        topic = "AQS 原理"
        file = "data\Java热门面试题两百道（1)\498.说说 AQS 吧？.md"
        difficulty = "HARD"
        docType = "TECH_NOTE"
        questionType = "TECHNICAL"
        questionExample = "请说明 AQS 的设计目标、核心结构，以及它如何支撑 ReentrantLock、CountDownLatch 等同步器。"
        keywords = @("AQS", "同步器", "CLH", "state", "并发")
        highlightPoints = @("能说清 state 和队列", "能讲出获取/释放流程", "能联系常见同步组件")
    },
    @{
        topic = "线程池核心线程数动态调整"
        file = "data\Java热门面试题两百道（1)\Java 线程池核心线程数在运行过程中能修改吗？如何修改？.md"
        difficulty = "MEDIUM"
        docType = "TECH_NOTE"
        questionType = "SCENARIO"
        questionExample = "线上流量波动时，线程池核心线程数能不能动态调整？你会怎么做，风险点是什么？"
        keywords = @("线程池", "corePoolSize", "动态调整", "并发", "调优")
        highlightPoints = @("能回答是否支持动态调整", "能说明调整方法", "能识别线上风险")
    },
    @{
        topic = "线程池拒绝策略"
        file = "data\java热门面试题两百道（2）\线程池拒绝策略.md"
        difficulty = "MEDIUM"
        docType = "SCORING_RULE"
        questionType = "SCENARIO"
        questionExample = "当线程池队列已满且线程数达到上限时，你会怎么选择拒绝策略？请结合业务场景说明理由。"
        keywords = @("线程池", "拒绝策略", "CallerRunsPolicy", "AbortPolicy", "降级")
        highlightPoints = @("能区分不同拒绝策略", "能说明业务适配关系", "能补充降级或监控方案")
    }
)

$documents = New-Object System.Collections.Generic.List[object]
$chunks = New-Object System.Collections.Generic.List[object]
$examples = New-Object System.Collections.Generic.List[object]
$docId = 1000
$chunkId = 5000
$exampleId = 9000

foreach ($config in $topicConfigs) {
    $sourcePath = Join-Path $root $config.file
    $markdown = Read-Markdown $sourcePath
    $summary = Get-FirstParagraph $markdown
    $roleName = "Java后端工程师"
    $docTitle = "$roleName 真实知识文档：$($config.topic)"
    $sourceUrl = ("repo://{0}" -f ($config.file -replace "\\", "/"))

    $documents.Add([PSCustomObject]@{
        id = $docId
        jobRoleId = 1
        jobRoleCode = "java_backend"
        title = $docTitle
        docType = $config.docType
        topic = $config.topic
        content = $markdown
        summary = $summary
        keywords = $config.keywords
        applicableQuestionTypes = @($config.questionType, "TECHNICAL", "SCENARIO")
        difficultyLevel = $config.difficulty
        recommendedExamples = @(
            "回答时先讲原理，再讲场景和取舍",
            "尽量补充你在项目或压测中的判断依据"
        )
        sourceType = "CURATED"
        sourceUrl = $sourceUrl
        status = "ACTIVE"
    })

    $sectionChunks = Split-MarkdownIntoChunks -Topic $config.topic -Text $markdown
    foreach ($section in $sectionChunks) {
        $chunks.Add([PSCustomObject]@{
            id = $chunkId
            documentId = $docId
            jobRoleId = 1
            jobRoleCode = "java_backend"
            chunkIndex = $section.chunkIndex
            content = $section.content
            summary = $section.summary
            keywords = $config.keywords
            knowledgePoints = @($config.topic, "Java后端工程师", $config.docType)
            tokenCount = $section.tokenCount
            embeddingStatus = "PENDING"
            embeddingModel = ""
        })
        $chunkId++
    }

    $answerSection = Get-AnswerSection $markdown
    if ($answerSection.Length -gt 420) {
        $answerSection = $answerSection.Substring(0, 420).Trim() + "..."
    }

    $examples.Add([PSCustomObject]@{
        id = $exampleId
        questionId = $null
        jobRoleId = 1
        jobRoleCode = "java_backend"
        questionType = $config.questionType
        topic = $config.topic
        questionExample = $config.questionExample
        title = "Java后端工程师真实优秀回答示例：$($config.topic)"
        answerContent = $answerSection
        answerLevel = "GOOD"
        structureTemplate = "结论 -> 原理 -> 场景 -> 取舍 -> 风险"
        highlightPoints = $config.highlightPoints
    })
    $exampleId++
    $docId++
}

$documents | ConvertTo-Json -Depth 8 | Set-Content -Path $documentsPath -Encoding UTF8
$chunks | ConvertTo-Json -Depth 8 | Set-Content -Path $chunksPath -Encoding UTF8
$examples | ConvertTo-Json -Depth 8 | Set-Content -Path $examplesPath -Encoding UTF8

Write-Output "documents=$documentsPath"
Write-Output "chunks=$chunksPath"
Write-Output "examples=$examplesPath"
Write-Output "documentCount=$($documents.Count)"
Write-Output "chunkCount=$($chunks.Count)"
Write-Output "exampleCount=$($examples.Count)"
