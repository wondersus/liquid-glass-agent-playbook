"""只读定位 macOS 界面候选。每个文件只报各规则首处，每条规则最多展示 3 个文件。"""

import argparse
import json
import os
from pathlib import Path
import re
import stat

MAX_ENTRIES, MAX_FILES = 30000, 2000
MAX_SIZE, MAX_BYTES = 1024 * 1024, 32 * 1024 * 1024
MAX_HITS = 3
EXCLUDE = {
    "build", "dist", "out", "target", "deriveddata", "products", "archives",
    "node_modules", "vendor", "pods", "carthage", "checkouts", "dependencies",
    "thirdparty", "third_party", "third-party", "venv", "xcuserdata", "__pycache__",
}
SOURCE = {".swift", ".m", ".mm", ".h", ".xib", ".storyboard"}
CONFIG = {".pbxproj", ".xcconfig", ".plist", ".csproj"}
MANIFEST = {
    "package.json", "pubspec.yaml", "cargo.toml", "tauri.conf.json", "cmakelists.txt",
    "project.yml", "project.yaml", "project.swift", "package.swift",
}

UI = {
    "swiftui": r"\bSwiftUI\b|\bbody\s*:\s*some\s+View\b",
    "appkit": r"\b(?:AppKit|Cocoa|NSApplication|NSWindow|NSView|NSViewController|NSPanel)\b",
    "hosting": r"\bNS(?:Hosting(?:View|Controller)|View(?:Controller)?Representable|ApplicationDelegateAdaptor)\b",
    "window": (r"\b(?:WindowGroup|Window|DocumentGroup|MenuBarExtra|NSWindow(?:Controller)?|"
               r"NSPanel|applicationDidFinishLaunching)\b|<window\b"),
    "toolbar": (r"\b(?:NSToolbar(?:Item(?:Group)?|Delegate)?|ToolbarItem(?:Group)?|ToolbarSpacer|"
                r"sharedBackgroundVisibility)\b|\.toolbar\b|<toolbar\b"),
    "navigation": r"\b(?:NavigationSplitView|NavigationStack|NSSplitView(?:Controller|Item)?|HSplitView|VSplitView)\b|\.inspector\b",
    "button_style": (r"\.(?:buttonStyle|buttonBorderShape|menuStyle|[A-Za-z_]\w*(?:Button|Menu)Style)\s*\(|"
                     r"\b(?:PrimitiveButtonStyle|ButtonStyle|NSButtonCell)\b|\.bezelStyle\s*=(?!=)"),
    "value_menu": (r"\b(?:NSPopUpButton(?:Cell)?|NSComboBox(?:Cell)?|MenuPickerStyle)\b|"
                   r"\.pickerStyle\s*\(\s*\.menu\b|<popUpButton(?:Cell)?\b"),
    "hit_area": (r"\.(?:contentShape|allowsHitTesting)\s*\(|\bfunc\s+hitTest\s*\(|"
                 r"\bhitTest\s*:\s*\(|\baccessibilityFrame\b"),
    "window_capture": (r"\b(?:SCScreenshotManager|SCContentFilter|CGWindowListCreateImage|"
                       r"bitmapImageRepForCachingDisplay|cacheDisplay)\b"),
    "segmented": (r"\b(?:NSSegmented(?:Control|Cell)|(?:Segmented|Tabs)PickerStyle)\b|"
                  r"\.pickerStyle\s*\(\s*\.(?:segmented|tabs)\b|<segmented(?:Control(?:Cell)?|Cell)\b"),
    "pointer_tracking": (r"\b(?:DragGesture|NSPanGestureRecognizer|NSTrackingArea)\b|"
                         r"\.(?:highPriorityGesture|simultaneousGesture)\s*\(|"
                         r"\b(?:mouseDown|mouseDragged|mouseUp|trackMouse)\s*(?:\(\s*with\b|:\s*\()|"
                         r"\.(?:leftMouseDragged|eventTracking)\b"),
    "drop_destination": (r"\b(?:NSDraggingDestination|registerForDraggedTypes|draggingEntered|draggingUpdated|"
                         r"prepareForDragOperation|performDragOperation|DropDelegate)\b|"
                         r"\.(?:onDrop|dropDestination)\s*\("),
    "layer_animation": (r"\b(?:CABasicAnimation|CASpringAnimation|CAKeyframeAnimation|presentationLayer|"
                        r"needsDisplayForKey)\b|\.presentation\s*\(\s*\)"),
    "window_visibility": (r"\b(?:occlusionState|NSWindowDidChangeOcclusionStateNotification|"
                          r"didChangeOcclusionStateNotification|viewDidChangeBackingProperties|"
                          r"windowDidChangeOcclusionState)\b"),
    "search_input": (r"\bNS(?:SearchField(?:Cell)?|SearchToolbarItem)\b|<searchField(?:Cell)?\b|"
                     r"\.searchable\s*\(|\b(?:[A-Z]\w*)?Search(?:Bar|Field)\s*\(|"
                     r"\bTextField\s*\(\s*(?:\w+\s*)?,\s*text\s*:\s*\$(?:\w+\.)*(?:query|search(?:Query|Text)?)\b"),
    "edges": r"\b(?:safeAreaInset|safeAreaPadding|ignoresSafeArea|backgroundExtensionEffect|scrollEdgeEffectStyle|contentMargins)\b",
    "commands": r"\b(?:CommandGroup|CommandMenu|NSMenuItem|validateMenuItem|validateToolbarItem)\b|\.(?:keyboardShortcut|commands)\b",
    "glass": (r"\b(?:glassEffect(?:ID|Union|Transition)?|GlassEffectContainer|"
              r"NSGlassEffect(?:Container)?View|glassProminent|GlassButtonStyle)\b|"
              r"\.buttonStyle\s*\(\s*\.glass\b"),
    "background": (r"\.(?:background|fill|listRowBackground)\s*\(\s*(?!Color\.clear\b)"
                   r"(?:Color\b|\.(?:black|white|background)\b)|"
                   r"\bbackgroundColor\s*=(?!=)\s*(?!\s|(?:NSColor)?\.clear(?:Color)?\b)\S|"
                   r"\b(?:isOpaque|drawsBackground)\s*=\s*(?:true|YES)\b"),
    "material": r"\b(?:(?:ultraThin|thin|regular|thick|ultraThick|bar)Material|NSVisualEffectView)\b",
    "titlebar": (r"\b(?:titlebarAppearsTransparent|titleVisibility|titlebarSeparatorStyle|"
                 r"fullSizeContentView|hiddenTitleBar|toolbarBackground(?:Visibility)?|toolbarStyle)\b"),
    "blur": (r"\.blur\s*\(|\b(?:CIGaussianBlur|CGSSetWindowBackgroundBlurRadius|"
             r"NSVisualEffectBlendingMode|backdropFilters|setVibrancy)\b|\.state\s*=\s*\.active\b"),
    "accessibility": (r"\b(?:accessibility(?:DisplayShould|Reduce|Differentiate|Contrast|Label|Hidden|"
                      r"Element|Value|Hint|Identifier|DisplayOptions)|colorSchemeContrast|"
                      r"isVoiceOverEnabled|NSAccessibility)\w*"),
    "bridge": r"\b(?:Flutter(?:MacOS|ViewController)|WKWebView|RCTRootView|ReactNative|macCatalyst)\b",
}

