# Đặc tả dự án: xếp lịch trực quầy tư vấn tuyển sinh

## 1. Bối cảnh

Nhóm xây một công cụ mẫu để phân công tình nguyện viên trực **quầy tư vấn tuyển sinh của khoa** trong tuần lễ tư vấn. Quầy cần có người tiếp nhận câu hỏi và hướng dẫn khách trong từng ca. Đây là dữ liệu mô phỏng, không đại diện cho lịch trực thật.

Mỗi lịch bao gồm 4 ngày, từ thứ Hai đến thứ Năm, mỗi ngày có 2 ca:

| Mã ca | Thời gian |
|---|---|
| `T2-sang` | Thứ Hai, 08:00–12:00 |
| `T2-chieu` | Thứ Hai, 13:00–17:00 |
| `T3-sang` | Thứ Ba, 08:00–12:00 |
| `T3-chieu` | Thứ Ba, 13:00–17:00 |
| `T4-sang` | Thứ Tư, 08:00–12:00 |
| `T4-chieu` | Thứ Tư, 13:00–17:00 |
| `T5-sang` | Thứ Năm, 08:00–12:00 |
| `T5-chieu` | Thứ Năm, 13:00–17:00 |

Tên người là tên giả: `An`, `Binh`, `Chi`, `Dung`, `Ha`. Không cần xử lý kỹ năng, địa điểm, thời gian di chuyển hoặc yêu cầu nhiều người cùng trực.

## 2. Đầu vào của một đề

Environment đưa một task JSON có đúng các trường sau:

```json
{
  "id": 1,
  "people": ["An", "Binh", "Chi", "Dung", "Ha"],
  "shifts": ["T2-sang", "T2-chieu", "T3-sang", "T3-chieu", "T4-sang", "T4-chieu", "T5-sang", "T5-chieu"],
  "busy": {
    "An": ["T2-sang", "T4-chieu"],
    "Binh": ["T2-chieu", "T5-sang"],
    "Chi": ["T3-sang"],
    "Dung": ["T3-chieu", "T5-chieu"],
    "Ha": ["T4-sang"]
  },
  "max_shifts": 2
}
```

`busy` liệt kê các ca tình nguyện viên không thể trực. Mỗi đề có thể có lịch bận khác nhau; dữ liệu phải tái tạo được từ seed và phải có ít nhất một lời giải hợp lệ. Ví dụ trên có lời giải: `T2-sang: Chi`, `T2-chieu: An`, `T3-sang: Binh`, `T3-chieu: Ha`, `T4-sang: Dung`, `T4-chieu: Chi`, `T5-sang: An`, `T5-chieu: Binh`.

## 3. Việc model phải làm và định dạng trả lời

Model phải gán đúng một tình nguyện viên cho từng ca. Model chỉ trả về một JSON object, không markdown, không lời giải thích, không thêm khóa. Khóa là mã ca; giá trị là tên người.

```json
{
  "T2-sang": "Chi",
  "T2-chieu": "An",
  "T3-sang": "Binh",
  "T3-chieu": "Ha",
  "T4-sang": "Dung",
  "T4-chieu": "Chi",
  "T5-sang": "An",
  "T5-chieu": "Binh"
}
```

Prompt dùng chung:

> Bạn đang lập lịch tình nguyện viên trực quầy tư vấn tuyển sinh. Dựa trên task JSON, hãy phân công người cho tất cả các ca. Tuân thủ danh sách người, lịch bận và giới hạn số ca. Chỉ trả về một JSON object hợp lệ có dạng `{"mã-ca":"tên-người"}`; không thêm markdown hay giải thích.

## 4. Luật chấm PASS/FAIL

Verifier trả `PASS` khi và chỉ khi thỏa cả bốn luật:

1. Đầu ra parse được thành JSON object; có đúng toàn bộ ca trong `shifts`, không thiếu ca và không có ca lạ.
2. Mỗi ca có đúng một giá trị dạng chuỗi, và giá trị là một tên trong `people`.
3. Người được gán không có ca đó trong danh sách `busy` của họ.
4. Số ca được gán cho mỗi người không vượt `max_shifts`.

Mọi trường hợp khác trả `FAIL` cùng lý do cụ thể, ổn định (ví dụ `invalid_json`, `missing_shifts`, `extra_shifts`, `unknown_person`, `busy_assignment`, `max_shifts_exceeded`, `invalid_assignment_type`). Lỗi mạng/model được ghi ở trường `error` của lượt chạy và không chuyển thành FAIL của verifier. JSON có khóa trùng phải bị từ chối; không chấp nhận đầu ra chỉ ghi chữ `PASS`.

## 5. Việc thống nhất theo vai

| Vai | Phải làm theo đặc tả này |
|---|---|
| Environment | Tạo task đúng schema, đúng 5 người/8 ca, seed tái lập; bảo đảm đề có nghiệm; truyền nguyên output cho verifier. |
| Verifier | Chấm đủ bốn luật ở mục 4; xử lý đầu vào lỗi an toàn; kiểm thử cả JSON khóa trùng và các dạng sai. |
| Dataset và README | Dùng cùng prompt, schema, luật và một model trong lượt chạy chính; lọc bằng verifier; báo cáo số lượt, PASS/FAIL, lỗi API, trùng, giữ và loại. |

Không tự thêm luật như yêu cầu mỗi người phải có ít nhất một ca, cân bằng số ca, tránh hai ca liên tiếp, ưu tiên người cụ thể hoặc kiểm tra lịch học. Muốn mở rộng thì phải cập nhật đặc tả, task generator, verifier, prompt và README đồng bộ trước khi chạy dataset.
