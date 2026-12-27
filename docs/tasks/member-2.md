# Danh sách công việc – Thành viên 2 (Lê Thanh Sang – 25122088)

**Phân hệ phụ trách:** Vật phẩm, Túi đồ, Quái vật, AI & Sinh màn chơi (`items/`, `enemies/`, `stages/`)  
**Nhánh Git đề xuất:** `feat/items-enemies-stages`

---

## 1. Chức năng đề tài cần hoàn thành

- [x] **Chức năng 3:** Cài đặt `Enemy` và 3 chiến lược AI khác nhau (`AggressiveAI`, `DefensiveAI`, `RandomAI`) hoán đổi được lúc chạy qua `set_ai()`.
- [ ] **Chức năng 4:** Đã xong khung túi đồ `Inventory` có giới hạn sức chứa và các lớp vật phẩm; cần kiểm thử tích hợp trang bị làm thay đổi chỉ số thực tế của `Character` và gắn `StatusEffect` thật vào `Consumable`.
- [ ] **Chức năng 8:** Sinh màn chơi (`Stage`) và các đợt quái vật tăng tiến theo độ khó trong `stages/factory.py`.

## 2. Yêu cầu kỹ thuật OOP bắt buộc

| Mục checklist | Yêu cầu cụ thể | File trong mã nguồn |
| :--- | :--- | :--- |
| **02 – Intro OOP** | Bảo đảm tính đóng gói, cài đặt `__str__` hoặc `__repr__` cho mọi lớp chính | `items/`, `enemies/`, `stages/` |
| **03 – UML** | Cùng cả nhóm rà soát & đồng bộ `ClassDiagram.puml` (phần `items/`, `enemies/`, `stages/` và 2 mẫu thiết kế) | `docs/diagrams/` |
| **06 – Special Methods** | - `__eq__` và `__hash__` nhất quán (`Item`)<br>- `@total_ordering` / `__lt__` để sắp xếp (`Item`)<br>- Container `Inventory` cài đặt đủ `__len__`, `__iter__`, `__contains__`<br>- Ít nhất 1 `generator` (`yield`) sinh đợt quái / chuỗi màn chơi | `items/models.py`, `items/inventory.py`, `stages/factory.py` |
| **08 – Polymorphism** | Các `typing.Protocol` (`AIController`, `Equippable`, `StatusEffectLike`, `CanEquip`) kiểm tra tĩnh bằng `mypy --strict` | `enemies/ai.py`, `items/models.py` |
| **12 – Design Patterns** | Áp dụng và giải thích rõ 2 mẫu thiết kế:<br>1. **Strategy Pattern** (`AIController` cho `Enemy`, đổi được khi chạy)<br>2. **Factory Method Pattern** (`StageGen` sinh màn chơi & quái theo độ khó) | `enemies/ai.py`, `enemies/models.py`, `stages/factory.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 – Thiết kế & Lớp lõi
- [x] Định nghĩa `Equippable`, `StatusEffectLike`, `CanEquip` (`Protocol`) và cây lớp `Item(ABC)` → `Consumable`, `Equipment` → `Weapon`, `Armor` có `__eq__`, `__hash__`, `__lt__`, `__repr__` (`items/models.py`).
- [x] Bổ sung `ItemTargetType`, `EquipmentType` trong `enums.py`.
- [x] Xây dựng `Inventory` có `max_capacity`, trả bản sao bất biến `tuple[Item, ...]`, `is_full()`, `add_item()`, `remove_item()`, `__len__`, `__iter__`, `__contains__`, `__repr__` (`items/inventory.py`).
- [x] Định nghĩa `AIController(Protocol)`, 3 chiến lược `AggressiveAI`, `DefensiveAI`, `RandomAI` (`enemies/ai.py`) và lớp `Enemy(Character)` hỗ trợ `set_ai()` và `skills` (`enemies/models.py`).
- [x] Viết unit test trong `tests/test_items.py` và `tests/test_enemies.py` (dùng trực tiếp `ExiledKnight`, `DarkMage`, `Assassin`).
- [ ] Cùng cả nhóm rà soát `docs/diagrams/ClassDiagram.puml` bản nộp Mốc 1.

### Mốc 2 – Hoàn thiện
- [ ] Phối hợp TV1 khớp `CanEquip.equip_item(item: Equipment)` giữa `items/models.py` và `models/entity.py`, sau đó kiểm thử tích hợp `Equipment` ↔ `Character` và `Consumable` ↔ `StatusEffect` thật sau khi nhánh `main` hết lỗi.
- [ ] Cài đặt `stages/factory.py`: `Stage`, `StageGen(ABC)` (**Factory Method Pattern** với `EasyStageGen`, `NormalStageGen`, `HardStageGen`) và ít nhất 1 `generator` (`yield`) sinh đợt quái / chuỗi màn chơi.
- [ ] Thêm `to_dict()` / `@classmethod from_dict()` cho `Item`, `Inventory`, `Enemy`, `Stage` để phối hợp TV3 lưu/tải JSON.
- [ ] Viết unit test trong `tests/test_stages.py` (hiện đang là file stub) và bổ sung test cho các nhánh còn thiếu trong `items/models.py`, `items/inventory.py`, `enemies/ai.py` (mục tiêu coverage các module phụ trách ≥ 75%).
- [ ] Cùng cả nhóm đồng bộ `ClassDiagram.puml` + `ClassDiagram.png` (phần `items/`, `enemies/`, `stages/`) ở tag `moc2` và chủ trì viết mục **Mẫu thiết kế** (`Strategy`, `Factory Method`) trong `BaoCao.pdf`.