BUILD = {
    "deployment_target": (r"\b(?:MACOSX_DEPLOYMENT_TARGET|CMAKE_OSX_DEPLOYMENT_TARGET)\b"
                          r"(?:(?:\s*=\s*|\s+)[\"']?(?P<version>\d+(?:\.\d+)*))?"),
    "swiftpm_macos": r"\.macOS\s*\(\s*(?:\.v|\")(?P<version>\d+(?:[._]\d+)*)",
    "minimum_version": (r"\b(?:LSMinimumSystemVersion|minimumSystemVersion|minimumOSVersion|deploymentTarget)\b"
                        r"(?:</key>\s*<string>|[\"']?\s*[:=]\s*[\"']?)(?P<version>\d+(?:\.\d+)*)?"),
    "cross_platform": r"\b(?:electron(?:-builder)?|react-native(?:-macos)?|flutter|tauri|Microsoft\.Maui|Qt[56]?::Widgets)\b",
}

COMMENTS = re.compile(r'//[^\n]*|/\*.*?(?:\*/|\Z)|<!--.*?(?:-->|\Z)|""".*?(?:"""|\Z)|"(?:[^"\\\n]|\\.)*"', re.S)


def strip_comments(text, source):
    def mask(match):
        token = match[0]
        if not source and token.startswith('"'):
            return token
        return " " + "\n" * token.count("\n")
    return COMMENTS.sub(mask, text)


