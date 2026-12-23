#!/usr/bin/env python3
"""Regenerate apps.json from the IPAs in ipas/. Run after dropping in a new IPA, then push.

BASE is where this repo is served from (raw file root, no trailing slash).
BariStore requires source addresses to start with https://.
"""
import hashlib
import json
import os
import plistlib
import re
import sys
import zipfile
from datetime import date

BASE = os.environ.get(
    "BASE", "https://raw.githubusercontent.com/huchunju1/hcj-altsource/main"
)
ROOT = os.path.dirname(os.path.abspath(__file__))

# Per-app presentation, keyed by bundle identifier.
APPS = {
    "com.hcj.AhahaPlayer": {
        "subtitle": "啊哈播放器 iOS 客户端",
        "description": "连接 NAS 上啊哈播放器服务端的原生客户端：刷片、浏览、收藏、进度同步、DLNA 投屏。",
        "icon": "icons/ahaha.png",
        "category": "entertainment",
    },
    "com.hcj.DarkIconFix": {
        "subtitle": "深色图标修复",
        "description": "把不变色的第三方应用图标做成深色版，导出给快捷指令换图标用。",
        "icon": "icons/darkiconfix.png",
        "category": "utilities",
    },
    "com.hcj.mealcalc": {
        "subtitle": "点单本",
        "description": "点单记录小工具。",
        "icon": "icons/mealcalc.png",
        "category": "utilities",
    },
}


def ipa_info(path):
    with zipfile.ZipFile(path) as z:
        plist = next(
            n for n in z.namelist() if re.match(r"Payload/[^/]+\.app/Info\.plist$", n)
        )
        info = plistlib.loads(z.read(plist))
    data = open(path, "rb").read()
    return info, len(data), hashlib.sha256(data).hexdigest()


def main():
    apps = []
    for name in sorted(os.listdir(os.path.join(ROOT, "ipas"))):
        if not name.endswith(".ipa"):
            continue
        info, size, sha = ipa_info(os.path.join(ROOT, "ipas", name))
        bundle = info["CFBundleIdentifier"]
        meta = APPS.get(bundle, {})
        apps.append(
            {
                "name": info.get("CFBundleDisplayName") or info.get("CFBundleName"),
                "bundleIdentifier": bundle,
                "developerName": "hcj",
                "subtitle": meta.get("subtitle", ""),
                "localizedDescription": meta.get("description", ""),
                "iconURL": f"{BASE}/{meta.get('icon', 'icons/logo.png')}",
                "category": meta.get("category", "utilities"),
                "versions": [
                    {
                        "version": info["CFBundleShortVersionString"],
                        "buildVersion": str(info.get("CFBundleVersion", "")),
                        "date": date.today().isoformat(),
                        "localizedDescription": "",
                        "downloadURL": f"{BASE}/ipas/{name}",
                        "size": size,
                        "sha256": sha,
                        "minOSVersion": info.get("MinimumOSVersion", "17.0"),
                    }
                ],
            }
        )
    doc = {
        "name": "hcj 的软件源",
        "identifier": "io.github.huchunju1.hcj-altsource",
        "subtitle": "自己做的几个小应用",
        "description": "啊哈播放器、深色图标修复、点单本，未签名 IPA，BariStore / SideStore / LiveContainer 可装。",
        "iconURL": f"{BASE}/icons/logo.png",
        "website": "https://github.com/huchunju1/hcj-altsource",
        "tintColor": "15337F",
        "featuredApps": [a["bundleIdentifier"] for a in apps],
        "apps": apps,
        "news": [],
    }
    out = os.path.join(ROOT, "apps.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"{out}: {len(apps)} apps, base {BASE}")
    for a in apps:
        v = a["versions"][0]
        print(f"  {a['name']} {v['version']} ({a['bundleIdentifier']}) {v['size']} bytes")


if __name__ == "__main__":
    sys.exit(main())
