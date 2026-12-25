"""Read-only directory inventory and intent-based destination recommendations."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import stat
import sys
from collections import Counter

CATEGORIES = {
    "study": ("study", "studies", "learning", "course", "courses", "school", "university", "math", "calculus", "english", "botany", "学习", "课程", "复习", "高数", "数学", "英语", "植物学", "作业", "期末"),
    "report": ("report", "reports", "paper", "papers", "research", "thesis", "论文", "报告", "研究", "调研", "实验报告"),
    "presentation": ("presentation", "presentations", "slides", "ppt", "演示", "汇报", "课件"),
    "document": ("document", "documents", "docs", "writing", "notes", "文档", "资料", "笔记", "文字"),
    "code": ("code", "coding", "source", "src", "scripts", "software", "development", "dev", "workspace", "github", "代码", "源码", "编程", "程序", "开发", "项目"),
    "design": ("design", "designs", "artwork", "illustration", "ui", "ux", "设计", "美术", "插画", "界面", "图纸"),
    "model": ("model", "models", "modeling", "meshes", "3d", "模型", "建模", "三维"),
    "animation": ("animation", "animations", "motion", "动画", "动效"),
    "texture": ("texture", "textures", "maps", "材质", "贴图", "纹理"),
    "render": ("render", "renders", "成片", "渲染"),
    "reference": ("reference", "references", "参考图", "参考", "素材"),
    "image": ("image", "images", "photo", "photos", "pictures", "照片", "图片", "摄影"),
    "video": ("video", "videos", "film", "movies", "视频", "影片", "短片"),
    "audio": ("audio", "music", "sound", "recordings", "音频", "音乐", "录音", "声音"),
    "finance": ("finance", "financial", "invoices", "invoice", "receipts", "budget", "财务", "账单", "发票", "收据", "预算"),
    "contract": ("contract", "contracts", "agreement", "agreements", "合同", "协议"),
    "archive": ("archive", "archives", "backup", "backups", "归档", "备份", "存档"),
    "portfolio": ("portfolio", "portfolios", "作品集", "作品"),
    "data": ("data", "datasets", "dataset", "spreadsheet", "spreadsheets", "数据", "表格", "统计"),
}
APPS = {
    "blender": ("blender",),
    "cinema4d": ("cinema4d", "cinema 4d", "c4d"),
    "rhino": ("rhino", "rino", "犀牛"),
    "maya": ("maya",),
    "3dsmax": ("3dsmax", "3dmax", "3ds max"),
}
EXT_HINTS = {
    ".doc": "document", ".docx": "document", ".pdf": "document", ".md": "document",
    ".ppt": "presentation", ".pptx": "presentation", ".key": "presentation",
    ".xls": "data", ".xlsx": "data", ".csv": "data", ".json": "data",
    ".py": "code", ".js": "code", ".ts": "code", ".c": "code", ".cpp": "code",
    ".blend": "model", ".3dm": "model", ".c4d": "model", ".fbx": "model",
    ".obj": "model", ".glb": "model", ".stl": "model", ".gltf": "model",
    ".jpg": "image", ".jpeg": "image", ".png": "image", ".webp": "image",
    ".mp4": "video", ".mov": "video", ".wav": "audio", ".mp3": "audio",
    ".zip": "archive", ".7z": "archive",
}
APP_FORMATS = {".blend": "blender", ".3dm": "rhino", ".c4d": "cinema4d", ".ma": "maya", ".mb": "maya", ".max": "3dsmax"}
SKIP = {"windows", "program files", "program files (x86)", "programdata", "appdata", "system volume information", "$recycle.bin", "windowsapps", "node_modules", "site-packages", "__pycache__", "cache", "temp", "tmp", "steamapps", "recovery"}
GENERIC = {"downloads", "desktop", "documents", "下载", "桌面", "文档"}
CONFLICTS = {
    "study": {"finance", "contract"}, "report": {"finance", "contract"},
    "finance": {"study", "portfolio", "code"}, "contract": {"study", "code", "animation"},
    "animation": {"texture", "model"}, "texture": {"animation", "model"},
    "model": {"animation", "texture"}, "code": {"finance", "contract"},
}

def normalized(text):
    return re.sub(r"[\s_\-]+", "", text.casefold())

def matches(text, term):
    if re.search(r"[\u3400-\u9fff]", term):
        return normalized(term) in normalized(text)
    if not term.isascii():
        return normalized(term) in normalized(text)
    if normalized(text) == normalized(term):
        return True
    pattern = r"(?<![a-z0-9])" + r"[\s_\-]*".join(map(re.escape, term.casefold().split())) + r"(?![a-z0-9])"
    return bool(re.search(pattern, text.casefold()))

def classify(text):
    return {label for label, aliases in CATEGORIES.items() if any(matches(text, term) for term in aliases)}

def app_labels(text):
    return {label for label, aliases in APPS.items() if any(matches(text, term) for term in aliases)}

def filename_valid(name):
    if not name or name in {".", ".."} or any(c in name for c in '/\\\x00<>:"|?*') or name.endswith((".", " ")):
        return False
    if any(ord(c) < 32 for c in name):
        return False
    return not bool(re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", name.split(".", 1)[0], re.I))

def rank(folder, root, wanted, fallback, keywords, app, filename):
    parts = folder.relative_to(root).parts
    # Include the root's own name (explicit roots may be project folders).
    parts = (root.name, *parts) if root.name else parts
    if not parts:
        return None
    pos = len(parts) - 1
    labels = [classify(p) for p in parts]
    apps = set().union(*(app_labels(p) for p in parts))
    all_labels = set().union(*labels)
    leaf = labels[-1]
    if app and apps - {app}:
        return None
    disallowed = set().union(*(CONFLICTS.get(c, set()) for c in wanted))
    if leaf & disallowed and not leaf & wanted:
        return None
    score, reasons = 0, []
    hits = wanted & all_labels
    leaf_hits = wanted & leaf
    if hits:
        score += 55 + 25 * bool(leaf_hits)
        reasons.append("意图分类匹配：" + ", ".join(sorted(hits)))
    for keyword in keywords:
        found = [i for i, p in enumerate(parts) if normalized(keyword) == normalized(p) or (i > 0 and matches(p, keyword))]
        if found:
            # An explicitly named project directory outranks generic
            # categories; a partial match on the scan root is not evidence.
            score += 90 if pos in found and normalized(parts[-1]) == normalized(keyword) else (65 if pos in found else 35)
            reasons.append("项目/主题匹配：" + keyword)
    if app and app in apps:
        score += 45
        reasons.append("制作软件匹配：" + app)
    if fallback and fallback in all_labels:
        score += 8 if wanted else 25
        reasons.append("文件格式辅助匹配：" + fallback)
    if normalized(parts[-1]) in {normalized(p) for p in GENERIC} and not hits:
        score -= 10
    # Do not suggest arbitrary descendants of a matching ancestor for
    # generic format hints. Explicit purpose, project or application wins.
    if score < 30:
        return None
    destination = folder / filename
    try:
        exists = os.path.lexists(destination)
    except OSError:
        exists = None
    return (score - (12 if exists else 0), len(parts), {
        "directory": str(folder), "destination": str(destination),
        "categories": sorted(all_labels), "score": score - (12 if exists else 0),
        "reasons": reasons, "destination_exists": exists,
    })

def scan(roots, wanted, fallback, keywords, app, filename, limit):
    visited, skipped = 0, 0
    counts = Counter()
    candidates = []
    seen = set()
    for root in roots:
        try:
            root = root.resolve(strict=True)
            if not root.is_dir():
                skipped += 1
                continue
        except OSError:
            skipped += 1
            continue
        stack = [root]
        while stack:
            folder = stack.pop()
            key = os.path.normcase(str(folder))
            if key in seen:
                continue
            seen.add(key)
            visited += 1
            categories = classify(folder.name)
            if categories:
                counts.update(categories)
            else:
                counts["unclassified"] += 1
            candidate = rank(folder, root, wanted, fallback, keywords, app, filename)
            if candidate:
                candidates.append(candidate)
            try:
                with os.scandir(folder) as entries:
                    for entry in entries:
                        if entry.name.startswith(".") or entry.name.casefold() in SKIP or re.match(r"^blender[-_ ]\d", entry.name.casefold()):
                            skipped += 1
                            continue
                        try:
                            if not entry.is_dir(follow_symlinks=False):
                                continue
                            flags = getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
                            if flags & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                                skipped += 1
                                continue
                            stack.append(Path(entry.path))
                        except OSError:
                            skipped += 1
            except OSError:
                skipped += 1
    candidates.sort(key=lambda row: (-row[0], row[1], row[2]["directory"].casefold()))
    return {
        "read_only": True, "scanned_directories": visited, "skipped_entries": skipped,
        "directory_categories": dict(sorted(counts.items())),
        "intent_categories": sorted(wanted), "format_hint": fallback,
        "candidates": [row[2] for row in candidates[:limit]],
        "requires_user_confirmation": True,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True, help="Final filename, not a path")
    parser.add_argument("--intent", required=True, help="Actual purpose of this file")
    parser.add_argument("--keyword", action="append", default=[], help="Exact project, subject or topic; repeatable")
    parser.add_argument("--kind", action="append", choices=sorted(CATEGORIES), default=[])
    parser.add_argument("--app", choices=APPS)
    parser.add_argument("--root", type=Path, action="append", help="Scan roots; Windows defaults to fixed drives")
    parser.add_argument("--limit", type=int, default=8, choices=range(1, 21), metavar="1-20")
    args = parser.parse_args()
    if not filename_valid(args.file):
        parser.error("--file must be a valid plain filename, without a directory")
    if not args.intent.strip():
        parser.error("--intent must describe the actual purpose")
    if not args.root and os.name != "nt":
        parser.error("Specify at least one --root on non-Windows systems")
    roots = args.root or [Path(f"{letter}:\\") for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if ctypes.windll.kernel32.GetDriveTypeW(f"{letter}:\\") == 3]
    wanted = set(args.kind) or classify(args.intent)
    ext = Path(args.file).suffix.lower()
    app = args.app or APP_FORMATS.get(ext)
    result = scan(roots, wanted, EXT_HINTS.get(ext), [k.strip() for k in args.keyword if k.strip()], app, args.file, args.limit)
    if not wanted and not args.keyword and not app:
        result["notice"] = "Intent not classified; provide a project keyword or explicit --kind. No format-only recommendation is authoritative."
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
