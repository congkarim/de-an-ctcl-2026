# Hướng dẫn sử dụng skill `de-an-ctcl-dong-anh`

File này viết theo từng block để copy dùng trực tiếp.

## Nguyên tắc bắt buộc khi viết prompt

Mỗi lần dùng prompt phải nói rõ **đầu ra cụ thể**. Không nên chỉ viết "làm đề án" hoặc "kiểm tra giúp tôi" vì agent có thể không biết cần trả lời trong chat, lưu file, sửa file hay xuất bản.

Luôn thêm một mục như sau vào cuối prompt:

```text
Đầu ra cụ thể:
- Chỉ trả lời phân tích trong chat, chưa tạo file.
- Hoặc: Viết đầy đủ nội dung đề án trong chat.
- Hoặc: Tạo/sửa file Markdown tại [tên-file.md].
- Hoặc: Xuất bản thành .md, .docx, .pdf trong thư mục [dist].
- Hoặc: Tạo báo cáo kiểm tra riêng tại [ten-file-kiem-tra.md].
```

Các kiểu đầu ra thường dùng:

```text
Đầu ra cụ thể: Chỉ phân tích chủ đề và hỏi tôi xác nhận, chưa viết đề án đầy đủ, chưa tạo file.
```

```text
Đầu ra cụ thể: Viết đầy đủ đề án và lưu thành file Markdown tên [ten-file.md].
```

```text
Đầu ra cụ thể: Sửa trực tiếp file [ten-file.md], sau đó xuất lại .docx và .pdf vào thư mục dist.
```

```text
Đầu ra cụ thể: Kiểm tra file [ten-file.md], tạo báo cáo kiểm tra riêng, chỉ sửa file gốc nếu có lỗi rõ ràng.
```

## 1. Gọi skill và nhập chủ đề

Copy block này, thay phần trong ngoặc vuông:

```text
Use $de-an-ctcl-dong-anh.

Chủ đề đề án CTCL: [nhập chủ đề ngắn tại đây]

Yêu cầu:
1. Phân tích chủ đề.
2. Đề xuất tên đề án chính thức.
3. Xác định vấn đề chất lượng, phạm vi, chỉ số chính, mục tiêu SMART, giải pháp dự kiến.
4. Chưa viết toàn bộ đề án, chỉ hỏi tôi xác nhận trước.

Đầu ra cụ thể:
- Chỉ trả lời phân tích trong chat.
- Chưa tạo file.
- Chưa viết đề án đầy đủ.
```

Ví dụ:

```text
Use $de-an-ctcl-dong-anh.

Chủ đề đề án CTCL: Giảm thời gian chờ khám tại Khoa Khám bệnh.

Yêu cầu:
1. Phân tích chủ đề.
2. Đề xuất tên đề án chính thức.
3. Xác định vấn đề chất lượng, phạm vi, chỉ số chính, mục tiêu SMART, giải pháp dự kiến.
4. Chưa viết toàn bộ đề án, chỉ hỏi tôi xác nhận trước.

Đầu ra cụ thể:
- Chỉ trả lời phân tích trong chat.
- Chưa tạo file.
- Chưa viết đề án đầy đủ.
```

## 2. Xác nhận chủ đề

Sau khi agent phân tích, nếu đồng ý thì copy block này:

```text
Tôi xác nhận chủ đề và phạm vi như trên.

Hãy viết đầy đủ đề án CTCL theo mẫu BM08.QLCL14 năm 2026 của Bệnh viện Đa khoa Đông Anh.

Yêu cầu:
1. Viết bằng tiếng Việt, văn phong hành chính y tế.
2. Đủ bìa, trang hành chính, mục I-IV, biểu mẫu 01-05, phụ lục 01, phiếu chỉ số chất lượng QTQL/QLCL/14/BM01.
3. Nếu thiếu số liệu nền thì dùng placeholder [bổ sung số liệu nền], không tự bịa số.
4. Sau khi viết xong, tự kiểm tra và sửa lại một lượt trước khi đưa bản cuối.

Đầu ra cụ thể:
- Viết đầy đủ đề án.
- Lưu thành file Markdown tên [ten-file-de-an.md].
- Chưa xuất .docx/.pdf ở bước này.
```

Nếu muốn chỉnh trước khi viết, dùng block này:

```text
Điều chỉnh phân tích như sau:

1. Tên đề án: [tên muốn dùng]
2. Khoa/phòng phụ trách: [khoa/phòng]
3. Phạm vi: [phạm vi]
4. Chỉ số chính: [chỉ số]
5. Thời gian thực hiện: [thời gian]
6. Ghi chú khác: [nội dung]

Sau khi điều chỉnh, hãy hỏi tôi xác nhận lại trước khi viết đề án đầy đủ.

Đầu ra cụ thể:
- Chỉ trả lời bản phân tích đã điều chỉnh trong chat.
- Chưa tạo file.
- Chưa viết đề án đầy đủ.
```

## 3. Yêu cầu kiểm tra bản nháp

Nếu đã có bản nháp `.md` hoặc nội dung đề án, copy block này:

