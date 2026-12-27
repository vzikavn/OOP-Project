# Danh sách công việc – Thành viên 3 (Phan Chấn Viễn – 25122093)

**Phân hệ phụ trách:** Động cơ chiến đấu, Exception, Logger, Lưu/Tải JSON, Giao diện & Hạ tầng (`engine/`, `ui/`, `main.py`)  
**Nhánh Git đề xuất:** `feat/battle-engine-ui`

---

## 1. Chức năng đề tài cần hoàn thành

- [ ] **Chức năng 2:** Đã xong phần lõi trận đấu theo lượt sắp xếp theo `speed`; cần hoàn thiện chọn hành động Tấn công / Dùng kỹ năng / Dùng vật phẩm và kích hoạt `StatusEffect` / `Ability` khi chạy game thật.
- [ ] **Chức năng 5:** Đã xong `BattleLog` (context manager ghi log trận đấu); cần hoàn thiện lưu và tải lại ván chơi bằng JSON trong `engine/storage.py`.
- [ ] **Giao diện & Hạ tầng:** Hoàn thiện giao diện dòng lệnh (CLI) trong `ui/cli.py` và `main.py`, quản lý cấu hình `pyproject.toml`, kiểm thử tích hợp và đóng gói nộp bài.

## 2. Yêu cầu kỹ thuật OOP bắt buộc

| Mục checklist | Yêu cầu cụ thể | File trong mã nguồn |
| :--- | :--- | :--- |
| **01 – Python for OOP** | Cấu trúc package (`src/`, `tests/`, `pyproject.toml`), `if __name__ == "__main__":`, giữ mã nguồn không lỗi khi chạy `ruff` & `mypy --strict`. Truyền hàm làm tham số (`key_fn` trong `compute_turn_order`, `action_fn` và `on_event` callback trong `BattleSystem`) | `main.py`, `engine/battle.py` |
| **03 – UML** | Cùng cả nhóm rà soát & đồng bộ `ClassDiagram.puml` (phần `engine/`, `BattleSystem`, `BattleLog`, `SaveManager`, `GameState`) | `docs/diagrams/` |
| **08 – Polymorphism** | Vòng lặp trận đấu xử lý danh sách thực thể đa hình (`Character`), **không dùng chuỗi `if/elif isinstance`** | `engine/battle.py` |
| **10 – Exception & I/O** | - Cây exception riêng: `GameError` + 3 lớp con (`InventoryFullError`, `InvalidActionError`, `SaveLoadError`)<br>- **Context Manager** tự viết `BattleLog` (`__enter__` / `__exit__`, hỗ trợ `filepath` hoặc in-memory)<br>- Lưu/đọc trạng thái game bằng JSON | `engine/exceptions.py`, `engine/logger.py`, `engine/storage.py` |
| **11 – Testing & SOLID** | `pytest` dùng `fixture`, `parametrize`, `pytest.raises`, `Mock` / `FakeCharacter`, `tmp_path`. Giữ coverage toàn repo `>= 70%` | `tests/test_engine.py`, `tests/conftest.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 – Thiết kế & Lớp lõi
- [x] Thiết lập Git repo, cấu hình `pyproject.toml`, `README.md`, chạy `ruff`, `mypy --strict`, `pytest`.
- [x] Tạo `enums.py` (`Element`, `ActionType`, `BattleResult`) và cây `engine/exceptions.py` dùng chung cho cả nhóm.
- [x] Xây dựng `BattleAction` (`@dataclass(frozen=True)`), `BattleSystem` (sao chép phòng thủ `party`/`enemies`, callback `on_event` và `action_fn`, không dùng `isinstance`) và `compute_turn_order` (`key_fn`) (`engine/battle.py`).
- [x] Cài đặt `BattleLog` dạng Context Manager (`with BattleLog(...) as log:`) (`engine/logger.py`).
- [x] Viết unit test trong `tests/test_engine.py` (dùng `FakeCharacter`, `fixture`, `parametrize`, `pytest.raises`, `Mock`, `tmp_path`).
- [ ] **Chốt nộp Mốc 1:** Chọn một commit không lỗi để gắn tag `moc1` (chờ TV1 sửa PR #17 hoặc dùng `4de9a59`); kiểm tra quyền đọc GitHub cho giảng viên và trợ giảng; làm mới `src/`, `tests/` trong `Downloads\Nhom13_Moc1\`; chạy lại `KiemTra.txt` theo đúng commit gắn tag; đóng gói lại `Nhom13_Moc1.zip` (gồm `DeXuat.pdf`, `ClassDiagram.png`, `ClassDiagram.puml`, `Repo.txt`); cập nhật và push tag `moc1`.

### Mốc 2 – Hoàn thiện
- [ ] Nối `BattleLog` vào `BattleSystem`, bổ sung xử lý `BattleAction` (tấn công / kỹ năng / vật phẩm) và kích hoạt `StatusEffect` / `Ability` theo lượt mà không dùng chuỗi `if/elif isinstance`.
- [ ] Cài đặt `engine/storage.py` (hiện đang là file stub) để lưu/tải JSON (bắt lỗi file thiếu/hỏng bằng `SaveLoadError`), và tạo dữ liệu mẫu trong `data/`.
- [ ] Hoàn thiện giao diện dòng lệnh (CLI) trong `src/rpg_game/ui/cli.py` và luồng chính trong `src/rpg_game/main.py` (hiện đều đang là file stub).
- [ ] Khôi phục lệnh `pytest --cov=src --cov-report=term-missing` trong `README.md`, viết test tích hợp dùng `mock`/`fake`, giữ coverage toàn repo `>= 70%`.
- [ ] Cùng cả nhóm đồng bộ `ClassDiagram.puml` + `ClassDiagram.png` (phần `engine/`, chỉnh `BattleLog` khớp mã nguồn thật) ở tag `moc2`; tổng hợp `BaoCao.pdf` (≤ 20 trang, gồm 5 nguyên tắc SOLID & §8 khai báo sử dụng AI), điền `Checklist.pdf` (12 dòng), `Slides.pdf`, `KiemTra.txt` (có `--cov`), `Repo.txt`, đóng gói `Nhom13_Moc2.zip` và gắn tag `moc2`.
