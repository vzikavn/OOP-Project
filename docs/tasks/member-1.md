# Danh sách công việc – Thành viên 1

**Phân hệ phụ trách:** Nhân vật, Kỹ năng, Hiệu ứng trạng thái & Mixin (`src/rpg_game/models/`)  
**Nhánh Git đề xuất:** `feat/models-characters`

---

## 1. Chức năng đề tài cần hoàn thành

- [ ] **Chức năng 1:** Cài đặt tối thiểu 3 lớp nhân vật (ví dụ: `ExiledKnight`, `DarkMage`, `Assassin`) có chỉ số và kỹ năng đặc trưng riêng.
- [ ] **Chức năng 6:** Cài đặt hệ thống hiệu ứng trạng thái (ví dụ: `PoisonEffect`, `StunEffect`, `BurnEffect`...) kéo dài nhiều lượt và tự hết hạn.
- [ ] **Chức năng 7:** Cài đặt nhân vật kết hợp nhiều khả năng (ví dụ: vừa bay vừa hồi máu như `Valkyrie` / `PaladinAngel`) bằng cơ chế Mixin.

## 2. Yêu cầu kỹ thuật OOP bắt buộc phải đáp ứng

| Mục checklist | Yêu cầu cụ thể | File gợi ý |
| :--- | :--- | :--- |
| **02 – Intro OOP** | Đóng gói hộp đen, cài đặt `__str__` hoặc `__repr__` cho mọi lớp chính | Toàn bộ `models/` |
| **03 – UML** | Cùng cả nhóm thiết kế & cập nhật Class Diagram toàn hệ thống (phụ trách chính phần `models/` — đủ 6 quan hệ + bội số) | `docs/diagrams/` |
| **04 – Life Cycle** | ≥ 1 `@classmethod` làm hàm dựng thay thế (`from_dict`), ≥ 1 thuộc tính lớp (vd: `total_entities` hoặc hằng số), ≥ 1 chỗ sao chép phòng thủ (defensive copy khi trả về list kỹ năng/hiệu ứng) | `entity.py`, `characters.py` |
| **05 – Encapsulation** | Dùng thuộc tính nội bộ `_hp`, `_mp` kèm `@property` kiểm tra bất biến (không âm, không vượt quá max). Tạo `@dataclass(frozen=True)` cho `Stats` | `stats.py`, `entity.py` |
| **06 – Special Methods** | Phối hợp với TV2 cài đặt toán tử số học (`__add__`) cho `Stats` | `stats.py` |
| **07 – Inheritance** | Cây kế thừa tối thiểu 2 cấp (`Character` → `PlayerCharacter` → `ExiledKnight`/`DarkMage`/`Assassin`), dùng `super().__init__()` và ghi đè phương thức | `entity.py`, `characters.py` |
| **08 – Polymorphism** | Lớp cơ sở trừu tượng `Entity(ABC)` có `@abstractmethod` | `entity.py`, `effects.py` |
| **09 – Multiple Inheritance** | Ít nhất 1 Mixin (`FlyableMixin`, `HealableMixin`, `JsonMixin` hoặc `ReprMixin`) được tái sử dụng cho **từ 2 lớp trở lên** | `mixins.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 (Thiết kế & Lớp lõi)
- [ ] Tạo `Stats` (`@dataclass(frozen=True)`) với toán tử `__add__`.
- [ ] Tạo `Entity(ABC)` với `_hp`, `_mp`, `@property`, `@abstractmethod`, thuộc tính lớp, defensive copy.
- [ ] Tạo `PlayerCharacter(Character)` và ít nhất 3 lớp con (`ExiledKnight`, `DarkMage`, `Assassin`) + `Skill` cơ bản.
- [ ] Cùng cả nhóm hoàn thiện và xuất `ClassDiagram.puml` + `ClassDiagram.png` bản Mốc 1 vào `docs/diagrams/`.
- [ ] Viết unit test ban đầu trong `tests/test_models.py` (dùng `fixture`, `parametrize`, `pytest.raises`).

### Mốc 2 (Hoàn thiện)
- [ ] Cài đặt `StatusEffect(ABC)` và ít nhất 2 hiệu ứng (vd: Độc gây sát thương mỗi lượt, Choáng mất lượt).
- [ ] Cài đặt các Mixin (`FlyableMixin`, `HealableMixin`, `JsonMixin`...) dùng cho ≥ 2 lớp; tạo nhân vật kết hợp nhiều khả năng.
- [ ] Cài đặt `to_dict()` / `from_dict()` (`@classmethod`) đồng bộ với TV3 để lưu/tải JSON.
- [ ] Mở rộng `tests/test_models.py` đảm bảo coverage phần `models/` ≥ 75%.
- [ ] Cùng cả nhóm cập nhật Class Diagram cuối (phần `models/`) khớp 100% mã nguồn ở tag `moc2` và viết mục Thiết kế trong `BaoCao.pdf`.
