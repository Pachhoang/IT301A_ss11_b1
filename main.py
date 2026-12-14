"""Chương trình menu dòng lệnh soạn tin nhắn Zalo. Chạy: python main.py"""
from soan_tin import Draft, type_word, delete_word, undo, redo


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALO - SOẠN TIN NHẮN =====")
    print("1. Xem tin nhắn")
    print("2. Gõ một từ")
    print("3. Xóa từ cuối")
    print("4. Hoàn tác")
    print("5. Làm lại")
    print("6. Thoát")


def handle_view(draft):
    """Chức năng 1: xem tin nhắn."""
    print(f"Tin nhắn: {draft.text()}")


def handle_type(draft):
    """Chức năng 2: gõ một từ."""
    type_word(draft, input("Từ: "))
    print(f"Tin nhắn: {draft.text()}")


def handle_delete(draft):
    """Chức năng 3: xóa từ cuối."""
    word = delete_word(draft)
    print(f'Đã xóa "{word}". Tin nhắn: {draft.text()}')


def handle_undo(draft):
    """Chức năng 4: hoàn tác."""
    kind, word = undo(draft)
    print(f'Đã hoàn tác ({kind} "{word}"). Tin nhắn: {draft.text()}')


def handle_redo(draft):
    """Chức năng 5: làm lại."""
    kind, word = redo(draft)
    print(f'Đã làm lại ({kind} "{word}"). Tin nhắn: {draft.text()}')


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    draft = Draft()
    for word in ["Chào", "anh", "Hùng"]:  # tin nhắn ban đầu, gõ bằng type_word để có thể hoàn tác
        type_word(draft, word)
    handlers = {"1": handle_view, "2": handle_type, "3": handle_delete, "4": handle_undo, "5": handle_redo}
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "6":
                break
            if choice not in handlers:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
                continue
            try:
                handlers[choice](draft)
            except ValueError as error:  # dữ liệu sai hoặc không có thao tác
                print(f"Lỗi: {error}")
        except EOFError:  # hết dữ liệu nhập: thoát êm
            print()
            break
    print("Đã lưu bản nháp. Tạm biệt!")


if __name__ == "__main__":
    main()
