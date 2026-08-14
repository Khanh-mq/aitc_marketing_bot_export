#!/usr/bin/env python3
"""Lay Access Token rieng cho tung Fanpage tu 1 Access Token tong.

Access Token tong la loai da lay theo huong dan System User (xem file Word
"Huong dan lay Access Token vinh vien"), da duoc gan quyen Full control tren
nhieu Page trong Business Settings. Script nay goi Graph API /me/accounts de
liet ke toan bo Page ma token do co quyen, kem theo Access Token rieng cho
tung Page.

Dung: python3 get_page_tokens.py --token "<access_token_tong>" --out pages.json
In ra JSON ket qua tren stdout de agent doc lai.
"""

import argparse
import json
import sys

import requests

GRAPH_API_VERSION = "v23.0"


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
        params = None  # "next" da chua san toan bo query string can thiet
    return pages, None


def main():
    parser = argparse.ArgumentParser(description="Lay Access Token cho tung Fanpage tu 1 token tong")
    parser.add_argument(
        "--token",
        required=True,
        help="Access Token tong (System User Token hoac User Token dai han) co quyen tren cac Page can lay",
    )
    parser.add_argument(
        "--out",
        required=False,
        help="Duong dan file JSON de luu day du ket qua kem access_token tung page (vd: pages.json)",
    )
    args = parser.parse_args()

    pages, error = fetch_all_pages(args.token)
    if error:
        print(json.dumps({"error": error}, ensure_ascii=False))
        sys.exit(1)

    if not pages:
        print(json.dumps({
            "error": "Token khong co quyen tren bat ky Page nao, hoac thieu quyen pages_show_list khi generate token."
        }, ensure_ascii=False))
        sys.exit(1)

    result = [
        {"page_id": p["id"], "name": p.get("name"), "access_token": p["access_token"]}
        for p in pages
        if "access_token" in p
    ]

    summary = {"count": len(result), "pages": [{"page_id": r["page_id"], "name": r["name"]} for r in result]}
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\nDa luu day du (kem access_token tung page) vao: {args.out}")
        print("Luu y: file nay chua nhieu access_token thuc su, KHONG commit len git, KHONG gui qua chat cong khai.")
    else:
        print(
            "\nChua truyen --out nen access_token cua tung page KHONG duoc in kem o day de tranh lo qua "
            "terminal/log. Chay lai voi --out pages.json de luu day du."
        )

    sys.exit(0 if result else 1)


if __name__ == "__main__":
    main()
