---
name: facebook-poster
description: Đăng bài (text hoặc ảnh kèm caption) lên Fanpage Facebook qua Graph API.
---

# 📣 Đăng bài Facebook (script: `post.py`)

## Điều kiện tiên quyết — BẮT BUỘC
**CHỈ gọi script này sau khi đã hoàn thành đủ bước "Tóm tắt & Xác nhận" trong [AGENTS.md](../../AGENTS.md).** Không gọi sớm hơn.

## Cấu hình
Điền `FB_PAGE_ID` và `FB_ACCESS_TOKEN` vào file `.env` trong thư mục này (copy từ `.env.example`). Không in nội dung 2 giá trị này ra chat.

## Cách gọi (qua tool exec)
Đăng bài kèm ảnh (trường hợp phổ biến nhất — ảnh là bắt buộc theo quy trình):
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/post.py \
  --text "Nội dung caption cuối cùng (đã ghép hashtag nếu có)" \
  --image "/home/node/project/.openclaw/workspace-aitc_marketing_bot/posts/2026-07-28/123456789_143000/image.jpg"
```

Chỉ đăng text (không khuyến khích — quy trình yêu cầu ảnh bắt buộc, chỉ dùng nếu user chủ động xác nhận bỏ qua ảnh):
```bash
python3 .../post.py --text "Nội dung"
```

Đăng bài kèm video (thay cho ảnh, khi user muốn đính kèm video):
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/post.py \
  --text "Nội dung caption cuối cùng (đã ghép hashtag nếu có)" \
  --video "/home/node/project/.openclaw/workspace-aitc_marketing_bot/posts/2026-07-28/123456789_143000/video.mp4"
```

Đăng bài kèm **nhiều ảnh cùng lúc** (album, khi user gửi từ 2 ảnh trở lên cho 1 bài):
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/post.py \
  --text "Nội dung caption cuối cùng (đã ghép hashtag nếu có)" \
  --images "/duong/dan/anh1.jpg" "/duong/dan/anh2.jpg" "/duong/dan/anh3.jpg"
```
Lưu ý: **chỉ được truyền đúng 1 trong 3**: `--image` (1 ảnh) / `--images` (nhiều ảnh) / `--video` (script sẽ báo lỗi nếu truyền từ 2 trở lên đồng thời). Facebook **không hỗ trợ nhiều video trong 1 bài** — nếu user muốn đăng nhiều video, phải tách thành nhiều bài riêng, không dùng `--images` cho video. Video xử lý qua endpoint riêng của Facebook (`/videos`) nên có thể mất nhiều thời gian hơn ảnh — timeout script đặt 600s, vẫn có thể timeout với video rất lớn/mạng chậm. Với `--images`, script upload từng ảnh trước (chưa publish) rồi gộp thành 1 bài — nếu 1 ảnh bất kỳ trong danh sách lỗi, toàn bộ bài sẽ không được đăng và trả lỗi nêu rõ ảnh nào lỗi.

### Đăng cho đúng Fanpage khi có nhiều page (`--page-id`)

Nếu hệ thống đang quản lý nhiều Fanpage (xem `pages.json` — tạo bằng `get_page_tokens.py`), truyền thêm `--page-id <page_id>` để đăng đúng page đó, KHÔNG dùng Fanpage mặc định trong `.env`:
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/post.py \
  --text "Nội dung" --image "/duong/dan/anh.jpg" \
  --page-id "857521697440256"
```
Script tự tra `page_id` này trong `pages.json` (ở gốc workspace) để lấy đúng access_token tương ứng — không cần truyền token trực tiếp. Nếu bỏ qua `--page-id`, script dùng `FB_PAGE_ID`/`FB_ACCESS_TOKEN` trong `.env` như trước giờ (trường hợp chỉ có 1 page). Xem [AGENTS.md](../../AGENTS.md) mục "Xác định Fanpage theo Topic" để biết khi nào cần truyền `--page-id`.

