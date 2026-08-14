#!/usr/bin/env python3
"""Chinh sua anh AI tu 1 anh dau vao + lenh text, dung OpenAI gpt-image-1 (images/edits).

Doc OPENAI_API_KEY tu file .env cung thu muc (khong hardcode secret trong code).
Dung: python3 edit_image.py --image /duong/dan/anh_goc.jpg --prompt "lenh chinh sua" --out /duong/dan/anh_moi.png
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
API_URL = "https://api.openai.com/v1/images/edits"
SKILL_DIR = Path(__file__).parent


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


def edit_image(image_path: str, prompt: str, api_key: str) -> dict:
    with open(image_path, "rb") as image_file:
        response = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            data={"model": MODEL_ID, "prompt": prompt, "n": "1"},
            files={"image": image_file},
            timeout=120,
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
    parser = argparse.ArgumentParser(description="Chinh sua anh AI tu anh + text (OpenAI gpt-image-1)")
    parser.add_argument("--image", required=True, help="Duong dan anh dau vao")
    parser.add_argument("--prompt", required=True, help="Lenh chinh sua (tieng Anh)")
    parser.add_argument("--out", required=True, help="Duong dan file anh dau ra (.png)")
    args = parser.parse_args()

    api_key = get_api_key()
    result = edit_image(args.image, args.prompt, api_key)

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