def candidates(root, report):
    skipped = report["skipped"]
    pending = [root]
    remaining = MAX_ENTRIES
    while pending:
        paths = []
        try:
            with os.scandir(pending.pop()) as entries:
                for entry in entries:
                    if remaining == 0:
                        report["truncated"].append("entries")
                        break
                    remaining -= 1
                    paths.append(Path(entry.path))
        except OSError:
            skipped["unreadable"] += 1
            continue
        for path in sorted(paths):
            try:
                info = path.lstat()
            except OSError:
                skipped["unreadable"] += 1
                continue
            name, ext = path.name.lower(), path.suffix.lower()
            if stat.S_ISLNK(info.st_mode):
                skipped["symlink"] += 1
            elif name.startswith(".") or name in EXCLUDE or ext in {".app", ".framework", ".bundle", ".xcassets"}:
                skipped["excluded"] += 1
            elif stat.S_ISDIR(info.st_mode):
                pending.append(path)
            elif not stat.S_ISREG(info.st_mode) or (ext not in SOURCE | CONFIG and name not in MANIFEST):
                skipped["other"] += 1
            elif info.st_size > MAX_SIZE:
                skipped["large"] += 1
            else:
                yield path, info.st_size
        if not remaining:
            if pending and "entries" not in report["truncated"]:
                report["truncated"].append("entries")
            break


def audit(root):
    report = {
        "schema_version": 1, "candidate_only": True, "scanned_files": 0,
        "skipped": dict.fromkeys(("excluded", "symlink", "other", "large", "binary", "unreadable"), 0),
        "truncated": [], "hits": [],
    }
    hits = {rule: [] for rule in {**UI, **BUILD}}
    budget = MAX_BYTES
    for index, (path, size) in enumerate(candidates(root, report)):
        if index >= MAX_FILES or size > budget:
            report["truncated"].append("files" if index >= MAX_FILES else "bytes")
            break
        try:
            with path.open("rb") as stream:
                raw = stream.read(min(MAX_SIZE, budget) + 1)
            budget -= len(raw)
            if len(raw) > MAX_SIZE or budget < 0:
                report["truncated"].append("bytes")
                break
            if b"\0" in raw or raw.startswith(b"bplist"):
                report["skipped"]["binary"] += 1
                continue
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            report["skipped"]["binary"] += 1
            continue
        except OSError:
            report["skipped"]["unreadable"] += 1
            continue
        report["scanned_files"] += 1
        name, ext = path.name.lower(), path.suffix.lower()
        source = ext in {".swift", ".m", ".mm", ".h"} and name not in MANIFEST
        text = strip_comments(text, source)
        if name in MANIFEST and ext != ".swift":
            text = re.sub(r"(?m)#.*$", "", text)
        rules = BUILD if name in MANIFEST or ext in CONFIG else UI
        for rule, pattern in rules.items():
            match = re.search(pattern, text)
            if not match:
                continue
            if len(hits[rule]) >= MAX_HITS:
                if rule not in report["truncated"]:
                    report["truncated"].append(rule)
                continue
            hit = {"rule": rule, "path": path.relative_to(root).as_posix(),
                   "line": text.count("\n", 0, match.start()) + 1}
            version = match.groupdict().get("version")
            if version:
                hit["version"] = version[:20].replace("_", ".")
            hits[rule].append(hit)
    report["hits"] = [hit for group in hits.values() for hit in group]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", metavar="ROOT", nargs="?", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()
    if args.root.is_symlink() or not args.root.is_dir():
        parser.error("ROOT 必须是可访问的目录，不能是符号链接")
    report = audit(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
        return
    print(f"静态候选，需复核。扫描 {report['scanned_files']} 个文件，各规则每文件首处，最多 {MAX_HITS} 个文件。")
    for hit in report["hits"]:
        path = json.dumps(hit["path"], ensure_ascii=False)[1:-1]
        version = " " + hit["version"] if "version" in hit else ""
        print(f"{hit['rule']:18} {path}:{hit['line']}{version}")
    print("跳过", " ".join(f"{key}={count}" for key, count in report["skipped"].items()))
    if report["truncated"]:
        print("截断", ", ".join(report["truncated"]))


if __name__ == "__main__":
    main()
