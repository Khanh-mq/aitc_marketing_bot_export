---
name: image-generator
description: Tạo ảnh AI từ mô tả text, hoặc chỉnh sửa ảnh có sẵn theo lệnh text, dùng OpenAI gpt-image-1.
---

# 🎨 Tạo/chỉnh sửa ảnh AI

Gồm 2 script riêng, cùng đọc `OPENAI_API_KEY` từ `.env` trong thư mục này:
- `generate_image.py` — **tạo ảnh mới** từ mô tả text (Quy trình C trong AGENTS.md).
- `edit_image.py` — **chỉnh sửa 1 ảnh có sẵn** theo lệnh text (Quy trình E trong AGENTS.md).

## Điều kiện tiên quyết — BẮT BUỘC
Chỉ gọi script sau khi đã có prompt/lệnh cuối cùng theo đúng quy trình tương ứng trong [AGENTS.md](../../AGENTS.md). Mỗi lần gọi tốn phí thật — không gọi lặp lại nếu không cần.

## Cấu hình
Điền `OPENAI_API_KEY` vào file `.env` trong thư mục này (copy từ `.env.example`). Lấy key tại [platform.openai.com/api-keys](https://platform.openai.com/api-keys) — **cần tài khoản OpenAI API riêng có nạp tiền/billing, không dùng chung được với gói ChatGPT Plus** (Plus là subscription dùng qua app, không cấp API key). Không in nội dung key này ra chat.

## Tạo ảnh mới từ text (`generate_image.py`)
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/image-generator/generate_image.py \
  --prompt "A red VinFast VF8 driving along a coastal road at sunset, photorealistic, advertising photography" \
  --out /home/node/project/.openclaw/workspace-aitc_marketing_bot/content/2026-08-06/123456789_143000/image.png
```

Tuỳ chọn tỉ lệ khung ảnh (mặc định `1:1` nếu không truyền):
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/image-generator/generate_image.py \
  --prompt "..." --out "..." --aspect-ratio 16:9
```
Các tỉ lệ hỗ trợ: `1:1`, `16:9`, `9:16`, `4:3`, `3:2` (script tự quy đổi sang kích thước OpenAI hỗ trợ: `1024x1024` / `1536x1024` / `1024x1536`).

## Chỉnh sửa ảnh có sẵn theo lệnh text (`edit_image.py`)
```bash
python3 /home/node/project/.openclaw/workspace-aitc_marketing_bot/skills/image-generator/edit_image.py \
  --image /home/node/project/.openclaw/workspace-aitc_marketing_bot/media/inbound/openclaw-staged-abc123/xe.jpg \
  --prompt "Change the car color to red, keep everything else the same" \
  --out /home/node/project/.openclaw/workspace-aitc_marketing_bot/content/2026-08-06/123456789_143000/image_edited.png
```
`--image` là đường dẫn ảnh đầu vào thật (không phải mô tả) — dùng đúng đường dẫn ảnh user gửi (xem cách nhận ảnh ở AGENTS.md).

## Kết quả trả về
Cả 2 script in ra 1 dòng JSON:
- Thành công: `{"path": "<đường dẫn file ảnh đã lưu>"}` — dùng đường dẫn này để gửi ảnh lại cho user.
- Thất bại: `{"error": ...}` — báo lại cho user bằng ngôn ngữ thường (xem mục Bảo mật trong AGENTS.md), không nêu chi tiết kỹ thuật.

## Yêu cầu môi trường
Cần thư viện Python `requests` (thường có sẵn trong container). Nếu lỗi `ModuleNotFoundError: requests`, chạy `pip install requests` hoặc `uv pip install requests` trước.

## Ghi chú
- Model `gpt-image-1` có thể được OpenAI nâng cấp version (ví dụ `gpt-image-1.5`) theo thời gian. Nếu script báo lỗi model not found, kiểm tra lại model ID hiện hành tại [platform.openai.com/docs/models](https://platform.openai.com/docs/models) và cập nhật `MODEL_ID` trong file script tương ứng.
- Mỗi lượt gọi tốn phí thật theo OpenAI API pricing (khác hẳn phí ChatGPT Plus) — theo dõi usage tại [platform.openai.com/usage](https://platform.openai.com/usage).
- ⚠️ File `.env` sau khi điền key chứa secret thật — không commit lên git, không gửi qua chat công khai, xử lý như mọi file `.env` khác.
