# Phân công công việc & Lộ trình thực hiện đề tài

## 1. Phân công quản lí mã nguồn

Để 3 thành viên làm việc song song trên Git mà ít xung đột mã nguồn, hệ thống được chia thành 3 phân hệ giao tiếp qua lớp trừu tượng (`ABC`) và `Protocol`:

| Thành viên | Thư mục mã nguồn | Chức năng đề tài | Chi tiết |
| :--- | :--- | :--- | :--- |
| **TV1 – Nguyễn Viết Hoàng Lộc (25122077)** | `src/rpg_game/models/` | (1) ≥ 3 lớp nhân vật + kỹ năng<br>(6) Hiệu ứng trạng thái nhiều lượt<br>(7) Nhân vật kết hợp nhiều khả năng | [tasks/member-1.md](tasks/member-1.md) |
| **TV2 – Lê Thanh Sang (25122088)** | `src/rpg_game/items/`<br>`src/rpg_game/enemies/`<br>`src/rpg_game/stages/` | (3) ≥ 3 loại quái / hành vi AI<br>(4) Túi đồ giới hạn & trang bị đổi chỉ số<br>(8) Sinh màn chơi & quái theo độ khó | [tasks/member-2.md](tasks/member-2.md) |
| **TV3 – Phan Chấn Viễn (25122093)** | `src/rpg_game/engine/`<br>`src/rpg_game/ui/`<br>`src/rpg_game/main.py` | (2) Trận đấu theo lượt theo tốc độ<br>(5) Lưu/tải JSON + log diễn biến<br>Giao diện (CLI/GUI) & hạ tầng repo | [tasks/member-3.md](tasks/member-3.md) |

> **Trách nhiệm chung của cả 3 thành viên:**
> - Bảo đảm tính đóng gói, cài đặt `__str__` / `__repr__` cho mọi lớp chính mình viết.
> - Cùng thiết kế, rà soát và cập nhật `docs/diagrams/ClassDiagram.puml` (và `ClassDiagram.png`).
> - Viết unit test cho phân hệ mình phụ trách (`fixture`, `parametrize`, `pytest.raises`).
> - Giữ mã nguồn không lỗi khi chạy `ruff check .` và `mypy --strict src` trước khi merge vào `main`.
> - Commit đều đặn bằng tài khoản Git cá nhân và hiểu rõ từng dòng code mình đứng tên.

---

## 2. Các lớp và Protocol dùng chung

