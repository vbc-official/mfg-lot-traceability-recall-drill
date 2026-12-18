# Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi

> **Nhóm chuyên môn:** Sản xuất, Chất lượng, ISO & An toàn | **Kho độc lập:** `vbc-official/mfg-lot-traceability-recall-drill` | **Giấy phép:** MIT

Thiết lập quy tắc đánh mã lô (Lot/Batch Number) xuyên suốt từ nguyên vật liệu đầu vào, bán thành phẩm đến thành phẩm xuất kho, đảm bảo khả năng truy xuất 2 chiều và tổ chức diễn tập thu hồi (Mock Recall) định kỳ.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Nhà máy sản xuất thực phẩm, dược phẩm, mỹ phẩm, linh kiện ô tô/điện tử cần truy xuất nhanh phạm vi lô hàng bị lỗi để giảm thiểu thiệt hại thu hồi.
- Doanh nghiệp chuẩn bị đánh giá chứng nhận ISO 9001, ISO 22000, BRCGS, IATF 16949 hoặc yêu cầu của chuỗi siêu thị/xuất khẩu.
- Cần thực hiện diễn tập thu hồi giả định (Mock Recall) định kỳ hàng năm theo yêu cầu tiêu chuẩn.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `mfg-lot-traceability-recall-drill` để thực hiện: Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Xây dựng hệ thống truy xuất nguồn gốc theo lô (Lot) và diễn tập thu hồi."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Tiêu chuẩn ISO 9001:2015 điều khoản 8.5.2 (Nhận biết và xác định nguồn gốc) và ISO 22000:2018 điều khoản 8.3 (Hệ thống xác định nguồn gốc).
- Nguyên tắc 'Một bước trước - Một bước sau' (One step back - One step forward) trong truy xuất chuỗi cung ứng và tiêu chuẩn mã vạch GS1-128.
- Luật An toàn thực phẩm và Luật Chất lượng sản phẩm, hàng hóa về nghĩa vụ thu hồi sản phẩm không đảm bảo chất lượng.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Quy trình nhận hàng và sản xuất** | Các bước nhập kho NVL, cấp phát sản xuất, trộn mẻ (Blending), chia lô đóng gói và xuất hàng. |
| **Quy tắc đặt mã hiện tại** | Cách đánh số lô của nhà cung cấp, mã lệnh sản xuất nội bộ và hạn sử dụng/ngày sản xuất. |
| **Hệ thống ghi nhận dữ liệu** | Phần mềm ERP/WMS hoặc hệ thống thẻ lô giấy, nhật ký pha chế/lắp ráp đang sử dụng. |
| **Danh sách khách hàng và kênh phân phối** | Thông tin liên hệ đầu mối của khách hàng/nhà phân phối nhận từng lô thành phẩm để kích hoạt thu hồi khi cần. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Quy trình nhận hàng và sản xuất": "<Các bước nhập kho NVL, cấp phát sản xuất, trộn m>",
  "Quy tắc đặt mã hiện tại": "<Cách đánh số lô của nhà cung cấp, mã lệnh sản xu>",
  "Hệ thống ghi nhận dữ liệu": "<Phần mềm ERP/WMS hoặc hệ thống thẻ lô giấy, nhật>",
  "Danh sách khách hàng và kênh phân phối": "<Thông tin liên hệ đầu mối của khách hàng/nhà phâ>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Thiết lập cấu trúc mã Lô (Lot/Batch) thống nhất toàn nhà máy
  - Quy định cấu trúc mã lô không trùng lặp chứa thông tin cốt lõi (ví dụ: YYMMDD-MãChuyền-SốThứTựMẻ) cho cả nguyên vật liệu nội bộ, bán thành phẩm và thành phẩm.
  - Quy định rõ nguyên tắc tách lô khi có sự thay đổi lô nguyên liệu chính, thay đổi ca làm việc hoặc sau sự cố dừng máy lớn.

### Bước 2: Thiết lập điểm ghi nhận liên kết Lô tại kho và trên chuyền
  - Tại Kho NVL: Gắn thẻ lô nội bộ ngay khi nhập kho và áp dụng xuất theo FEFO/FIFO, ghi rõ mã lô NVL đã xuất cho từng Lệnh sản xuất.
  - Trên chuyền: Nhật ký vận hành phải ghi lại thời điểm chuyển giao giữa lô NVL cũ và lô NVL mới (Lot Changeover) để liên kết chính xác với số lượng thành phẩm tương ứng.