```text
Use $de-an-ctcl-dong-anh.

Hãy kiểm tra bản đề án CTCL này theo mẫu BM08.QLCL14 năm 2026 của Bệnh viện Đa khoa Đông Anh.

Yêu cầu kiểm tra:
1. Đủ bố cục và biểu mẫu.
2. Đúng thể thức văn bản.
3. Mục tiêu có SMART và định lượng không.
4. Chỉ số có tử số, mẫu số, nguồn số liệu, tần suất, chỉ số đích không.
5. Nội dung cải tiến có logic từ vấn đề -> nguyên nhân -> giải pháp -> hoạt động -> nguồn lực -> đánh giá không.
6. Chỉ ra lỗi cần sửa, sau đó viết lại bản đã sửa.

Đầu ra cụ thể:
- Trả lời danh sách lỗi cần sửa trong chat.
- Nếu có file đang mở hoặc được chỉ định, sửa trực tiếp file đó.
- Tạo báo cáo kiểm tra riêng tên [ten-file-kiem-tra.md].
```

Nếu cần kiểm tra một file cụ thể, dùng:

```text
Use $de-an-ctcl-dong-anh.

Kiểm tra và sửa file:
[đường dẫn file .md hoặc .docx]

Yêu cầu:
1. Đánh giá theo checklist của skill.
2. Sửa nội dung để đạt yêu cầu in nộp.
3. Giữ đúng mẫu Bệnh viện Đa khoa Đông Anh.

Đầu ra cụ thể:
- Sửa trực tiếp file được chỉ định.
- Tạo báo cáo kiểm tra riêng.
- Xuất lại .docx và .pdf vào thư mục dist.
```

## 4. Xuất bản ra `.md`, `.docx`, `.pdf`

Khi đã có file Markdown hoàn chỉnh, chạy lệnh:

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py path/to/de-an.md --out-dir dist
```

Ví dụ:

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py de-an-giam-thoi-gian-cho-kham.md --out-dir dist
```

Đặt tên file xuất ra:

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py de-an-giam-thoi-gian-cho-kham.md --out-dir dist --basename de-an-ctcl-khoa-kham-benh-2026
```

Chỉ xuất `.md` và `.docx`, bỏ qua PDF:

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py de-an-giam-thoi-gian-cho-kham.md --out-dir dist --no-pdf
```

## 5. Quy trình copy nhanh từ đầu đến cuối

### Block A - nhập chủ đề

```text
Use $de-an-ctcl-dong-anh.

Chủ đề đề án CTCL: [chủ đề]

Hãy phân tích chủ đề và hỏi tôi xác nhận trước khi viết đề án.

Đầu ra cụ thể:
- Chỉ trả lời phân tích trong chat.
- Chưa tạo file.
```

### Block B - xác nhận viết đầy đủ

```text
Tôi xác nhận. Hãy viết đầy đủ đề án CTCL theo mẫu BM08.QLCL14 năm 2026 của Bệnh viện Đa khoa Đông Anh, tự kiểm tra và sửa lại trước khi đưa bản cuối.

Đầu ra cụ thể:
- Lưu thành file Markdown tên [ten-file-de-an.md].
- Chưa xuất .docx/.pdf.
```

### Block C - lưu thành file Markdown

```text
Hãy lưu bản cuối thành file Markdown trong thư mục hiện tại.

Tên file: [ten-file-de-an.md]

Đầu ra cụ thể:
- Tạo file Markdown đúng tên trên.
- Không xuất .docx/.pdf.
```

### Block D - xuất bản

```bash
python3 de-an-ctcl-dong-anh/scripts/publish_ctcl.py [ten-file-de-an.md] --out-dir dist
```

## 6. Gợi ý thông tin nên chuẩn bị

Copy block này để điền nhanh thông tin đầu vào:

```text
Thông tin đề án:

1. Chủ đề:
2. Khoa/phòng phụ trách:
3. Trưởng nhóm:
4. Thành viên:
5. Vấn đề hiện tại:
6. Số liệu nền hiện có:
7. Mục tiêu mong muốn:
8. Thời gian thực hiện:
9. Phạm vi khảo sát:
10. Nguồn lực/kinh phí dự kiến:
11. Người thu thập số liệu:
12. Người giám sát:

Đầu ra cụ thể:
- Chỉ dùng thông tin này để phân tích/xác nhận đề án.
- Chưa tạo file nếu tôi chưa yêu cầu.
```

## 7. Prompt sửa bố cục trước khi in

Dùng khi đã có file Markdown và muốn sửa layout trước khi xuất Word/PDF:

