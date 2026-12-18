#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
