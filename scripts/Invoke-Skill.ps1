<#
.SYNOPSIS
PowerShell runner for standalone skill repository mfg-lot-traceability-recall-drill.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/mfg-lot-traceability-recall-drill'
)

$ErrorActionPreference = 'Stop'
$SkillId = '286'
$SkillSlug = 'mfg-lot-traceability-recall-drill'
$RepoUrl = 'https://github.com/vbc-official/mfg-lot-traceability-recall-drill.git'

$RequiredInputs = @(
    @{ Field = 'Quy trình nhận hàng và sản xuất'; Detail = 'Các bước nhập kho NVL, cấp phát sản xuất, trộn mẻ (Blending), chia lô đóng gói và xuất hàng.' },
    @{ Field = 'Quy tắc đặt mã hiện tại'; Detail = 'Cách đánh số lô của nhà cung cấp, mã lệnh sản xuất nội bộ và hạn sử dụng/ngày sản xuất.' },
    @{ Field = 'Hệ thống ghi nhận dữ liệu'; Detail = 'Phần mềm ERP/WMS hoặc hệ thống thẻ lô giấy, nhật ký pha chế/lắp ráp đang sử dụng.' },
    @{ Field = 'Danh sách khách hàng và kênh phân phối'; Detail = 'Thông tin liên hệ đầu mối của khách hàng/nhà phân phối nhận từng lô thành phẩm để kích hoạt thu hồi khi cần.' }
)
$Checklist = @(
    'Quy định đánh mã Lô (Lot Coding Standard) và kiểm soát truy xuất nguồn gốc từ đầu vào đến đầu ra.',
    'Quy trình Thu hồi sản phẩm (Recall Procedure) kèm sơ đồ Ban điều phối và mẫu thông báo thu hồi.',
    'Biểu mẫu liên kết Lô trên chuyền sản xuất (Lot Traceability Sheet) và Phiếu xuất kho có cột Mã Lô.',
    'Báo cáo kết quả Diễn tập thu hồi (Mock Recall Report) kèm bảng tính Mass Balance và thời gian hoàn thành.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi'
            Category = 'Sản xuất, Chất lượng, ISO & An toàn'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
