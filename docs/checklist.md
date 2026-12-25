# Bảng Checklist 12 Yêu cầu Kỹ thuật Bắt buộc

> Điền chính xác tên file, lớp và phương thức trước khi xuất ra `Checklist.pdf` ở Mốc 2.

| Bài | Yêu cầu | Người phụ trách | Vị trí trong mã nguồn (File / Lớp / Phương thức) | Trạng thái |
| :--- | :--- | :---: | :--- | :---: |
| **01 – Python for OOP** | Package (`src/`, `tests/`, `pyproject.toml`), `if __name__ == "__main__":`, sạch `ruff` & `mypy --strict`, truyền hàm làm tham số (`key=`, `callback`) | TV3 | *(Điền vị trí)* | [ ] |
| **02 – Intro to OOP** | Đóng gói hộp đen; mọi lớp chính có `__str__` hoặc `__repr__` | Cả 3 | *(Điền vị trí)* | [ ] |
| **03 – UML** | Class diagram đủ 6 quan hệ (association, aggregation, composition, dependency, generalization, realization) + bội số | Cả 3 | `docs/diagrams/ClassDiagram.puml`, `docs/diagrams/ClassDiagram.png` | [ ] |
| **04 – Object Life Cycle** | ≥ 1 `@classmethod` thay thế (`from_dict`), ≥ 1 thuộc tính lớp, ≥ 1 sao chép phòng thủ (defensive copy) | TV1 | *(Điền vị trí)* | [ ] |
| **05 – Encapsulation** | `_name` + `@property` kiểm tra bất biến; ≥ 1 `@dataclass` có `frozen=True` | TV1 | *(Điền vị trí)* | [ ] |
| **06 – Special Methods** | `__eq__` & `__hash__` nhất quán, `__lt__`/`@total_ordering`, ≥ 1 toán tử số học, container (`__len__`, `__iter__`, `__contains__`), ≥ 1 `generator` | TV2 | *(Điền vị trí)* | [ ] |
| **07 – Inheritance** | Cây kế thừa ≥ 2 cấp, gọi `super().__init__()` và ghi đè phương thức | TV1 | *(Điền vị trí)* | [ ] |
| **08 – Polymorphism** | ≥ 1 `ABC` có `@abstractmethod` và ≥ 1 `typing.Protocol`; xử lý danh sách đa hình không dùng chuỗi `if/elif isinstance` | Cả 3 | *(Điền vị trí)* | [ ] |
| **09 – Multiple Inheritance** | ≥ 1 Mixin dùng cho từ 2 lớp trở lên | TV1 | *(Điền vị trí)* | [ ] |
| **10 – Exception Handling** | Cây exception riêng (≥ 1 gốc + 2 con), ≥ 1 context manager tự viết, lưu/đọc JSON hoặc CSV | TV3 | *(Điền vị trí)* | [ ] |
| **11 – Testing & SOLID** | `pytest` dùng `fixture`, `parametrize`, `pytest.raises`, ≥ 1 `mock`/`fake`; coverage ≥ 70%; báo cáo có tự đánh giá 5 nguyên tắc SOLID | Cả 3 (TV3 chốt) | *(Điền vị trí)* | [ ] |
| **12 – Design Patterns** | ≥ 2 mẫu thiết kế (Strategy, Factory); báo cáo giải thích vấn đề & vẽ phần class diagram tương ứng | TV2 | *(Điền vị trí)* | [ ] |
