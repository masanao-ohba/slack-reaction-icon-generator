"""色・フォント・背景のパターン定義"""

FONT_PATTERNS = {
    "maru_gothic_bold": {
        "label": "丸ゴシック (太字加工)",
        "path": "/System/Library/Fonts/ヒラギノ丸ゴ ProN W4.ttc",
        "stroke": 0.05,
    },
    "gothic_w8": {
        "label": "角ゴシック W8 (極太)",
        "path": "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc",
        "stroke": 0.0,
    },
    "gothic_w6": {
        "label": "角ゴシック W6 (太)",
        "path": "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "stroke": 0.0,
    },
    "maru_gothic": {
        "label": "丸ゴシック ProN W4",
        "path": "/System/Library/Fonts/ヒラギノ丸ゴ ProN W4.ttc",
        "stroke": 0.0,
    },
}

COLOR_PATTERNS = {
    "white_on_red": {
        "label": "白文字 / 赤背景",
        "text": "#FFFFFF",
        "bg": "#DC3545",
    },
    "white_on_blue": {
        "label": "白文字 / 青背景",
        "text": "#FFFFFF",
        "bg": "#0D6EFD",
    },
    "white_on_green": {
        "label": "白文字 / 緑背景",
        "text": "#FFFFFF",
        "bg": "#198754",
    },
    "black_on_yellow": {
        "label": "黒文字 / 黄背景",
        "text": "#333333",
        "bg": "#FFC107",
    },
}

# デフォルト設定
DEFAULTS = {
    "font": "maru_gothic_bold",
    "color": "white_on_blue",
    "size": 128,
}
