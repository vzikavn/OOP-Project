# Danh sách công việc – Thành viên 1 (Nguyễn Viết Hoàng Lộc – 25122077)

**Phân hệ phụ trách:** Thực thể nền, Nhân vật, Kỹ năng, Hiệu ứng trạng thái, Khả năng bị động & Mixin (`src/rpg_game/models/`)  
**Nhánh Git đề xuất:** `feat/models-characters`

---

## 1. Chức năng đề tài cần hoàn thành

- [x] **Chức năng 1:** Cài đặt tối thiểu 3 lớp nhân vật (`ExiledKnight`, `DarkMage`, `Assassin`) với chỉ số (`Stats`), cơ chế `sanity` và kỹ năng (`Skill`) riêng.
- [ ] **Chức năng 6:** Hệ thống hiệu ứng trạng thái (`StatusEffect` cùng 6 lớp con `PoisonEffect`, `StunEffect`, `RegenerationEffect`, `DefenseBoostEffect`, `DelayedDeathCurse`, `BetrayalGrowth`) đã có trong `models/effects.py`; cần hoàn tất các phần phụ thuộc còn thiếu và bổ sung kiểm thử.
- [ ] **Chức năng 7:** Cài đặt nhân vật kết hợp nhiều khả năng qua `models/abilities.py` (chuyển sang Mốc 1) và `models/mixins.py` (Mốc 2) — cả 2 hiện vẫn là stub.

## 2. Yêu cầu kỹ thuật OOP bắt buộc

| Mục checklist | Yêu cầu cụ thể | File trong mã nguồn |
| :--- | :--- | :--- |
| **02 – Intro OOP** | Bảo đảm tính đóng gói, cài đặt `__str__` hoặc `__repr__` cho mọi lớp chính | Toàn bộ `models/` |
| **03 – UML** | Cùng cả nhóm rà soát & đồng bộ `ClassDiagram.puml` (phần `models/`, gồm `<<mixin>>` ở Mốc 2) | `docs/diagrams/` |
| **04 – Life Cycle** | ≥ 1 `@classmethod` làm hàm dựng thay thế (`from_dict`), ≥ 1 thuộc tính lớp, ≥ 1 sao chép phòng thủ (defensive copy cho `skills`, `abilities`, `effects`, `equipped_items`) | `entity.py`, `characters.py`, `effects.py` |
| **05 – Encapsulation** | Thuộc tính nội bộ `_hp`, `_mp`, `_sanity` kèm `@property` kiểm tra bất biến. Dùng `@dataclass(frozen=True)` cho `Stats` | `stats.py`, `entity.py`, `characters.py` |
| **06 – Special Methods** | Toán tử số học `__add__` trên `Stats`; `__eq__` & `__hash__` nhất quán trên `Skill` | `stats.py`, `skills.py` |
| **07 – Inheritance** | Cây kế thừa 2 cấp: `Character(ABC)` → `PlayerCharacter(ABC)` → `ExiledKnight` / `DarkMage` / `Assassin`, gọi `super().__init__()` và ghi đè phương thức | `entity.py`, `characters.py` |
| **08 – Polymorphism** | Lớp cơ sở trừu tượng `Character(ABC)`, `PlayerCharacter(ABC)`, `StatusEffect(ABC)` có `@abstractmethod` | `entity.py`, `characters.py`, `effects.py` |
| **09 – Multiple Inheritance** | Ít nhất 1 Mixin dùng cho **từ 2 lớp trở lên** | `mixins.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 – Thiết kế & Lớp lõi
- [x] Tạo `Stats` (`@dataclass(frozen=True)`) với toán tử `__add__` (`models/stats.py`).
- [x] Tạo `Character(ABC)` với `_hp`, `_mp`, `@property`, `effective_stats`, sao chép phòng thủ `skills`, `add_skill()`, `spend_mp()`, `take_damage()`, `heal()`, `use_skill()`, `@abstractmethod describe_role()`, `__str__`, `__repr__` (`models/entity.py`).
- [x] Tạo `PlayerCharacter(Character, ABC)` (cơ chế `sanity` / `base_sanity` / `reset_sanity()`) và 3 lớp con `ExiledKnight`, `DarkMage`, `Assassin` (`models/characters.py`).
- [x] Tạo `Skill` (`can_use()`, `use()`, `__eq__`, `__hash__`, `__str__`, `__repr__`) (`models/skills.py`).
- [x] Viết unit test trong `tests/test_models.py` (dùng `fixture`, `parametrize`, `pytest.raises`).
- [ ] Hoàn thiện `models/abilities.py`: `Ability`, `AutoRegeneration`, `CounterAttack`, `DoomExecution`, `FrenzyAwakening`, `HyperAgility`, `LifeStealAttack` (có `stat_modifier()` và `to_dict()`) và unit test trong `tests/test_abilities.py` *(hiện đang là stub)*.
- [ ] Cùng cả nhóm rà soát `docs/diagrams/ClassDiagram.puml` bản nộp Mốc 1.

### Mốc 2 – Hoàn thiện
- [ ] **Hoàn thiện 5 file còn thiếu sau PR #17 để hết lỗi `mypy --strict` và `pytest`:**
  - `models/characters.py`: thêm `PaladinAngel`, `Valkyrie`.
  - `models/mixins.py`: `FlyableMixin`, `HealableMixin`, `ReprMixin` (dùng cho `>= 2` lớp).
  - `models/team.py`: lớp `Team` quản lý đội hình `PlayerCharacter` và `Inventory` dùng chung.
  - `models/stats.py`: bổ sung `Stats.to_dict()`.
  - `models/skills.py`: bổ sung `Skill.to_dict()`.
- [ ] Đổi tên tham số `equip_item(self, equipment: Equipment)` → `item: Equipment` trong `models/entity.py` cho khớp `CanEquip` (`items/models.py`).
- [ ] Hoàn thiện `@classmethod from_dict()` cho `Character`, `PlayerCharacter`, `Stats`, `Skill` để phối hợp TV3 lưu/tải JSON (Checklist 04).
- [ ] Mở rộng `tests/test_models.py` (kiểm thử `effects`, `mixins`, `team`, lưu/tải JSON), giữ coverage phần `models/` ≥ 75%.
- [ ] Cùng cả nhóm cập nhật `ClassDiagram.puml` + `ClassDiagram.png` (phần `models/`, gồm `<<mixin>>` và chữ ký thật của `Character`, `PlayerCharacter`, `Skill`) khớp 100% ở tag `moc2`, và viết phần Thiết kế liên quan trong `BaoCao.pdf`.