| Thành phần | Vị trí | Mô tả ngắn |
| :--- | :--- | :--- |
| **`Stats`** | `models/stats.py` | `@dataclass(frozen=True)` với toán tử `__add__` để cộng chỉ số cơ bản và trang bị. |
| **`Character(ABC)`** | `models/entity.py` | Lớp gốc đa hình cho `PlayerCharacter` (TV1) và `Enemy` (TV2): `name`, `hp`, `mp`, `is_alive`, `effective_stats`, `skills`, `add_skill()`, `spend_mp()`, `take_damage()`, `heal()`, `use_skill()`, `describe_role()` *(PR #17 đã bổ sung `abilities`, `effects`, `equipped_items`, `equip_item()`, `unequip_item()`, `tick_effects()`, `to_dict()`).* |
| **`AIController(Protocol)`** | `enemies/ai.py` | `choose_action(enemy, allies, targets) -> BattleAction` (**Strategy Pattern**). |
| **`Equippable(Protocol)`** | `items/models.py` | Thuộc tính `name` và `bonus_stats: Stats`. |
| **`StatusEffectLike(Protocol)`** | `items/models.py` | `apply_effect(target: Character) -> None` (khớp với `StatusEffect`). |
| **`CanEquip(Protocol)`** | `items/models.py` | `equip_item(item: Equipment) -> None` *(lưu ý: `entity.py` cần đổi tham số `equipment` → `item` cho khớp).* |
| **JSON (`to_dict` / `from_dict`)** | Toàn hệ thống *(Mốc 2)* | Thống nhất định dạng dict để TV3 lưu/tải đồng bộ `Team`, `Inventory`, `Enemy`, `Stage`. |

---

## 3. Lộ trình theo 2 mốc nộp bài

### Mốc 1 – Thiết kế & Lớp lõi (40% điểm)
- **TV1:** Hoàn thiện `Stats` (`__add__`), `Character(ABC)`, `PlayerCharacter(ABC)` (`sanity`), `ExiledKnight`, `DarkMage`, `Assassin`, `Skill`, `models/abilities.py` (`Ability` + 6 lớp con: `AutoRegeneration`, `CounterAttack`, `DoomExecution`, `FrenzyAwakening`, `HyperAgility`, `LifeStealAttack`), và unit test trong `tests/test_models.py`, `tests/test_abilities.py`.
- **TV2:** Hoàn thiện `Item(ABC)`, `Consumable`, `Equipment`, `Weapon`, `Armor`, các `Protocol` (`Equippable`, `StatusEffectLike`, `CanEquip`), `Inventory`, `Enemy(Character)` (nhận `skills`), `AIController(Protocol)` cùng 3 chiến lược (`AggressiveAI`, `DefensiveAI`, `RandomAI`), `ItemTargetType` / `EquipmentType` và unit test trong `tests/test_items.py`, `tests/test_enemies.py`.
- **TV3:** Thiết lập repo, `pyproject.toml`, `README.md`; hoàn thiện `enums.py` (`Element`, `ActionType`, `BattleResult`), `exceptions.py`, `BattleAction`, `BattleSystem`, `compute_turn_order`, `BattleLog` (context manager) và unit test trong `tests/test_engine.py`.
- **Chung:** Hoàn thiện bản Mốc 1 của `docs/diagrams/ClassDiagram.puml` (6 package có màu, đường vuông góc).
- **Chốt nộp Mốc 1 (TV3 + cả nhóm):**
  - Chọn **một commit không lỗi** để gắn tag `moc1` (chờ TV1 push `abilities.py` cùng 5 file thiếu còn lại của PR #17, **hoặc** dùng lại `4de9a59`).
  - Sinh lại `KiemTra.txt` (nguyên output của `ruff check .`, `mypy --strict src`, `pytest`) và đóng gói lại `Nhom13_Moc1.zip` (`DeXuat.pdf`, `ClassDiagram.png`, `ClassDiagram.puml`, `src/`, `tests/`, `pyproject.toml`, `README.md`, `KiemTra.txt`, `Repo.txt`) khớp đúng tag `moc1`.
  - Xác nhận giảng viên & trợ giảng có quyền đọc repo, và xác nhận tag `moc1` hiển thị trên GitHub.

### Mốc 2 – Hoàn thiện sản phẩm (60% điểm)
- **TV1 – Khắc phục PR #17 & hoàn thiện `models/`:**
  - Push 5 file còn thiếu: `characters.py` (`PaladinAngel`, `Valkyrie`), `mixins.py` (`FlyableMixin`, `HealableMixin`, `ReprMixin`), `team.py` (`Team`), `stats.py` (`Stats.to_dict()`), `skills.py` (`Skill.to_dict()`).
  - Đổi tham số `equip_item(self, equipment: Equipment)` → `item: Equipment` trong `entity.py` cho khớp `CanEquip`.
  - Hoàn thiện `@classmethod from_dict()` cho các lớp chính, mở rộng test trong `tests/test_models.py` (gồm `effects`, `mixins`, `team`, lưu/tải JSON).
- **TV2 – Hoàn thiện `items/`, `enemies/`, `stages/`:**
  - Kiểm thử tích hợp `Equipment` ↔ `Character.equip_item()` và `Consumable` ↔ `StatusEffect` thật sau khi nhánh `main` hết lỗi.
  - Cài đặt `stages/factory.py` (`Stage`, `StageGen(ABC)` theo **Factory Method Pattern** + `generator` bằng `yield`) và `tests/test_stages.py`.
  - Thêm `to_dict()` / `@classmethod from_dict()` cho `Item`, `Inventory`, `Enemy`, `Stage`.
  - Chủ trì viết mục **Mẫu thiết kế** (`Strategy`, `Factory Method`) trong `BaoCao.pdf`.
- **TV3 – Hoàn thiện `engine/`, `ui/`, `main.py` & kiểm thử tích hợp:**
  - Nối `BattleLog` và kích hoạt `StatusEffect` / `Ability` theo lượt vào `BattleSystem` (không dùng chuỗi `if/elif isinstance`).
  - Cài đặt `engine/storage.py` (lưu/tải JSON, bắt lỗi bằng `SaveLoadError`) và tạo dữ liệu mẫu trong `data/`.
  - Hoàn thiện giao diện dòng lệnh (CLI) trong `ui/cli.py` và luồng chính `main.py`.
  - Khôi phục lệnh `pytest --cov=src --cov-report=term-missing` trong `README.md`; viết test tích hợp dùng `mock`/`fake`, bảo đảm coverage toàn repo `>= 70%`.
- **Chung – Tài liệu & đóng gói Mốc 2:**
  - Đồng bộ `docs/diagrams/ClassDiagram.puml` + `ClassDiagram.png` khớp 100% mã nguồn ở tag `moc2` (gồm `<<mixin>>` và chữ ký thật của `Character`, `PlayerCharacter`, `Skill`, `BattleLog`).
  - Hoàn thiện `BaoCao.pdf` (≤ 20 trang, gồm 5 nguyên tắc SOLID & §8 khai báo sử dụng AI), điền `Checklist.pdf` (12 dòng), làm `Slides.pdf` (demo 10 phút), cập nhật `KiemTra.txt` (có `--cov`), `Repo.txt`, đóng gói `Nhom13_Moc2.zip` và gắn tag `moc2`.
