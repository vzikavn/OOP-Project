# Danh sách công việc – Thành viên 2

**Phân hệ phụ trách:** Vật phẩm, Túi đồ, Quái vật, AI & Sinh màn chơi (`items/`, `enemies/`, `stages/`)  
**Nhánh Git đề xuất:** `feat/items-enemies-stages`

---

## 1. Chức năng đề tài cần hoàn thành

- [ ] **Chức năng 3:** Cài đặt tối thiểu 3 loại quái vật có hành vi AI khác nhau: Hung hăng (`AggressiveAI`), Phòng thủ (`DefensiveAI`), Ngẫu nhiên (`RandomAI`).
- [ ] **Chức năng 4:** Cài đặt túi đồ (`Inventory`) chứa vật phẩm (bình máu, vũ khí, giáp) có giới hạn sức chứa; trang bị vũ khí/giáp làm thay đổi chỉ số thực tế của nhân vật.
- [ ] **Chức năng 8:** Sinh màn chơi (`Stage`) và các đợt quái vật tăng tiến theo độ khó.

## 2. Yêu cầu kỹ thuật OOP bắt buộc phải đáp ứng

| Mục checklist | Yêu cầu cụ thể | File gợi ý |
| :--- | :--- | :--- |
| **02 – Intro OOP** | Đóng gói hộp đen, cài đặt `__str__` hoặc `__repr__` cho mọi lớp chính | `items/`, `enemies/`, `stages/` |
| **03 – UML** | Cùng cả nhóm thiết kế & cập nhật `ClassDiagram.puml` (phần `items/`, `enemies/`, `stages/` và 2 mẫu thiết kế) | `docs/diagrams/` |
| **06 – Special Methods** | - `__eq__` và `__hash__` nhất quán (vd: `Item`)<br>- `__lt__` hoặc `@total_ordering` để sắp xếp vật phẩm/quái<br>- Toán tử số học (`+` chỉ số `Stats` hoặc gộp vật phẩm)<br>- Container `Inventory` cài đặt đủ `__len__`, `__iter__`, `__contains__`<br>- Ít nhất 1 `generator` (`yield`) sinh đợt quái / chuỗi màn chơi | `models.py`, `inventory.py`, `factory.py` |
| **08 – Polymorphism** | Tối thiểu 1 `typing.Protocol` (vd: `AIStrategy`, `Equippable`) được `mypy --strict` kiểm tra tĩnh | `ai.py`, `models.py` |
| **12 – Design Patterns** | Áp dụng và giải thích rõ 2 mẫu thiết kế:<br>1. **Strategy Pattern** cho hành vi AI của quái vật (đổi được khi chạy)<br>2. **Factory Pattern** (Factory Method / Abstract Factory) sinh màn chơi & quái theo độ khó | `ai.py`, `models.py`, `factory.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 (Thiết kế & Lớp lõi)
- [ ] Định nghĩa `Equippable(Protocol)` và cây lớp `Item` (`Consumable`, `Weapon`, `Armor`) có `__eq__`, `__hash__`, `__lt__`.
- [ ] Xây dựng khung `Inventory` có giới hạn sức chứa (`max_capacity`) và cài đặt `__len__`, `__iter__`, `__contains__`.
- [ ] Định nghĩa `AIStrategy(Protocol)` và lớp `Enemy(Entity)` kết hợp tối thiểu 1–2 chiến lược AI cơ bản.
- [ ] Viết unit test ban đầu trong `tests/test_items.py, tests/test_enemies.py, tests/test_stages.py`.

### Mốc 2 (Hoàn thiện)
- [ ] Hoàn thiện đủ 3 chiến lược AI (`AggressiveAI`, `DefensiveAI`, `RandomAI`) và khả năng hoán đổi AI lúc chạy.
- [ ] Hoàn thiện cơ chế trang bị / tháo trang bị làm cập nhật chỉ số (`Stats`) của nhân vật; ném exception phù hợp từ TV3 khi túi đầy hoặc vật phẩm không hợp lệ.
- [ ] Cài đặt `StageFactory` và `generator` (`yield`) sinh màn chơi và quái theo độ khó (`easy`, `normal`, `hard` hoặc theo tầng).
- [ ] Cài đặt `to_dict()` / `from_dict()` cho `Inventory`, `Item`, `Enemy` để TV3 lưu/tải JSON.
- [ ] Mở rộng `tests/test_items.py, tests/test_enemies.py, tests/test_stages.py` đảm bảo coverage các module mình phụ trách ≥ 75%.
- [ ] Chủ trì viết mục **Mẫu thiết kế** (vấn đề, giải pháp, sơ đồ con) trong `BaoCao.pdf`.
