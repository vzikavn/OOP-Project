# Phân công công việc & Lộ trình thực hiện (Đề tài 2 – RPG)

## 1. Kiến trúc 3 phân hệ độc lập

Để 3 thành viên làm việc song song trên Git mà ít xung đột mã nguồn, hệ thống được chia thành 3 phân hệ giao tiếp qua lớp trừu tượng (`ABC`) và giao diện cấu trúc (`typing.Protocol`):

| Thành viên | Thư mục mã nguồn | Chức năng đề tài | Checklist OOP gánh chính | File công việc chi tiết |
| :--- | :--- | :--- | :--- | :--- |
| **Thành viên 1** | `src/rpg_game/models/` | (1) ≥ 3 lớp nhân vật + kỹ năng<br>(6) Hiệu ứng trạng thái nhiều lượt<br>(7) Nhân vật kết hợp nhiều khả năng | 04 Life Cycle, 05 Encapsulation, 07 Inheritance (2 cấp), 08 ABC, 09 Mixin | [tasks/thanh_vien_1.md](tasks/thanh_vien_1.md) |
| **Thành viên 2** | `src/rpg_game/items/`<br>`src/rpg_game/enemies/`<br>`src/rpg_game/stages/` | (3) ≥ 3 loại quái + hành vi AI<br>(4) Túi đồ giới hạn sức chứa + trang bị đổi chỉ số<br>(8) Sinh màn chơi & quái theo độ khó | 06 Special Methods (Container, toán tử, eq/hash, lt, generator), 08 Protocol, 12 Design Patterns (Strategy, Factory) | [tasks/thanh_vien_2.md](tasks/thanh_vien_2.md) |
| **Thành viên 3** | `src/rpg_game/engine/`<br>`src/rpg_game/ui/`<br>`src/rpg_game/main.py` | (2) Trận đấu theo lượt theo tốc độ<br>(5) Lưu/tải JSON + log diễn biến<br>Giao diện (CLI/GUI) & hạ tầng repo | 01 Package + `key=`/callback, 08 Đa hình không `isinstance`, 10 Exception + Context Manager + JSON, 11 Test mock/fake & coverage | [tasks/thanh_vien_3.md](tasks/thanh_vien_3.md) |

> **Trách nhiệm chung cả 3 người:**
> - Đóng gói hộp đen + `__str__` / `__repr__` cho mọi lớp mình viết (Mục 02).
> - Tự viết unit test cho phần mình phụ trách (`fixture`, `parametrize`, `pytest.raises`).
> - Không có lỗi `ruff check .` và `mypy --strict src`.
> - Commit đều đặn bằng tài khoản Git cá nhân và hiểu rõ từng dòng code mình đứng tên.

---

## 2. Hợp đồng giao diện cần chốt trong Tuần 1

Trước khi code chi tiết, cả 3 thành viên cần thống nhất 4 điểm giao tiếp sau:

1. **`Stats` (`models/stats.py`):** Các trường chỉ số cơ bản (`max_hp`, `max_mp`, `attack`, `defense`, `speed`) dạng `@dataclass(frozen=True)` và phép cộng `Stats + Stats` (TV2 dùng khi cộng chỉ số trang bị).
2. **`Entity(ABC)` (`models/entity.py`):** Các thuộc tính/phương thức chung mà `BattleEngine` (TV3) gọi đa hình cho cả `Character` (TV1) và `Enemy` (TV2): `name`, `hp`, `is_alive`, `effective_stats`, `take_damage()`, `heal()`, `tick_effects()`.
3. **`AIStrategy(Protocol)` (`enemies/ai.py`) & `Equippable(Protocol)` (`items/item.py`):** Chữ ký hàm `choose_target(...)` / `choose_action(...)` cho quái vật và thuộc tính cộng chỉ số cho trang bị.
4. **Định dạng dữ liệu JSON (`data/`):** Cấu trúc dict trả về từ `to_dict()` và nạp lại qua `from_dict()` để TV3 lưu/tải đồng bộ toàn bộ đội hình, túi đồ và màn hiện tại.

---

## 3. Kế hoạch theo 2 mốc nộp bài

### Mốc 1 – Thiết kế & Lớp lõi (40% điểm)
- **TV1:** Hoàn thiện `Stats`, `Entity(ABC)`, `Character`, 3 lớp nhân vật cơ bản; vẽ `ClassDiagram` (`.drawio`/`.puml`/`.mdj` + `.png`) đủ 6 quan hệ và bội số.
- **TV2:** Hoàn thiện `AIStrategy(Protocol)`, `Equippable(Protocol)`, lớp `Enemy` cơ bản với 1–2 AI, khung `Inventory`.
- **TV3:** Quản trị repo, hoàn thiện vòng lặp trận đấu cốt lõi (chạy được trận đơn giản), tổng hợp `DeXuat.pdf` (2–3 trang), `KiemTra.txt`, `Repo.txt`.
- **Đóng gói nộp:** `NhomXX_Moc1.zip` + gắn tag `moc1` trên Git.

### Mốc 2 – Hoàn thiện sản phẩm (60% điểm)
- **TV1:** Hoàn thiện hệ thống `StatusEffect` (độc, choáng...), Mixin kết hợp nhiều khả năng (`>= 2` lớp dùng), cập nhật `ClassDiagram` cuối.
- **TV2:** Hoàn thiện đủ 3 AI (Strategy Pattern), trang bị làm đổi chỉ số, `StageGenerator` (Factory Pattern + `generator`), đủ special methods cho `Item` & `Inventory`.
- **TV3:** Hoàn thiện cây Exception, Context Manager ghi log trận đấu, lưu/tải JSON, giao diện demo hoàn chỉnh, test tích hợp với `mock`/`fake` đưa coverage `>= 70%`.
- **Chung:** Hoàn thiện `BaoCao.pdf` (≤ 20 trang, gồm tự đánh giá 5 nguyên tắc SOLID & khai báo sử dụng AI), điền đầy đủ `Checklist.pdf`, làm `Slides.pdf` cho demo 10 phút.
- **Đóng gói nộp:** `NhomXX_Moc2.zip` + gắn tag `moc2` trên Git.
