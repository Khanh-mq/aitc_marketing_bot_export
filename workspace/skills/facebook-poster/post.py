#!/usr/bin/env python3
"""Đăng bài (text hoặc ảnh + caption) lên Fanpage Facebook qua Graph API.

Đọc PAGE_ID / ACCESS_TOKEN từ file .env cùng thư mục (không hardcode secret trong code).
Dùng: python3 post.py --text "noi dung" [--image /duong/dan/anh.jpg]
In ra JSON kết quả trên stdout để agent đọc lại.
"""

import argparse
import json
import os
import sys
from pathlib import Path

import requests

GRAPH_API_VERSION = "v23.0"
SKILL_DIR = Path(__file__).parent
WORKSPACE_DIR = SKILL_DIR.parent.parent
PAGES_JSON_PATH = WORKSPACE_DIR / "pages.json"


def load_env_file(path: Path) -> dict:
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        env[key.strip()] = value.strip()
    return env


def get_config(page_id_override: str = None):
    if page_id_override:
        if not PAGES_JSON_PATH.exists():
            raise SystemExit(
                f"Truyen --page-id nhung khong tim thay {PAGES_JSON_PATH}. "
                "Can chay get_page_tokens.py truoc de tao pages.json."
            )
        pages = json.loads(PAGES_JSON_PATH.read_text(encoding="utf-8"))
        match = next((p for p in pages if p.get("page_id") == page_id_override), None)
        if not match:
            raise SystemExit(f"Khong tim thay page_id '{page_id_override}' trong pages.json.")
        return match["page_id"], match["access_token"]

    env = load_env_file(SKILL_DIR / ".env")
    page_id = os.environ.get("FB_PAGE_ID") or env.get("FB_PAGE_ID")
    access_token = os.environ.get("FB_ACCESS_TOKEN") or env.get("FB_ACCESS_TOKEN")
    if not page_id or not access_token:
        raise SystemExit(
            "Thieu FB_PAGE_ID hoac FB_ACCESS_TOKEN. Dien vao file .env trong thu muc skill nay "
            "(xem .env.example) hoac set bien moi truong."
        )
    return page_id, access_token


def post_text(page_id: str, access_token: str, message: str) -> dict:
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/feed"
    response = requests.post(url, data={"message": message, "access_token": access_token}, timeout=30)
    return response.json()


def post_photo(page_id: str, access_token: str, image_path: str, caption: str) -> dict:
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/photos"
    with open(image_path, "rb") as image:
        response = requests.post(
            url,
            files={"source": image},
            data={"caption": caption, "access_token": access_token},
            timeout=60,
        )
    return response.json()


def post_video(page_id: str, access_token: str, video_path: str, description: str) -> dict:
    url = f"https://graph-video.facebook.com/{GRAPH_API_VERSION}/{page_id}/videos"
    with open(video_path, "rb") as video:
        response = requests.post(
            url,
            files={"source": video},
            data={"description": description, "access_token": access_token},
            timeout=600,
        )
    return response.json()


def upload_unpublished_photo(page_id: str, access_token: str, image_path: str) -> dict:
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/photos"
    with open(image_path, "rb") as image:
        response = requests.post(
            url,
            files={"source": image},
            data={"published": "false", "access_token": access_token},
            timeout=60,
        )
    return response.json()


def post_album(page_id: str, access_token: str, image_paths: list, caption: str) -> dict:
    media_ids = []
    for path in image_paths:
        uploaded = upload_unpublished_photo(page_id, access_token, path)
        if "id" not in uploaded:
            return {"error": f"Loi upload anh {path}: {uploaded}"}
        media_ids.append(uploaded["id"])

    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/feed"
    data = {"message": caption, "access_token": access_token}
    for index, media_id in enumerate(media_ids):
        data[f"attached_media[{index}]"] = json.dumps({"media_fbid": media_id})
    response = requests.post(url, data=data, timeout=60)
    return response.json()


def main():
    parser = argparse.ArgumentParser(description="Dang bai len Fanpage Facebook")
    parser.add_argument("--text", required=True, help="Noi dung bai dang (caption neu co anh/video)")
    parser.add_argument("--image", required=False, help="Duong dan file anh (neu co, 1 anh duy nhat)")
    parser.add_argument(
        "--images",
        required=False,
        nargs="+",
        help="Danh sach nhieu duong dan anh, cach nhau bang khoang trang (dang album nhieu anh/1 bai)",
    )
    parser.add_argument("--video", required=False, help="Duong dan file video (neu co)")
    parser.add_argument(
        "--page-id",
        required=False,
        help="Page ID can dang bai, tra cuu access_token tuong ung trong pages.json (dung cho truong hop nhieu page). "
             "Bo qua thi dung FB_PAGE_ID/FB_ACCESS_TOKEN trong .env nhu binh thuong (1 page duy nhat).",
    )
    args = parser.parse_args()

    media_options = [bool(args.image), bool(args.images), bool(args.video)]
    if sum(media_options) > 1:
        print(json.dumps({"error": "Chi duoc chon 1 trong 3: --image, --images, hoac --video, khong dung dong thoi"}))
        sys.exit(1)

    page_id, access_token = get_config(args.page_id)

    if args.image:
        if not Path(args.image).exists():
            print(json.dumps({"error": f"Khong tim thay file anh: {args.image}"}))
            sys.exit(1)
        result = post_photo(page_id, access_token, args.image, args.text)
    elif args.images:
        missing = [p for p in args.images if not Path(p).exists()]
        if missing:
            print(json.dumps({"error": f"Khong tim thay file anh: {missing}"}))
            sys.exit(1)
        result = post_album(page_id, access_token, args.images, args.text)
    elif args.video:
        if not Path(args.video).exists():
            print(json.dumps({"error": f"Khong tim thay file video: {args.video}"}))
            sys.exit(1)
        result = post_video(page_id, access_token, args.video, args.text)
    else:
        result = post_text(page_id, access_token, args.text)

    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if "id" in result else 1)


if __name__ == "__main__":
    main()
