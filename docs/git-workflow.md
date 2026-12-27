# Quy ước Git & Kiểm tra chất lượng

## 1. Chiến lược nhánh
- `main`: Luôn ở trạng thái chạy được, sạch lỗi `ruff`, `mypy --strict` và `pytest`.
- Mỗi thành viên làm việc trên nhánh riêng theo chức năng:
  - TV1: `feat/models-...`
  - TV2: `feat/items-...`, `feat/enemies-...`, `feat/stages-...`
  - TV3: `feat/engine-...`, `feat/ui-...`

## 2. Quy tắc Commit
- Mỗi thành viên **bắt buộc commit bằng tài khoản Git cá nhân**, đều đặn từng tính năng nhỏ (tránh dồn 1–2 commit lớn sát hạn).
- Format gợi ý:
  - `feat(models): add ExiledKnight and DarkMage character classes`
  - `feat(enemies): implement Strategy pattern for monster AI`
  - `test(engine): add battle turn order unit tests`
  - `docs: update class diagram for milestone 1`

## 3. Kiểm tra trước khi Merge & Gắn Tag nộp bài
Chạy đủ 3 lệnh:
```bash
ruff check .
mypy --strict src
pytest --cov=src --cov-report=term-missing
```

Gắn tag đúng commit nộp bài:
```bash
git tag -a moc1 -m "Milestone 1 submission"
git push origin moc1
```