## Kết quả trả về
Script in ra 1 dòng JSON:
- Thành công: `{"id": "<page_id>_<post_id>"}` — lấy `id` này lưu vào `facebook_post_id` trong `session.json` của phiên đăng bài.
- Thất bại: JSON lỗi từ Facebook (thường có `error.message`) — báo lại nguyên văn lỗi cho user, không tự đoán nguyên nhân nếu không chắc.

## Yêu cầu môi trường
Cần thư viện Python `requests` (thường có sẵn trong container). Nếu lỗi `ModuleNotFoundError: requests`, chạy `pip install requests` hoặc `uv pip install requests` trước.

## 🔧 Công cụ phụ trợ: `get_page_tokens.py` — lấy Access Token cho nhiều Page cùng lúc

Đây là **công cụ quản trị dùng 1 lần khi setup**, KHÔNG phải một phần của quy trình đăng bài — không gọi từ Telegram, chỉ chạy tay qua `docker exec` khi admin đang cấu hình hệ thống (ví dụ khi setup nhiều Fanpage theo hướng nhiều topic/page).

Điều kiện: đã có 1 **Access Token tổng** (System User Token đã gán quyền Full control lên nhiều Page trong Business Settings — xem file hướng dẫn "Huong dan lay Access Token vinh vien").

```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/get_page_tokens.py \
  --token "<access_token_tong>" \
  --out /home/node/project/.openclaw/workspace-aitc_marketing_bot/pages.json
```

Kết quả: in ra danh sách tên + Page ID của mọi Page mà token tổng có quyền (không in access_token ra terminal để tránh lộ qua log), và lưu đầy đủ (kèm access_token riêng từng page) vào file `--out` chỉ định.

⚠️ File `pages.json` sau khi tạo chứa nhiều access_token thật — không commit lên git, không gửi qua chat công khai, xử lý như file `.env`.

## 🔧 Công cụ phụ trợ: `refresh_fb_token.py` — tự làm mới token dài hạn (không cần System User)

Dùng khi KHÔNG lấy được System User Token (ví dụ tài khoản chưa tạo được Business Portfolio) — thay vào đó tự động "gia hạn" User Access Token dài hạn (60 ngày) định kỳ trước khi hết hạn, không cần đăng nhập lại tay mỗi lần.

**Bootstrap — chỉ làm tay đúng 1 lần:**
1. Tạo 1 App tại [developers.facebook.com](https://developers.facebook.com) (không cần Business Portfolio) → lấy **App ID** + **App Secret** (App Settings → Basic).
2. Vào [Graph API Explorer](https://developers.facebook.com/tools/explorer) → chọn đúng App vừa tạo → chọn quyền `pages_show_list`, `pages_manage_posts`, `pages_read_engagement` → **Generate Access Token** → ra 1 token **ngắn hạn**.
3. Chạy lệnh sau với token ngắn hạn đó để bootstrap:
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/refresh_fb_token.py \
  --app-id "<app_id>" --app-secret "<app_secret>" --token "<token_ngan_han_vua_lay>" \
  --out /home/node/project/.openclaw/workspace-aitc_marketing_bot/pages.json
```

**Các lần sau (không cần `--token` nữa)** — script tự đọc lại token đã lưu ở lần trước (`.fb_user_token` cùng thư mục, quyền file 600) và tự đổi lấy token 60-ngày mới:
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/facebook-poster/refresh_fb_token.py \
  --app-id "<app_id>" --app-secret "<app_secret>" \
  --out /home/node/project/.openclaw/workspace-aitc_marketing_bot/pages.json
```

**Đã cấu hình cron tự động** (job `fb-token-auto-refresh`, chạy mỗi 45 ngày, chạy âm thầm không cần báo qua chat) — không cần làm gì thêm, token sẽ tự làm mới trước khi kịp hết hạn 60 ngày. Kiểm tra trạng thái job: `openclaw cron list` hoặc `openclaw cron show fb-token-auto-refresh`. Nếu cần đổi App ID/Secret sau này (ví dụ App bị revoke), sửa lại job bằng `openclaw cron edit <id> --command "..."`.

⚠️ File `.fb_user_token` chứa token thật — không commit lên git, không gửi qua chat công khai.
