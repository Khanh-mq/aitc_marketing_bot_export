#!/usr/bin/env python3
"""Tu lam moi User Access Token dai han (60 ngay) va lay lai Access Token cho tung Fanpage.

Co che: Facebook cho doi 1 token dai han (con song) thanh 1 token dai han MOI (reset lai
60 ngay), khong can dang nhap lai. Script nay doc token dang luu, goi API doi lay token
moi, luu de lan chay sau tiep tuc dung, roi goi /me/accounts lay Access Token rieng cho
tung Page ma tai khoan dang quan ly.

Bootstrap (chi lam 1 lan dau, bang tay):
  1. Tao App tren https://developers.facebook.com (khong can Business Portfolio).
  2. Lay App ID + App Secret (App Settings > Basic).
  3. Dung Graph API Explorer (https://developers.facebook.com/tools/explorer), chon dung App
     vua tao, chon quyen pages_show_list, pages_manage_posts, pages_read_engagement,
     Generate Access Token -> ra 1 User Access Token NGAN HAN.
  4. Chay script nay lan dau voi --token la token ngan han do de bootstrap:
       python3 refresh_fb_token.py --app-id <id> --app-secret <secret> --token "<token_ngan_han>" --out pages.json

Tu lan sau, chi can chay lai KHONG can --token (script tu doc token da luu lan truoc):
       python3 refresh_fb_token.py --app-id <id> --app-secret <secret> --out pages.json

Nen dat lich cron chay lai script nay dinh ky (vd 45 ngay/lan) de token khong bao gio het han.
"""

import argparse
import json
import os
import sys
from pathlib import Path

import requests

GRAPH_API_VERSION = "v23.0"
SKILL_DIR = Path(__file__).parent
TOKEN_STORE = SKILL_DIR / ".fb_user_token"


def exchange_long_lived_token(app_id: str, app_secret: str, current_token: str):
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/oauth/access_token"
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": current_token,
    }
    response = requests.get(url, params=params, timeout=30)
    return response.json()


def fetch_all_pages(token: str):
    pages = []
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/me/accounts"
    params = {"fields": "id,name,access_token", "access_token": token, "limit": 100}
    while url:
        response = requests.get(url, params=params, timeout=30)
        data = response.json()
        if "error" in data:
            return None, data["error"]
        pages.extend(data.get("data", []))
        url = data.get("paging", {}).get("next")
        params = None
    return pages, None


def fetch_page_by_id(page_id: str, token: str):
    url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}"
    response = requests.get(url, params={"fields": "id,name,access_token", "access_token": token}, timeout=30)
    data = response.json()
    return data if "access_token" in data else None


def fetch_known_pages_not_in(pages: list, token: str, known_pages_path: Path):
    """/me/accounts khong luon liet ke het cac page duoc gan qua Business Manager (da gap thuc te).
    Bu lai bang cach hoi truc tiep tung page_id da biet tu lan chay pages.json truoc do."""
    if not known_pages_path.exists():
        return pages
    try:
        known = json.loads(known_pages_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return pages
    have_ids = {p["id"] for p in pages}
    for entry in known:
        page_id = entry.get("page_id")
        if not page_id or page_id in have_ids:
            continue
        fetched = fetch_page_by_id(page_id, token)
        if fetched:
            pages.append(fetched)
            have_ids.add(page_id)
    return pages


def main():
    parser = argparse.ArgumentParser(description="Lam moi User Access Token dai han + lay Access Token tung Page")
    parser.add_argument("--app-id", required=True, help="App ID tren developers.facebook.com")
    parser.add_argument("--app-secret", required=True, help="App Secret tren developers.facebook.com")
    parser.add_argument(
        "--token",
        required=False,
        help="Token dau vao de doi (chi can truyen lan dau bootstrap bang token ngan han lay tu Graph API Explorer). "
             "Bo qua o cac lan chay sau, script tu doc token da luu.",
    )
    parser.add_argument("--out", required=False, help="Duong dan file JSON de luu Access Token tung Page (vd: pages.json)")
    args = parser.parse_args()

    input_token = args.token
    if not input_token:
        if not TOKEN_STORE.exists():
            print(json.dumps({
                "error": "Chua co token nao duoc luu truoc do. Lan dau phai truyen --token voi 1 token ngan han "
                         "lay tu Graph API Explorer de bootstrap."
            }, ensure_ascii=False))
            sys.exit(1)
        input_token = TOKEN_STORE.read_text(encoding="utf-8").strip()

    exchanged = exchange_long_lived_token(args.app_id, args.app_secret, input_token)
    if "error" in exchanged:
        print(json.dumps({"error": exchanged["error"]}, ensure_ascii=False))
        sys.exit(1)

    new_token = exchanged.get("access_token")
    expires_in = exchanged.get("expires_in")
    if not new_token:
        print(json.dumps({"error": "Facebook khong tra ve access_token moi", "raw": exchanged}, ensure_ascii=False))
        sys.exit(1)

    TOKEN_STORE.write_text(new_token, encoding="utf-8")
    try:
        os.chmod(TOKEN_STORE, 0o600)
    except OSError:
        pass

    pages, error = fetch_all_pages(new_token)
    if error:
        print(json.dumps({
            "warning": "Da lam moi User Token thanh cong nhung lay danh sach Page bi loi",
            "user_token_refreshed": True,
            "expires_in_seconds": expires_in,
            "page_list_error": error,
        }, ensure_ascii=False))
        sys.exit(1)

    if args.out:
        pages = fetch_known_pages_not_in(pages, new_token, Path(args.out))

    result = [
        {"page_id": p["id"], "name": p.get("name"), "access_token": p["access_token"]}
        for p in pages
        if "access_token" in p
    ]

    summary = {
        "user_token_refreshed": True,
        "expires_in_seconds": expires_in,
        "page_count": len(result),
        "pages": [{"page_id": r["page_id"], "name": r["name"]} for r in result],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\nDa luu Access Token tung Page vao: {args.out}")
        print("Luu y: file nay chua access_token thuc su, KHONG commit len git, KHONG gui qua chat cong khai.")

    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
