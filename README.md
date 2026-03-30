# Slack Reaction Icon Generator

[![GitHub stars](https://img.shields.io/github/stars/masanao-ohba/slack-reaction-icon-generator)](https://github.com/masanao-ohba/slack-reaction-icon-generator/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/masanao-ohba/slack-reaction-icon-generator)](https://github.com/masanao-ohba/slack-reaction-icon-generator/network/members)
[![GitHub issues](https://img.shields.io/github/issues/masanao-ohba/slack-reaction-icon-generator)](https://github.com/masanao-ohba/slack-reaction-icon-generator/issues)
[![GitHub license](https://img.shields.io/github/license/masanao-ohba/slack-reaction-icon-generator)](https://github.com/masanao-ohba/slack-reaction-icon-generator/blob/main/LICENSE)

Slackリアクションアイコン（カスタム絵文字）を生成するツール。
文字列を指定するだけで、Slackのライトモード・ダークモードどちらでも視認性の良い128x128pxの画像を生成します。

## 動作環境

> **Note:** 現在macOS専用です。デフォルトのフォントプリセットはmacOSのシステムフォント（ヒラギノ角ゴシック、ヒラギノ丸ゴシック）を使用しています。
> 他のOSで使用する場合は `patterns.py` のフォントパスを環境に合わせて変更してください。

- macOS
- Python 3.8+
- [mise](https://mise.jdx.dev/) + [uv](https://docs.astral.sh/uv/)

## セットアップ

```bash
# mise + uv が必要
uv sync
```

## 使い方

### 引数指定（ワンショット生成）

```bash
# テキストとファイル名を指定（他はデフォルト値）
uv run python main.py "承知/しました" syouchi

# フォント・配色プリセットを指定
uv run python main.py "了解" ryoukai --font gothic_w8 --color white_on_red

# 文字色・背景色を直接指定
uv run python main.py "LGTM" lgtm --fg "#FFFFFF" --bg "#198754"
```

- テキストの改行は `/` で区切る（例: `"承知/しました"` → 2行表示）
- ファイル名はSlackでの呼び出し名（ローマ字、コロンなし）
- 未指定の項目はデフォルト値が使われる

### 対話モード

```bash
uv run python main.py
```

引数なしで実行すると、テキスト・ファイル名・フォント・配色を順番に選択できます。

### オプション一覧

| オプション | 説明 | 例 |
|-----------|------|-----|
| `--font` | フォントプリセット | `--font gothic_w8` |
| `--color` | 配色プリセット | `--color white_on_red` |
| `--fg` | 文字色（`--color`より優先） | `--fg "#333333"` |
| `--bg` | 背景色（`--color`より優先） | `--bg "#FFC107"` |
| `--size` | 画像サイズpx（デフォルト: 128） | `--size 256` |
| `--list` | フォント・配色プリセット一覧を表示 | |

### 利用可能なプリセット

```bash
uv run python main.py --list
```

**フォント:**
| キー | 説明 |
|------|------|
| `maru_gothic_bold` | 丸ゴシック（太字加工）**デフォルト** |
| `gothic_w8` | 角ゴシック W8（極太） |
| `gothic_w6` | 角ゴシック W6（太） |
| `maru_gothic` | 丸ゴシック ProN W4 |

**配色:**
| キー | 文字色 | 背景色 |
|------|--------|--------|
| `white_on_blue` | #FFFFFF | #0D6EFD **デフォルト** |
| `white_on_red` | #FFFFFF | #DC3545 |
| `white_on_green` | #FFFFFF | #198754 |
| `black_on_yellow` | #333333 | #FFC107 |

## 出力

生成画像は `output/` ディレクトリに保存されます。

```
output/
  syouchi.png     → :syouchi: で使用
  ryoukai.png     → :ryoukai: で使用
```
