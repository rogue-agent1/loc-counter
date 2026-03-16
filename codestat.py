#!/usr/bin/env python3
"""codestat - Count lines of code by language with stats. Zero deps."""
import os, sys, re

LANG_MAP = {
    ".py":"Python",".js":"JavaScript",".ts":"TypeScript",".jsx":"JSX",".tsx":"TSX",
    ".go":"Go",".rs":"Rust",".rb":"Ruby",".java":"Java",".kt":"Kotlin",
    ".c":"C",".h":"C Header",".cpp":"C++",".hpp":"C++ Header",
    ".cs":"C#",".swift":"Swift",".php":"PHP",".pl":"Perl",
    ".sh":"Shell",".bash":"Bash",".zsh":"Zsh",".fish":"Fish",
    ".sql":"SQL",".r":"R",".lua":"Lua",".vim":"Vim",
    ".html":"HTML",".css":"CSS",".scss":"SCSS",".less":"LESS",
    ".json":"JSON",".yaml":"YAML",".yml":"YAML",".toml":"TOML",".xml":"XML",
    ".md":"Markdown",".txt":"Text",".rst":"reStructuredText",
    ".dockerfile":"Dockerfile",".tf":"Terraform",".hcl":"HCL",
    ".ex":"Elixir",".exs":"Elixir",".erl":"Erlang",".hs":"Haskell",
    ".ml":"OCaml",".clj":"Clojure",".scala":"Scala",".dart":"Dart",
    ".zig":"Zig",".nim":"Nim",".v":"V",".cr":"Crystal",
}

COMMENT_STYLES = {
    "Python": ("#",), "Shell": ("#",), "Ruby": ("#",), "Perl": ("#",),
    "JavaScript": ("//",), "TypeScript": ("//",), "Go": ("//",), "Rust": ("//",),
    "Java": ("//",), "C": ("//",), "C++": ("//",), "C#": ("//",), "Swift": ("//",),
    "Kotlin": ("//",), "Dart": ("//",), "Scala": ("//",),
}

SKIP_DIRS = {".git","node_modules","__pycache__",".venv","venv","dist","build",
             ".eggs",".tox",".mypy_cache",".pytest_cache","vendor","target",".next"}

def count_file(path):
    try:
        with open(path, "r", errors="replace") as f:
            lines = f.readlines()
    except: return 0, 0, 0
    
    total = len(lines)
    blank = sum(1 for l in lines if not l.strip())
    code = total - blank
    return total, code, blank

def scan(root, max_depth=10):
    stats = {}  # lang -> {files, total, code, blank}
    
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.replace(root, "").count(os.sep)
        if depth >= max_depth: dirnames.clear(); continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        
        for f in filenames:
            _, ext = os.path.splitext(f)
            ext = ext.lower()
            
            # Special cases
            if f == "Dockerfile": lang = "Dockerfile"
            elif f == "Makefile": lang = "Makefile"
            elif ext in LANG_MAP: lang = LANG_MAP[ext]
            else: continue
            
            path = os.path.join(dirpath, f)
            total, code, blank = count_file(path)
            
            if lang not in stats:
                stats[lang] = {"files": 0, "total": 0, "code": 0, "blank": 0}
            stats[lang]["files"] += 1
            stats[lang]["total"] += total
            stats[lang]["code"] += code
            stats[lang]["blank"] += blank
    
    return stats

def cmd_count(args):
    root = args[0] if args and not args[0].startswith("-") else "."
    root = os.path.abspath(root)
    
    stats = scan(root)
    if not stats: print("No source files found."); return
    
    # Sort by code lines
    sorted_langs = sorted(stats.items(), key=lambda x: -x[1]["code"])
    
    total_files = sum(s["files"] for _, s in sorted_langs)
    total_code = sum(s["code"] for _, s in sorted_langs)
    total_blank = sum(s["blank"] for _, s in sorted_langs)
    total_lines = sum(s["total"] for _, s in sorted_langs)
    
    # Header
    print(f"📊 {os.path.basename(root)}\n")
    print(f"{'Language':<18s} {'Files':>6s} {'Code':>8s} {'Blank':>7s} {'Total':>8s}  {'%':>5s}")
    print("-" * 60)
    
    for lang, s in sorted_langs:
        pct = s["code"] / total_code * 100 if total_code else 0
        bar = "█" * int(pct / 3)
        print(f"{lang:<18s} {s['files']:>6d} {s['code']:>8,d} {s['blank']:>7,d} {s['total']:>8,d}  {pct:>4.1f}% {bar}")
    
    print("-" * 60)
    print(f"{'Total':<18s} {total_files:>6d} {total_code:>8,d} {total_blank:>7,d} {total_lines:>8,d}")

CMDS = {"count": cmd_count, "c": cmd_count}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("codestat - Lines of code counter")
        print("Usage: codestat [directory]")
        sys.exit(0)
    cmd = args[0]
    if cmd in CMDS: CMDS[cmd](args[1:])
    else: cmd_count(args)
