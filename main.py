"""Slackリアクションアイコン生成CLI

使用例:
  # 対話モード（引数なし）
  uv run python main.py

  # 引数指定（未指定項目はデフォルト値）
  uv run python main.py "承知/しました" syouchi
  uv run python main.py "了解" ryoukai --font gothic_w8 --color white_on_red
  uv run python main.py "LGTM" lgtm --bg "#198754" --fg "#FFFFFF"
"""

import argparse
import os
import sys

from generator import generate_icon
from patterns import COLOR_PATTERNS, DEFAULTS, FONT_PATTERNS


def select_option(label, options, default_key):
    """ユーザーに選択肢を表示し、キーを返す。"""
    keys = list(options.keys())
    print(f"\n{'=' * 40}")
    print(f" {label}")
    print(f"{'=' * 40}")
    for i, key in enumerate(keys):
        marker = " *" if key == default_key else ""
        print(f"  [{i + 1}] {options[key]['label']}{marker}")
    print(f"  (デフォルト: {options[default_key]['label']})")

    while True:
        choice = input("選択 (番号 / Enter=デフォルト): ").strip()
        if choice == "":
            return default_key
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(keys):
                return keys[idx]
        except ValueError:
            pass
        print("無効な入力です。もう一度入力してください。")


def list_options():
    """利用可能なフォント・配色パターンを表示する。"""
    print("\nフォント:")
    for key, v in FONT_PATTERNS.items():
        default = " (デフォルト)" if key == DEFAULTS["font"] else ""
        print(f"  {key:20s} {v['label']}{default}")
    print("\n配色:")
    for key, v in COLOR_PATTERNS.items():
        default = " (デフォルト)" if key == DEFAULTS["color"] else ""
        print(f"  {key:20s} {v['label']}  文字{v['text']} 背景{v['bg']}{default}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Slackリアクションアイコン生成",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "text", nargs="?", default=None,
        help='表示テキスト（改行は / で区切る。例: "承知/しました"）',
    )
    parser.add_argument(
        "filename", nargs="?", default=None,
        help="出力ファイル名（拡張子なし、ローマ字）",
    )
    parser.add_argument(
        "--font", default=None, choices=list(FONT_PATTERNS.keys()),
        help=f"フォント (デフォルト: {DEFAULTS['font']})",
    )
    parser.add_argument(
        "--color", default=None, choices=list(COLOR_PATTERNS.keys()),
        help=f"配色プリセット (デフォルト: {DEFAULTS['color']})",
    )
    parser.add_argument(
        "--fg", default=None,
        help='文字色 (例: "#FFFFFF")。--colorより優先',
    )
    parser.add_argument(
        "--bg", default=None,
        help='背景色 (例: "#0D6EFD")。--colorより優先',
    )
    parser.add_argument(
        "--size", type=int, default=DEFAULTS["size"],
        help=f"画像サイズpx (デフォルト: {DEFAULTS['size']})",
    )
    parser.add_argument(
        "--list", action="store_true", dest="list_options",
        help="利用可能なフォント・配色の一覧を表示",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.list_options:
        list_options()
        sys.exit(0)

    # テキスト: 引数 or 対話入力
    if args.text:
        lines = [s.strip() for s in args.text.split("/")]
    else:
        text_input = input("テキスト (改行は / で区切る): ").strip()
        if not text_input:
            print("テキストが空です。終了します。")
            sys.exit(1)
        lines = [s.strip() for s in text_input.split("/")]

    # ファイル名: 引数 or 対話入力
    if args.filename:
        filename = args.filename
    else:
        filename = input("ファイル名 (拡張子なし、ローマ字): ").strip()
        if not filename:
            print("ファイル名が空です。終了します。")
            sys.exit(1)

    # フォント: 引数 or 対話選択
    if args.font:
        font_key = args.font
    elif args.text:
        font_key = DEFAULTS["font"]
    else:
        font_key = select_option("フォント選択", FONT_PATTERNS, DEFAULTS["font"])

    # 配色: --fg/--bg > --color > 対話選択
    if args.fg or args.bg:
        base = COLOR_PATTERNS[DEFAULTS["color"]]
        color_key = "_custom"
        COLOR_PATTERNS["_custom"] = {
            "label": "カスタム",
            "text": args.fg or base["text"],
            "bg": args.bg or base["bg"],
        }
    elif args.color:
        color_key = args.color
    elif args.text:
        color_key = DEFAULTS["color"]
    else:
        color_key = select_option("配色選択", COLOR_PATTERNS, DEFAULTS["color"])

    # 出力
    out_dir = "output"
    os.makedirs(out_dir, exist_ok=True)
    output_path = os.path.join(out_dir, f"{filename}.png")

    result = generate_icon(
        lines=lines,
        font_key=font_key,
        color_key=color_key,
        size=args.size,
        output_path=output_path,
    )
    print(f"生成完了: {result}")


if __name__ == "__main__":
    main()