### Bước 3: Kiểm soát hàng tái chế (Rework) và bán thành phẩm dư đầu/cuối ca
  - Quy định nghiêm ngặt việc ghi nhận mã lô của hàng tái chế (Rework) khi đưa ngược lại vào dòng sản xuất chính (chỉ được phép ghép vào lô xác định).
  - Không đổ lẫn lộn bán thành phẩm còn dư của lô trước sang lô sau mà không ghi nhận lịch sử pha trộn.

### Bước 4: Xây dựng Quy trình Thu hồi sản phẩm (Product Recall Procedure)
  - Thành lập Ban điều phối thu hồi (Recall Team) gồm Giám đốc, QC, Kho, Kinh doanh, Pháp chế/Truyền thông kèm danh bạ liên hệ khẩn cấp.
  - Phân định rõ các bước: Phong tỏa hàng tồn kho -> Truy xuất danh sách khách hàng đã nhận lô lỗi -> Phát thông báo thu hồi -> Thu gom và xử lý tiêu hủy/tái chế.

### Bước 5: Tổ chức Diễn tập thu hồi giả định (Mock Recall) và đo lường
  - Chọn ngẫu nhiên 1 mã lô thành phẩm đã xuất bán (truy xuất ngược về NVL) hoặc 1 mã lô NVL (truy xuất xuôi ra tất cả thành phẩm và khách hàng đã nhận).
  - Bấm giờ thực hiện: mục tiêu đạt 100% cân bằng khối lượng (Mass Balance) và đầy đủ hồ sơ trong thời gian quy định (thường <= 4 giờ).

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Truy xuất 2 chiều: Backward Traceability (Thành phẩm -> Lô bán thành phẩm -> Lô NVL & NCC) và Forward Traceability (Lô NVL -> Các lô thành phẩm -> Danh sách khách hàng đã giao).
- Kiểm tra cân bằng khối lượng (Mass Balance %): (Tổng lượng đã xuất cho khách + Lượng tồn kho + Lượng phế phẩm/mẫu lưu) / Tổng lượng sản xuất ra phải đạt từ 99% đến 101%.
- Mục tiêu thời gian Mock Recall chuẩn: Hoàn tất truy xuất đầy đủ danh sách khách hàng và hồ sơ sản xuất trong vòng tối đa 4 giờ.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Ghi nhận lô nguyên vật liệu theo ngày thay vì theo từng lần đổ phễu/trộn mẻ, dẫn đến khi 1 bao nguyên liệu bị lỗi phải thu hồi toàn bộ sản lượng cả ngày hoặc cả tuần.
- [!] Quên ghi mã lô của bao bì tiếp xúc trực tiếp sản phẩm hoặc phụ gia nhỏ nhưng quan trọng.
- [!] Hồ sơ giao hàng (Packing List / Phiếu xuất kho) không ghi mã lô thành phẩm giao cho từng khách hàng nên không biết phải gọi ai để thu hồi.

### Checklist đầu ra bắt buộc
- [ ] Quy định đánh mã Lô (Lot Coding Standard) và kiểm soát truy xuất nguồn gốc từ đầu vào đến đầu ra.
- [ ] Quy trình Thu hồi sản phẩm (Recall Procedure) kèm sơ đồ Ban điều phối và mẫu thông báo thu hồi.
- [ ] Biểu mẫu liên kết Lô trên chuyền sản xuất (Lot Traceability Sheet) và Phiếu xuất kho có cột Mã Lô.
- [ ] Báo cáo kết quả Diễn tập thu hồi (Mock Recall Report) kèm bảng tính Mass Balance và thời gian hoàn thành.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/mfg-lot-traceability-recall-drill.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\mfg-lot-traceability-recall-drill` (Windows) hoặc `~/.gemini/config/plugins/mfg-lot-traceability-recall-drill` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/mfg-lot-traceability-recall-drill/` vào `.agents/skills/mfg-lot-traceability-recall-drill` hoặc `.claude/skills/mfg-lot-traceability-recall-drill`.

### Cấu trúc tệp trong Repository
```text
mfg-lot-traceability-recall-drill/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/mfg-lot-traceability-recall-drill/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
