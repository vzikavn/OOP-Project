# Danh sách công việc – Thành viên 3

**Phân hệ phụ trách:** Động cơ chiến đấu, Exception, Logger, Lưu/Tải JSON & Giao diện (`engine/`, `ui/`, `main.py`)  
**Nhánh Git đề xuất:** `feat/battle-engine-ui`

---

## 1. Chức năng đề tài cần hoàn thành

- [ ] **Chức năng 2:** Trận đấu theo lượt: sắp xếp thứ tự hành động theo tốc độ (`speed`), mỗi lượt người chơi chọn Tấn công, Dùng kỹ năng hoặc Dùng vật phẩm.
- [ ] **Chức năng 5:** Lưu và tải lại ván chơi bằng file JSON; ghi log diễn biến trận đấu.
- [ ] **Giao diện & Hạ tầng:** Giao diện chạy demo (Console rõ ràng hoặc Tkinter/Pygame đơn giản), quản lý cấu hình `pyproject.toml`, tích hợp toàn hệ thống.

## 2. Yêu cầu kỹ thuật OOP bắt buộc phải đáp ứng

| Mục checklist | Yêu cầu cụ thể | File gợi ý |
| :--- | :--- | :--- |
| **01 – Python for OOP** | Cấu trúc package (`src/`, `tests/`, `pyproject.toml`), `if __name__ == "__main__":`, `ruff` + `mypy --strict` sạch lỗi. Truyền hàm làm tham số (`key=` khi sort thứ tự lượt theo tốc độ, `callback` thông báo sự kiện log) | `main.py`, `battle.py` |
| **03 – UML** | Cùng cả nhóm thiết kế & cập nhật `ClassDiagram.puml` (phần `engine/`, `BattleSystem`, `BattleLog`, `SaveManager`, `GameState`) | `docs/diagrams/` |
| **08 – Polymorphism** | Vòng lặp trận đấu xử lý danh sách thực thể đa hình (`list[Entity]`), **tuyệt đối không dùng chuỗi `if/elif isinstance`** | `battle.py` |
| **10 – Exception & I/O** | - Cây exception riêng: 1 lớp gốc `GameError` + ≥ 2 lớp con (`InventoryFullError`, `InvalidActionError`, `SaveLoadError`...)<br>- Tự viết ≥ 1 **Context Manager** (`__enter__`/`__exit__` hoặc `@contextmanager`) quản lý phiên ghi log trận đấu<br>- Lưu/đọc trạng thái game bằng JSON | `exceptions.py`, `logger.py`, `storage.py` |
| **11 – Testing & SOLID** | Tổ chức `pytest` có `fixture`, `parametrize`, `pytest.raises` và **≥ 1 `mock` hoặc `fake`** (vd: giả lập input người chơi / RNG / fake entity). Kiểm soát coverage toàn dự án `>= 70%` | `tests/test_engine.py`, `tests/conftest.py` |

## 3. Kế hoạch chi tiết theo mốc

### Mốc 1 (Thiết kế & Lớp lõi)
- [ ] Thiết lập Git repo (cấp quyền đọc cho giảng viên & trợ giảng), kiểm tra chạy được `ruff`, `mypy --strict`, `pytest`.
- [ ] Tạo cây `exceptions.py` cơ bản để TV1 & TV2 dùng chung ngay từ đầu.
- [ ] Xây dựng `BattleEngine` cốt lõi: sắp xếp lượt bằng `sorted(..., key=...)`, xử lý 1 trận đánh cơ bản không dùng `isinstance`.
- [ ] Viết test ban đầu trong `tests/test_engine.py` (dùng fake/mock để test không phụ thuộc vào UI).
- [ ] Tổng hợp `DeXuat.pdf` (2–3 trang), `KiemTra.txt`, `Repo.txt` và đóng gói `NhomXX_Moc1.zip` tại tag `moc1`.

### Mốc 2 (Hoàn thiện)
- [ ] Cài đặt `BattleLogger` dạng Context Manager (`with BattleLogger(...) as log:`) và gắn `callback` vào `BattleEngine`.
- [ ] Cài đặt `SaveManager` lưu/tải JSON (xử lý lỗi file hỏng/thiếu bằng `SaveLoadError`), chuẩn bị dữ liệu mẫu trong `data/`.
- [ ] Hoàn thiện giao diện chạy demo trong `src/rpg_game/ui/` và luồng chính trong `main.py`.
- [ ] Viết test tích hợp end-to-end với `mock`/`fake`, kéo coverage toàn repo `>= 70%`.
- [ ] Tổng hợp `BaoCao.pdf`, `Checklist.pdf`, `KiemTra.txt`, `Slides.pdf`, `Repo.txt` và đóng gói `NhomXX_Moc2.zip` tại tag `moc2`.
