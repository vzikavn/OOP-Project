# Turn-Based RPG (Đồ án cuối kỳ OOP – Python)

Đồ án cuối kỳ môn **Phương pháp lập trình hướng đối tượng (Python)** – HK1 2026–2027  
**Đề tài:** Game nhập vai theo lượt (RPG)

## Thành viên nhóm

| Vai trò | MSSV | Họ và tên | Phụ trách chính |
| :--- | :--- | :--- | :--- |
| TV1 | `251220` | `Nguyễn Viết Hoàng Lộc` | `src/rpg_game/models/`|
| TV2 | `251220` | `Lê Thanh Sang` | `src/rpg_game/items/`, `enemies/`, `stages/` |
| TV3 | `25122093` | `Phan Chấn Viễn` | `src/rpg_game/engine/`, `ui/`, `main.py`, hạ tầng & kiểm thử |

*(Cả 3 thành viên cùng đóng góp thiết kế và cập nhật `docs/diagrams/ClassDiagram.puml`. Xem chi tiết phân công trong [docs/task-allocation.md](docs/task-allocation.md).)*

## Yêu cầu môi trường

- **Python 3.12 trở lên**
- Các công cụ kiểm tra (cài qua `[dev]`): `ruff`, `mypy`, `pytest`, `pytest-cov`

## Cài đặt

```powershell
git clone https://github.com/vzikavn/OOP-Project.git
cd OOP-Project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

*(Trên macOS/Linux: thay bước kích hoạt venv bằng `source .venv/bin/activate`.)*

## Cách chạy

```powershell
python -m rpg_game.main
```

## Kiểm tra chất lượng mã nguồn

```powershell
ruff check .
mypy --strict src
pytest
```

Chạy kiểm thử kèm báo cáo coverage (yêu cầu ≥ 70% ở Mốc 2):

```powershell
pytest --cov=src --cov-report=term-missing
```

## Cấu trúc thư mục

```text
OOP-Project-repo/
├── pyproject.toml
├── README.md
├── data/                    # Dữ liệu mẫu JSON (Mốc 2)
├── docs/                    # Đề xuất, checklist, phân công, sơ đồ lớp
│   └── diagrams/
│       └── ClassDiagram.puml
├── src/rpg_game/
│   ├── main.py              # Điểm khởi chạy (if __name__ == "__main__":)
│   ├── enums.py             # Element, ActionType, BattleResult
│   ├── models/              # Entity/Character, PlayerCharacter, Skill, StatusEffect, Ability, Team, Mixin
│   ├── items/               # Item, Equippable, Inventory
│   ├── enemies/             # Enemy, AIStrategy/AIController
│   ├── stages/              # Stage, StageGen
│   ├── engine/              # BattleSystem, BattleLog, Exceptions, JSON Storage
│   └── ui/                  # Giao diện console
└── tests/                   # Bộ kiểm thử pytest
```