```text
Use $de-an-ctcl-dong-anh.

Sửa bố cục trước khi in cho file:
[ten-file-de-an.md]

Yêu cầu:
1. Các bảng hành chính và bảng ký tên phải căn giữa nội dung trong từng ô.
2. Dùng Markdown pipe table có dòng căn giữa |:---:|:---:| cho bảng quốc hiệu - đơn vị, bảng ký/duyệt, bảng chữ ký cuối đề án và header phụ lục.
3. Bảng "Nhóm thực hiện" chỉ dùng để căn lề, không viền; cột vai trò căn phải, cột họ tên/chức vụ căn trái.
4. Kiểm tra ngắt trang: bìa riêng, trang hành chính riêng, phụ lục và phiếu chỉ số bắt đầu đúng trang.
5. Áp dụng lề trang: trái 3 cm, trên 2 cm, phải 1,5 cm, dưới 2 cm.
6. Heading Times New Roman cỡ 14, in đậm, không thụt đầu dòng; đoạn văn Times New Roman cỡ 14, căn đều hai bên và thụt lề đầu dòng 1,27 cm.
7. Không dùng raw HTML table vì dễ vỡ khung khi xuất DOCX/PDF.
8. Bảng quốc hiệu - đơn vị và bảng Giám đốc/Trưởng khoa ở bìa dùng để căn lề, không để viền khi xuất DOCX/PDF.
9. Biểu mẫu 01 và Biểu mẫu 03 phải bắt đầu trang mới và dùng khổ A4 ngang khi xuất DOCX/PDF.
10. Không để bảng lớn bắt đầu sát cuối trang rồi tràn xấu sang trang sau; nếu có nguy cơ tràn, tách cả biểu mẫu/bảng sang trang mới.
11. Nếu bảng bị xuống dòng xấu, ưu tiên giảm cỡ chữ hoặc nới bảng trong giới hạn lề trang, không đổi nội dung chuyên môn.
12. Không tự ý thay đổi nội dung chuyên môn nếu không cần.

Đầu ra cụ thể:
- Sửa trực tiếp file Markdown được chỉ định.
- Xuất lại .docx và .pdf vào thư mục dist.
- Báo ngắn gọn những phần đã sửa.
```

## 8. Prompt sửa lỗi DOCX/PDF vỡ khung

Dùng khi bản `.md` đọc ổn nhưng `.docx` hoặc `.pdf` bị vỡ bảng, thừa viền hoặc sai khổ giấy:

```text
Use $de-an-ctcl-dong-anh.

File cần xuất lại:
[ten-file-de-an.md]

Yêu cầu sửa lỗi in ấn:
1. Giữ nguyên nội dung chuyên môn trong file Markdown nếu không có lỗi nội dung.
2. Khi xuất DOCX/PDF, bảng quốc hiệu - đơn vị và bảng Giám đốc/Trưởng khoa ở bìa phải bỏ viền, căn giữa nội dung.
3. Bảng "Nhóm thực hiện" không viền, cột vai trò căn phải, cột họ tên/chức vụ căn trái.
4. Biểu mẫu 01 và Biểu mẫu 03 bắt đầu ở trang mới, khổ A4 ngang.
5. Áp dụng lề trang chung: trái 3 cm, trên 2 cm, phải 1,5 cm, dưới 2 cm; riêng bảng ngang có thể dùng lề hẹp hơn để không vỡ dòng.
6. Heading Times New Roman cỡ 14, in đậm, không thụt đầu dòng; đoạn văn Times New Roman cỡ 14, căn đều hai bên, thụt lề đầu dòng 1,27 cm.
7. Không để bảng lớn bị tách xấu qua trang; nếu bảng không còn đủ chỗ thì đưa cả bảng sang trang mới.
8. Nếu bảng bị xuống dòng xấu, giảm cỡ chữ hoặc chỉnh độ rộng cột, không tự đổi câu chữ chuyên môn.

Đầu ra cụ thể:
- Cập nhật script/hướng dẫn xuất bản nếu cần.
- Xuất lại .md, .docx, .pdf vào thư mục dist.
- Báo đường dẫn file đã xuất và lỗi bố cục đã sửa.
```

## 9. Prompt xuất bản sau khi đã sửa xong

```text
Use $de-an-ctcl-dong-anh.

Xuất bản file:
[ten-file-de-an.md]

Yêu cầu:
1. Tạo đủ .md, .docx, .pdf.
2. Dùng reference DOCX của mẫu BM08.QLCL14.
3. Nếu PDF lỗi thì vẫn giữ .md và .docx, đồng thời báo lỗi rõ.

Đầu ra cụ thể:
- Xuất các file vào thư mục dist.
- Trả về đường dẫn các file đã tạo.
```

## 10. Lưu ý khi dùng

- Nếu chưa có số liệu thật, yêu cầu agent dùng `[bổ sung số liệu nền]`.
- Không nên để agent tự tạo số liệu bệnh viện nếu chưa được cung cấp.
- Sau khi xuất `.docx`, nên mở Word/LibreOffice kiểm tra lại các bảng lớn, đặc biệt biểu mẫu tiến độ và kinh phí.
- Biểu mẫu 01 và Biểu mẫu 03 đã được script xuất sang trang ngang; các bảng rất rộng khác có thể cần chỉnh thêm nếu phát sinh trong từng đề án.
- Mỗi prompt phải có mục `Đầu ra cụ thể`; đây là cách hạn chế nhầm giữa trả lời trong chat, sửa file, tạo báo cáo và xuất bản.
