#!/usr/bin/env python3
"""Python runner and input validator for mfg-lot-traceability-recall-drill."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "286",
  "slug": "mfg-lot-traceability-recall-drill",
  "title": "Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi",
  "description": "Thiết lập quy tắc đánh mã lô (Lot/Batch Number) xuyên suốt từ nguyên vật liệu đầu vào, bán thành phẩm đến thành phẩm xuất kho, đảm bảo khả năng truy xuất 2 chiều và tổ chức diễn tập thu hồi (Mock Recall) định kỳ.",
  "category": "Sản xuất, Chất lượng, ISO & An toàn",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Quy trình nhận hàng và sản xuất",
      "detail": "Các bước nhập kho NVL, cấp phát sản xuất, trộn mẻ (Blending), chia lô đóng gói và xuất hàng."
    },
    {
      "field": "Quy tắc đặt mã hiện tại",
      "detail": "Cách đánh số lô của nhà cung cấp, mã lệnh sản xuất nội bộ và hạn sử dụng/ngày sản xuất."
    },
    {
      "field": "Hệ thống ghi nhận dữ liệu",
      "detail": "Phần mềm ERP/WMS hoặc hệ thống thẻ lô giấy, nhật ký pha chế/lắp ráp đang sử dụng."
    },
    {
      "field": "Danh sách khách hàng và kênh phân phối",
      "detail": "Thông tin liên hệ đầu mối của khách hàng/nhà phân phối nhận từng lô thành phẩm để kích hoạt thu hồi khi cần."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Thiết lập cấu trúc mã Lô (Lot/Batch) thống nhất toàn nhà máy",
      "actions": [
        "Quy định cấu trúc mã lô không trùng lặp chứa thông tin cốt lõi (ví dụ: YYMMDD-MãChuyền-SốThứTựMẻ) cho cả nguyên vật liệu nội bộ, bán thành phẩm và thành phẩm.",
        "Quy định rõ nguyên tắc tách lô khi có sự thay đổi lô nguyên liệu chính, thay đổi ca làm việc hoặc sau sự cố dừng máy lớn."
      ]
    },
    {
      "stepTitle": "Thiết lập điểm ghi nhận liên kết Lô tại kho và trên chuyền",
      "actions": [
        "Tại Kho NVL: Gắn thẻ lô nội bộ ngay khi nhập kho và áp dụng xuất theo FEFO/FIFO, ghi rõ mã lô NVL đã xuất cho từng Lệnh sản xuất.",
        "Trên chuyền: Nhật ký vận hành phải ghi lại thời điểm chuyển giao giữa lô NVL cũ và lô NVL mới (Lot Changeover) để liên kết chính xác với số lượng thành phẩm tương ứng."
      ]
    },
    {
      "stepTitle": "Kiểm soát hàng tái chế (Rework) và bán thành phẩm dư đầu/cuối ca",
      "actions": [
        "Quy định nghiêm ngặt việc ghi nhận mã lô của hàng tái chế (Rework) khi đưa ngược lại vào dòng sản xuất chính (chỉ được phép ghép vào lô xác định).",
        "Không đổ lẫn lộn bán thành phẩm còn dư của lô trước sang lô sau mà không ghi nhận lịch sử pha trộn."
      ]
    },
    {
      "stepTitle": "Xây dựng Quy trình Thu hồi sản phẩm (Product Recall Procedure)",
      "actions": [
        "Thành lập Ban điều phối thu hồi (Recall Team) gồm Giám đốc, QC, Kho, Kinh doanh, Pháp chế/Truyền thông kèm danh bạ liên hệ khẩn cấp.",
        "Phân định rõ các bước: Phong tỏa hàng tồn kho -> Truy xuất danh sách khách hàng đã nhận lô lỗi -> Phát thông báo thu hồi -> Thu gom và xử lý tiêu hủy/tái chế."
      ]
    },
    {
      "stepTitle": "Tổ chức Diễn tập thu hồi giả định (Mock Recall) và đo lường",
      "actions": [
        "Chọn ngẫu nhiên 1 mã lô thành phẩm đã xuất bán (truy xuất ngược về NVL) hoặc 1 mã lô NVL (truy xuất xuôi ra tất cả thành phẩm và khách hàng đã nhận).",
        "Bấm giờ thực hiện: mục tiêu đạt 100% cân bằng khối lượng (Mass Balance) và đầy đủ hồ sơ trong thời gian quy định (thường <= 4 giờ)."
      ]
    }
  ],
  "rules": [
    "Truy xuất 2 chiều: Backward Traceability (Thành phẩm -> Lô bán thành phẩm -> Lô NVL & NCC) và Forward Traceability (Lô NVL -> Các lô thành phẩm -> Danh sách khách hàng đã giao).",
    "Kiểm tra cân bằng khối lượng (Mass Balance %): (Tổng lượng đã xuất cho khách + Lượng tồn kho + Lượng phế phẩm/mẫu lưu) / Tổng lượng sản xuất ra phải đạt từ 99% đến 101%.",
    "Mục tiêu thời gian Mock Recall chuẩn: Hoàn tất truy xuất đầy đủ danh sách khách hàng và hồ sơ sản xuất trong vòng tối đa 4 giờ."
  ],
  "pitfalls": [
    "Ghi nhận lô nguyên vật liệu theo ngày thay vì theo từng lần đổ phễu/trộn mẻ, dẫn đến khi 1 bao nguyên liệu bị lỗi phải thu hồi toàn bộ sản lượng cả ngày hoặc cả tuần.",
    "Quên ghi mã lô của bao bì tiếp xúc trực tiếp sản phẩm hoặc phụ gia nhỏ nhưng quan trọng.",
    "Hồ sơ giao hàng (Packing List / Phiếu xuất kho) không ghi mã lô thành phẩm giao cho từng khách hàng nên không biết phải gọi ai để thu hồi."
  ],
  "checklist": [
    "Quy định đánh mã Lô (Lot Coding Standard) và kiểm soát truy xuất nguồn gốc từ đầu vào đến đầu ra.",
    "Quy trình Thu hồi sản phẩm (Recall Procedure) kèm sơ đồ Ban điều phối và mẫu thông báo thu hồi.",
    "Biểu mẫu liên kết Lô trên chuyền sản xuất (Lot Traceability Sheet) và Phiếu xuất kho có cột Mã Lô.",
    "Báo cáo kết quả Diễn tập thu hồi (Mock Recall Report) kèm bảng tính Mass Balance và thời gian hoàn thành."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
