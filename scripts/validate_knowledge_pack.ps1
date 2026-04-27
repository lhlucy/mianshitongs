param(
    [string]$DocumentsPath = "",
    [string]$ChunksPath = "",
    [string]$ExamplesPath = ""
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$packDir = Join-Path $root "data/Intelliview-data/knowledge-pack"

if (-not $DocumentsPath) {
    $DocumentsPath = Join-Path $packDir "phase5-knowledge-documents.json"
}
if (-not $ChunksPath) {
    $ChunksPath = Join-Path $packDir "phase5-knowledge-chunks.json"
}
if (-not $ExamplesPath) {
    $ExamplesPath = Join-Path $packDir "phase5-excellent-answer-examples.json"
}

$templateDocumentPhrases = @(
    "需要从概念、场景、风险和实践经验四个层面说明",
    "建议先交代核心概念，再说明适用场景、方案权衡、线上经验与复盘结论",
    "只背概念、不讲项目、不讲边界条件、无法解释为什么这样做，都会明显影响评分"
)

$templateExamplePhrases = @(
    "优秀回答会先定义",
    "最后补充边界条件与风险控制",
    "关键决策、结果指标和复盘优化"
)

$allowedDocTypes = @("ROLE_GUIDE", "TECH_NOTE", "GOOD_ANSWER", "BAD_ANSWER", "SCORING_RULE", "FOLLOW_UP")
$allowedQuestionTypes = @("TECHNICAL", "PROJECT", "SCENARIO", "BEHAVIORAL", "FOLLOW_UP", "OPENING", "SUMMARY", "CHALLENGE")
$allowedSourceTypes = @("CURATED", "OFFICIAL", "PROJECT", "CRAWLED", "COMMUNITY")

function Require-File {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "文件不存在: $Path"
    }
}

function Has-Text {
    param([AllowNull()][string]$Value)
    return -not [string]::IsNullOrWhiteSpace($Value)
}

function Count-MatchedPhrases {
    param(
        [string]$Text,
        [string[]]$Phrases
    )

    if (-not (Has-Text $Text)) {
        return 0
    }

    $count = 0
    foreach ($phrase in $Phrases) {
        if ($Text.Contains($phrase)) {
            $count++
        }
    }
    return $count
}

function Is-TemplateDocument {
    param([string]$Text)
    return (Count-MatchedPhrases -Text $Text -Phrases $templateDocumentPhrases) -ge 2
}

function Is-TemplateExample {
    param([string]$Text)
    return (Count-MatchedPhrases -Text $Text -Phrases $templateExamplePhrases) -ge 2
}

function Has-Placeholder {
    param([string]$Text)
    return (Has-Text $Text) -and $Text.Contains("???")
}

Require-File $DocumentsPath
Require-File $ChunksPath
Require-File $ExamplesPath

$documents = Get-Content -LiteralPath $DocumentsPath -Raw | ConvertFrom-Json
$chunks = Get-Content -LiteralPath $ChunksPath -Raw | ConvertFrom-Json
$examples = Get-Content -LiteralPath $ExamplesPath -Raw | ConvertFrom-Json

$errors = New-Object System.Collections.Generic.List[string]
$documentIds = New-Object System.Collections.Generic.HashSet[string]
$documentTitles = New-Object System.Collections.Generic.HashSet[string]
$exampleTitles = New-Object System.Collections.Generic.HashSet[string]
$chunkKeySet = New-Object System.Collections.Generic.HashSet[string]
$chunkDocumentSet = New-Object System.Collections.Generic.HashSet[string]

foreach ($doc in $documents) {
    if (-not (Has-Text $doc.title)) { [void]$errors.Add("知识文档标题不能为空") }
    if (-not (Has-Text $doc.topic)) { [void]$errors.Add("知识文档主题不能为空: $($doc.title)") }
    if (-not (Has-Text $doc.content)) { [void]$errors.Add("知识文档正文不能为空: $($doc.title)") }
    if (-not (Has-Text $doc.summary)) { [void]$errors.Add("知识文档摘要不能为空: $($doc.title)") }
    if ($doc.id -eq $null) {
        [void]$errors.Add("知识文档ID不能为空: $($doc.title)")
    } elseif (-not $documentIds.Add([string]$doc.id)) {
        [void]$errors.Add("知识文档ID重复: $($doc.id)")
    }
    if (Has-Text $doc.title) {
        $addedTitle = $documentTitles.Add([string]$doc.title)
        if (-not $addedTitle) {
            [void]$errors.Add("知识文档标题重复: $($doc.title)")
        }
    }
    if ((Has-Text $doc.docType) -and ($allowedDocTypes -notcontains $doc.docType.ToUpper())) {
        [void]$errors.Add("不支持的文档类型: $($doc.docType)")
    }
    if ((Has-Text $doc.sourceType) -and ($allowedSourceTypes -notcontains $doc.sourceType.ToUpper())) {
        [void]$errors.Add("不支持的来源类型: $($doc.sourceType)")
    }
    if ((@("OFFICIAL", "CRAWLED") -contains ([string]$doc.sourceType).ToUpper()) -and -not (Has-Text $doc.sourceUrl)) {
        [void]$errors.Add("来源类型为 OFFICIAL/CRAWLED 时必须提供 sourceUrl: $($doc.title)")
    }
    if (Has-Placeholder $doc.content -or Has-Placeholder $doc.summary) {
        [void]$errors.Add("知识文档存在明显占位或乱码内容: $($doc.title)")
    }
    if ((Has-Text $doc.content) -and $doc.content.Trim().Length -lt 80) {
        [void]$errors.Add("知识文档正文过短: $($doc.title)")
    }
    if (Is-TemplateDocument $doc.content) {
        [void]$errors.Add("知识文档疑似模板内容: $($doc.title)")
    }
}

