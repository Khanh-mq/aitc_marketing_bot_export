---
name: VIDEO_PROMPT_STYLE
description: Phong cách và mẫu viết prompt video (Quy trình A trong AGENTS.md)
---

# Phong cách viết prompt video

> ⚠️ Đây là template MẶC ĐỊNH — owner sẽ gửi mẫu prompt/kịch bản họ thích, cập nhật lại phần "Ví dụ mẫu" dưới đây theo đúng gu thật của owner khi có.

## Cấu trúc bắt buộc (1 đoạn văn liền mạch, 2-4 câu)

1. **Camera movement** — cách camera di chuyển: `slow dolly-in`, `slow orbit around the subject`, `static shot with subtle handheld sway`, `smooth pan left to right`, `slow zoom out revealing the scene`...
2. **Subject action/motion** — chủ thể trong ảnh chuyển động thế nào: xe lăn bánh/cửa mở, người quay đầu/bước đi, nước/khói/ánh sáng chuyển động, lá cây rung nhẹ theo gió...
3. **Atmosphere/lighting** — ánh sáng, thời điểm trong ngày, mood: `warm golden-hour light`, `cool cinematic blue tones at night`, `soft diffused studio lighting`...
4. **Style tags** (cuối câu) — 1 cụm ngắn chốt phong cách: `photorealistic, 4K, commercial automotive advertisement style` / `cinematic, shallow depth of field, premium brand aesthetic`.

## Nguyên tắc

- Viết bằng **tiếng Anh**, tự nhiên, không dùng bullet/gạch đầu dòng trong prompt cuối.
- KHÔNG tả lại y nguyên bối cảnh tĩnh đã có sẵn trong ảnh (màu xe, vị trí, background...) — ảnh gốc đã cung cấp đủ, prompt chỉ cần thêm CHUYỂN ĐỘNG + MOOD + STYLE.
- Tránh phủ định (`no crowd`, `without people`) — diễn đạt tích cực thay vì loại trừ.
- Ngắn gọn: 2-4 câu, không viết thành đoạn văn dài.
- Ưu tiên động từ hành động cụ thể (`glides`, `sweeps`, `reveals`, `ripples`) hơn tính từ mơ tả chung.
- KHÔNG lặp lại đúng 1 công thức ánh sáng/camera cho mọi ảnh (ví dụ mặc định luôn "warm golden-hour light") — chọn ánh sáng/mood khớp với chính ảnh gốc (thời điểm trong ảnh, trong nhà/ngoài trời, ban ngày/tối...). Các ví dụ dưới đây chỉ minh hoạ cấu trúc, không phải khuôn để chép giống nhau mỗi lần.

## Ví dụ mẫu (mặc định — sẽ thay bằng mẫu thật của owner)

**Ảnh: xe VinFast đứng yên trong showroom**
> Slow cinematic dolly-in toward the front of the car as the headlights flicker on and soft reflections ripple across the glossy paint. Warm golden-hour light streams through the showroom windows, casting long soft shadows. Photorealistic, 4K, premium automotive commercial style.

**Ảnh: sản phẩm tĩnh (ví dụ sạc pin, phụ kiện)**
> Smooth slow orbit around the product as gentle light glints move across its surface. Soft studio lighting with a subtle rim light highlighting the edges. Clean, minimal, high-end product commercial style, shallow depth of field.

**Ảnh: người đứng cạnh xe**
> Slow zoom out as the person turns slightly toward the camera and takes a relaxed step forward, hair moving gently in the breeze. Warm late-afternoon sunlight with soft lens flare. Cinematic, photorealistic, lifestyle advertisement style.

## Related
- [Vận hành](./AGENTS.md)
