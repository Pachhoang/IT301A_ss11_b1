# Phân tích và thiết kế: Zalo Draft Undo CLI

Dữ liệu: `words` (list các từ của tin nhắn), `undo_stack` (hoàn tác), `redo_stack` (làm lại). Mỗi thao tác là tuple `("gõ", từ)` hoặc `("xóa", từ)`. `ArrayStack` cài bằng list, **đỉnh là phần tử cuối list**. Tin nhắn ban đầu `Chào anh Hùng` được gõ bằng `type_word` từng từ, nên cũng hoàn tác được.

## 1. Input / Output từng chức năng

| Chức năng | Input | Output thường | Bẫy |
|---|---|---|---|
| 1. Xem tin nhắn | không | `Tin nhắn: <nội dung>` | Chưa có từ: `Tin nhắn: (trống)` |
| 2. Gõ một từ | một từ | `Tin nhắn: <nội dung>`; ghi `("gõ", từ)` vào hoàn tác; **xóa sạch** làm lại | **Bẫy 5**: trống, có khoảng trắng giữa chữ, dài hơn 20: `Lỗi: Mỗi lần gõ một từ, 1 đến 20 ký tự`, không đổi gì. Khoảng trắng hai đầu được bỏ trước khi kiểm |
| 3. Xóa từ cuối | không | `Đã xóa "<từ>". Tin nhắn: <nội dung>`; ghi `("xóa", từ)`; xóa sạch làm lại | **Bẫy 5**: tin nhắn trống: `Lỗi: Tin nhắn đang trống`. **Bẫy 2**: xóa cũng làm mất các thao tác chờ làm lại |
| 4. Hoàn tác | không | `Đã hoàn tác (<gõ/xóa> "<từ>"). Tin nhắn: <nội dung>`; thao tác chuyển sang làm lại | **Bẫy 1**: hoàn tác một lần xóa thì từ quay lại cuối. **Bẫy 3**: hết thao tác: `Lỗi: Không có thao tác để hoàn tác` |
| 5. Làm lại | không | `Đã làm lại (<gõ/xóa> "<từ>"). Tin nhắn: <nội dung>`; thao tác chuyển về hoàn tác | **Bẫy 2**: không còn thao tác chờ (hoặc vừa gõ/xóa mới): `Lỗi: Không có thao tác để làm lại` |
| 6. Thoát | không | `Đã lưu bản nháp. Tạm biệt!` | |
| Khác | số khác 1–6, chữ, Enter trống | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` | In lại menu |

**Bẫy 4 (`peek`)**: `peek` chỉ đọc `_items[-1]`, không lấy ra; gọi hai lần liên tiếp cho cùng phần tử, `size` không đổi; ngăn xếp rỗng báo `IndexError("ngăn xếp rỗng")`.

Không thao tác nào làm chương trình dừng vì lỗi: lỗi dữ liệu là `ValueError`, `main` bắt và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình

```
draft = Draft(); gõ lần lượt "Chào", "anh", "Hùng"
lặp:
    in menu, đọc lựa chọn
    "6"                -> thoát vòng lặp
    không thuộc 1..5   -> in "Lựa chọn không hợp lệ...", lặp tiếp
    thử gọi hàm tương ứng; nếu ValueError -> in "Lỗi: <thông báo>"
in "Đã lưu bản nháp. Tạm biệt!"
```

Quy tắc nghiệp vụ:

```
type_word:   kiểm tra từ -> words.append -> undo.push(("gõ", từ))  -> làm rỗng redo
delete_word: words rỗng? báo lỗi -> từ = words.pop -> undo.push(("xóa", từ)) -> làm rỗng redo
undo:        undo rỗng? báo lỗi -> op = undo.pop
             "gõ": words.pop        "xóa": words.append(từ)
             redo.push(op)
redo:        redo rỗng? báo lỗi -> op = redo.pop
             "gõ": words.append(từ) "xóa": words.pop
             undo.push(op)
```

Phải kiểm tra lỗi trước khi sửa dữ liệu để thao tác lỗi không làm đổi trạng thái. Làm rỗng `redo` ở cả `type_word` và `delete_word` giải quyết lỗi "làm lại vẫn làm thao tác cũ".

## 3. Hai ngăn xếp sau từng thao tác của màn hình mẫu

Viết từ **đáy → đỉnh** (đỉnh là phần tử phải cùng). G = gõ, X = xóa.

| Bước | Tin nhắn | `undo_stack` | `redo_stack` |
|---|---|---|---|
| Bắt đầu (gõ 3 từ ban đầu) | Chào anh Hùng | `[G Chào, G anh, G Hùng]` | `[]` |
| 1. Xem tin nhắn | Chào anh Hùng | không đổi | không đổi |
| 3. Xóa "Hùng" | Chào anh | `[G Chào, G anh, G Hùng, X Hùng]` | `[]` |
| 2. Gõ "Lan" | Chào anh Lan | `[G Chào, G anh, G Hùng, X Hùng, G Lan]` | `[]` |
| 4. Hoàn tác (gõ "Lan") | Chào anh | `[G Chào, G anh, G Hùng, X Hùng]` | `[G Lan]` |

Đoạn tiếp theo của bộ phím tự kiểm tra:

| Bước | Tin nhắn | `undo_stack` | `redo_stack` |
|---|---|---|---|
| 4. Hoàn tác (xóa "Hùng") | Chào anh Hùng | `[G Chào, G anh, G Hùng]` | `[G Lan, X Hùng]` |
| 5. Làm lại (xóa "Hùng") | Chào anh | `[G Chào, G anh, G Hùng, X Hùng]` | `[G Lan]` |
| 2. Gõ "ơi" | Chào anh ơi | `[..., X Hùng, G ơi]` | `[]` (bị xóa sạch) |
| 5. Làm lại | Chào anh ơi | không đổi | `Lỗi: Không có thao tác để làm lại` |

## 4. Vì sao đỉnh ở cuối list, không ở đầu

| Cách | `push` | `pop` | Lý do |
|---|---|---|---|
| Đỉnh ở **cuối** (`append`, `pop()`) | O(1) (amortized) | O(1) | Không phải dịch phần tử nào |
| Đỉnh ở **đầu** (`insert(0, x)`, `pop(0)`) | O(n) | O(n) | Mọi phần tử phải dịch một vị trí |

Với n thao tác, cách đầu tốn tổng O(n²) so với O(n). Vì mỗi thao tác gõ/xóa/hoàn tác/làm lại đều đụng ngăn xếp, đỉnh ở cuối list giữ mọi thao tác ở O(1). `peek` cũng O(1) (`_items[-1]`).