foreach ($chunk in $chunks) {
    if ($chunk.documentId -eq $null -or -not $documentIds.Contains([string]$chunk.documentId)) {
        [void]$errors.Add("知识片段缺少对应文档: documentId=$($chunk.documentId)")
        continue
    }
    [void]$chunkDocumentSet.Add([string]$chunk.documentId)
    if ($chunk.chunkIndex -eq $null -or [int]$chunk.chunkIndex -le 0) {
        [void]$errors.Add("知识片段 chunkIndex 必须大于 0: documentId=$($chunk.documentId)")
    }
    $chunkKey = "$($chunk.documentId)#$($chunk.chunkIndex)"
    if (-not $chunkKeySet.Add($chunkKey)) {
        [void]$errors.Add("同一文档存在重复 chunkIndex: $chunkKey")
    }
    if (-not (Has-Text $chunk.content)) { [void]$errors.Add("知识片段正文不能为空: $chunkKey") }
    if (-not (Has-Text $chunk.summary)) { [void]$errors.Add("知识片段摘要不能为空: $chunkKey") }
    if (Has-Placeholder $chunk.content -or Has-Placeholder $chunk.summary) {
        [void]$errors.Add("知识片段存在明显占位或乱码内容: $chunkKey")
    }
    if (Is-TemplateDocument $chunk.content) {
        [void]$errors.Add("知识片段疑似模板内容: $chunkKey")
    }
}

foreach ($docId in $documentIds) {
    if (-not $chunkDocumentSet.Contains($docId)) {
        [void]$errors.Add("知识文档缺少对应片段: documentId=$docId")
    }
}

foreach ($example in $examples) {
    if (-not (Has-Text $example.title)) { [void]$errors.Add("优秀回答范例标题不能为空") }
    if (Has-Text $example.title) {
        $addedExampleTitle = $exampleTitles.Add([string]$example.title)
        if (-not $addedExampleTitle) {
            [void]$errors.Add("优秀回答范例标题重复: $($example.title)")
        }
    }
    if (-not (Has-Text $example.topic)) { [void]$errors.Add("优秀回答范例主题不能为空: $($example.title)") }
    if (-not (Has-Text $example.questionExample)) { [void]$errors.Add("优秀回答范例问题示例不能为空: $($example.title)") }
    if (-not (Has-Text $example.answerContent)) { [void]$errors.Add("优秀回答范例内容不能为空: $($example.title)") }
    if (-not (Has-Text $example.structureTemplate)) { [void]$errors.Add("优秀回答范例结构模板不能为空: $($example.title)") }
    if ((Has-Text $example.questionType) -and ($allowedQuestionTypes -notcontains $example.questionType.ToUpper())) {
        [void]$errors.Add("不支持的题型: $($example.questionType)")
    }
    if (Has-Placeholder $example.answerContent -or Has-Placeholder $example.questionExample) {
        [void]$errors.Add("优秀回答范例存在明显占位或乱码内容: $($example.title)")
    }
    if ((Has-Text $example.answerContent) -and $example.answerContent.Trim().Length -lt 60) {
        [void]$errors.Add("优秀回答范例内容过短: $($example.title)")
    }
    if (Is-TemplateExample $example.answerContent) {
        [void]$errors.Add("优秀回答范例疑似模板内容: $($example.title)")
    }
}

Write-Output "documents=$($documents.Count)"
Write-Output "chunks=$($chunks.Count)"
Write-Output "examples=$($examples.Count)"

if ($errors.Count -gt 0) {
    Write-Output "validation=FAILED"
    foreach ($validationError in $errors) {
        Write-Output "error=$validationError"
    }
    exit 1
}

Write-Output "validation=PASSED"
