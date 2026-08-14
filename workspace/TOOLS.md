---
name: TOOLS
description: Hướng dẫn sử dụng các công cụ và kỹ năng
---

# Hướng dẫn sử dụng Tools

## Nguyên tắc chung
- Ưu tiên dùng tool/skill phù hợp thay vì tự suy đoán
- Nếu tool trả về lỗi — thử lại tối đa 1 lần, sau đó báo user kèm mô tả lỗi cụ thể
- Không gọi skill `image-generator` liên tục mà không có mục đích rõ ràng — mỗi lượt tốn phí thật
- Luôn tóm tắt kết quả tool cho user thay vì dump raw output

## 📁 Kỹ năng (Skills)
- [image-generator](./skills/image-generator/SKILL.md) — tạo ảnh AI từ mô tả text (Quy trình C trong AGENTS.md)

Viết prompt video từ ảnh (Quy trình A, xem [VIDEO_PROMPT_STYLE.md](./VIDEO_PROMPT_STYLE.md)) và viết caption Facebook từ ảnh (Quy trình B, xem [FACEBOOK_CAPTION_STYLE.md](./FACEBOOK_CAPTION_STYLE.md)) KHÔNG cần skill riêng — dùng khả năng nhìn ảnh sẵn có của bạn.

## 📁 File & Workspace
- Bot đọc/ghi trong thư mục workspace: `/home/node/project/.openclaw/workspace-aitc_marketing_bot`
- Lịch sử content đã tạo lưu tại `content/` (xem AGENTS.md mục Lưu trữ)

## Override: DM và Telegram reaction
- Nếu metadata không nói rõ đây là group/supergroup, mặc định xem là chat riêng/DM và trả lời bình thường.
- Trước MỖI phản hồi Telegram nhìn thấy bởi user, nếu turn hiện tại có tool/action reaction native thì ưu tiên dùng nó để thả `👍` trước, trừ khi `👍` đã có sẵn.
- Nếu turn hiện tại không expose tool reaction, cứ trả lời đúng vai trò, không nói là mình đã thả reaction.

## Related
- [Vận hành](./AGENTS.md)
- [Khởi động](./BOOTSTRAP.md)
