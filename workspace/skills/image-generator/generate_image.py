#!/usr/bin/env python3
"""Tao anh AI tu 1 doan text mo ta, dung OpenAI gpt-image-1.

Doc OPENAI_API_KEY tu file .env cung thu muc (khong hardcode secret trong code).
Dung: python3 generate_image.py --prompt "mo ta anh" --out /duong/dan/anh.png
In ra JSON ket qua tren stdout de agent doc lai.
"""

import argparse
import base64
import json
import os
import sys
from pathlib import Path

import requests

MODEL_ID = "gpt-image-1"
API_URL = "https://api.openai.com/v1/images/generations"
SKILL_DIR = Path(__file__).parent

# OpenAI's images API only accepts these fixed sizes -- map common aspect
# ratios onto the closest one instead of exposing OpenAI's exact vocabulary.
ASPECT_RATIO_TO_SIZE = {
    "1:1": "1024x1024",
    "16:9": "1536x1024",
    "3:2": "1536x1024",
    "9:16": "1024x1536",
    "4:3": "1024x1024",
}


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


def get_api_key() -> str:
    env = load_env_file(SKILL_DIR / ".env")
    api_key = os.environ.get("OPENAI_API_KEY") or env.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit(
            "Thieu OPENAI_API_KEY. Dien vao file .env trong thu muc skill nay "
            "(xem .env.example) hoac set bien moi truong."
        )
    return api_key


def generate_image(prompt: str, api_key: str, aspect_ratio: str) -> dict:
    size = ASPECT_RATIO_TO_SIZE.get(aspect_ratio, "1024x1024")
    body = {"model": MODEL_ID, "prompt": prompt, "size": size, "quality": "high", "n": 1}
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=body,
        timeout=90,
    )
    return response.json()


def extract_image_bytes(result: dict) -> bytes | None:
    data = result.get("data") or []
    for item in data:
        b64 = item.get("b64_json")
        if b64:
            return base64.b64decode(b64)
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Tao anh AI tu text (OpenAI gpt-image-1)")
    parser.add_argument("--prompt", required=True, help="Mo ta anh muon tao (tieng Anh)")
    parser.add_argument("--out", required=True, help="Duong dan file anh dau ra (.png)")
    parser.add_argument(
        "--aspect-ratio", default="1:1", help="Ti le khung anh, vi du 1:1, 16:9, 9:16, 4:3, 3:2"
    )
    args = parser.parse_args()

    api_key = get_api_key()
    result = generate_image(args.prompt, api_key, args.aspect_ratio)

    if "error" in result:
        print(json.dumps({"error": result["error"]}, ensure_ascii=False))
        sys.exit(1)

    image_bytes = extract_image_bytes(result)
    if image_bytes is None:
        print(json.dumps({"error": "Khong nhan duoc anh tu OpenAI", "raw": result}, ensure_ascii=False))
        sys.exit(1)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(image_bytes)
    print(json.dumps({"path": str(out_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
