---
name: allowed_users
description: Danh sách Telegram user ID được phép dùng quy trình sinh content
---

# Danh sách được phép sinh content

> Chỉnh sửa file này để thêm/bớt người được phép. Mỗi dòng 1 Telegram user ID (số), có thể ghi chú tên phía sau bằng dấu `#`.
> Lấy Telegram user ID của ai đó bằng cách nhờ họ nhắn thử với bot `@userinfobot` trên Telegram.

## 🧪 CHẾ ĐỘ TEST — TEST_MODE: OFF

> Chế độ test đã tắt. Chỉ Telegram user ID nằm trong danh sách bên dưới mới được đi vào quy trình sinh content.

## Danh sách ID được phép
- 5978077118  # owner, thêm ngày 28/07/2026

## Quy tắc mặc định — BẮT BUỘC (chỉ áp dụng khi TEST_MODE: OFF)
- Nếu danh sách trên **rỗng** (chưa có ID nào): **KHÔNG cho bất kỳ ai đi vào quy trình sinh content**, kể cả owner. Trả lời lịch sự rằng tính năng sinh content chưa được cấu hình quyền, cần thêm Telegram user ID vào file `allowed_users.md`.
- Nếu người đang chat có Telegram user ID **không nằm trong danh sách trên**: từ chối lịch sự, không cho vào quy trình sinh content, không tiết lộ danh sách ID cho họ.
- Chỉ người có ID nằm trong danh sách mới được đi qua quy trình ở [AGENTS.md](./AGENTS.md).

## Related
- [Vận hành](./AGENTS.md)
