# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

Slackリアクションアイコン（カスタム絵文字）を生成するPythonプロジェクト。
文字列ベースのリアクションアイコン画像を、ライトモード・ダークモードどちらでも視認性が変わらないように生成する。

## 環境

- Python 3.13.7（mise管理、実行時は3.8互換）
- パッケージ管理: uv（pyproject.toml）
- 依存: Pillow

## コマンド

```bash
uv sync                  # 依存インストール
uv run python main.py    # 対話モード
uv run python main.py "承知/しました" syouchi                    # 引数指定（デフォルト値）
uv run python main.py "了解" ryoukai --font gothic_w8 --color white_on_red  # プリセット指定
uv run python main.py "LGTM" lgtm --fg "#FFFFFF" --bg "#198754"             # カスタムカラー
uv run python main.py --list  # フォント・配色一覧
```

## アーキテクチャ

| ファイル | 役割 |
|---------|------|
| `main.py` | CLI（argparse）。引数なしで対話モード、引数ありでワンショット生成 |
| `generator.py` | 画像生成エンジン。フォントサイズ・字間・行間・ストロークを自動最適化 |
| `patterns.py` | フォント・配色プリセットとデフォルト値の定義 |
| `output/` | 生成画像の出力先。ファイル名はリアクション呼び出し名（ローマ字、コロンなし） |

## 画像生成の自動最適化ロジック（generator.py）

テキスト内容やフォントが変わっても一定の品質を保つため、以下を動的に調整する:

- **フォントサイズ**: 二分探索で領域に収まる最大値を算出
- **字間**: 行の文字数に応じて段階的に調整（1-2文字=広め、4文字以上=最小限）
- **行間**: 行数に応じて調整（1行=0、2行=広め、3行以上=狭め）
- **ストローク幅**: フォント定義の`stroke`比率に基づくが、ピクセル上限で文字潰れを防止（1行時はさらに制限）

## 開発方針

- テキストベースのアイコンはCLI引数で自動生成する
- キャラクターやGIFアニメーションなど特殊な画像はセッション内で対話的に作成する
- パターン追加時は`patterns.py`の`FONT_PATTERNS`/`COLOR_PATTERNS`に追加する
