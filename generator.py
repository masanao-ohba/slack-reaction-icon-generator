"""Slackリアクションアイコン画像生成

テキスト内容やフォントが変わっても以下を自動で最適化する:
- 文字の境界が分かる（ストローク/太字で視認性確保）
- 四角形内の文字領域最大化（パディング最小、フォントサイズ最大化）
- 文字間・行間を取って見やすさ確保
"""

from typing import List

from PIL import Image, ImageDraw, ImageFont

from patterns import COLOR_PATTERNS, FONT_PATTERNS

# パディング（画像サイズに対する比率）
PADDING_RATIO = 0.03

# 字間スペーシング（フォントサイズに対する比率）
# 行の文字数に応じて動的に調整される
LETTER_SPACING_MAX = 0.25  # 短い行（1-2文字）
LETTER_SPACING_MID = 0.15  # 中程度（3文字）
LETTER_SPACING_MIN = 0.06  # 長い行（4文字以上）

# 行間（フォントサイズに対する比率）
# 行数に応じて動的に調整される
LINE_SPACING_MAP = {
    1: 0.0,
    2: 0.30,
    3: 0.20,
}
LINE_SPACING_DEFAULT = 0.15  # 4行以上

# デフォルトのストローク幅比率（フォント定義で上書き可能）
STROKE_WIDTH_RATIO = 0.06
# ストローク幅の上限（フォントサイズに対する比率）- 文字潰れ防止
STROKE_WIDTH_MAX_RATIO = 0.08
# ストローク幅のピクセル上限 - 大きなフォントサイズでの潰れ防止
STROKE_WIDTH_MAX_PX = 3


def _get_letter_spacing(font_size: int, line_len: int) -> int:
    """行の文字数に応じた字間を返す。"""
    if line_len <= 2:
        ratio = LETTER_SPACING_MAX
    elif line_len == 3:
        ratio = LETTER_SPACING_MID
    elif line_len <= 5:
        ratio = LETTER_SPACING_MIN
    else:
        return 0
    return int(font_size * ratio)


def _get_line_spacing(font_size: int, num_lines: int) -> int:
    """行数に応じた行間を返す。"""
    ratio = LINE_SPACING_MAP.get(num_lines, LINE_SPACING_DEFAULT)
    return int(font_size * ratio)


def _get_stroke_width(font_size: int, stroke_ratio: float, num_lines: int = 2) -> int:
    """フォントサイズに応じたストローク幅を返す（上限あり）。

    フォントサイズが大きい（1文字・1行など）ケースでは
    ピクセル上限で文字潰れを防止する。
    """
    if stroke_ratio <= 0:
        return 0
    capped = min(stroke_ratio, STROKE_WIDTH_MAX_RATIO)
    px = max(1, int(font_size * capped))
    # 1行の場合はフォントサイズが大きくなるためストロークを控えめに
    if num_lines <= 1:
        # 1行: フォントが大きいのでストローク無しでも十分太い
        return min(px, 1)
    return min(px, STROKE_WIDTH_MAX_PX)


def _calc_line_width_with_spacing(draw, line, font, spacing):
    """字間込みの行幅を計算する。"""
    if spacing <= 0 or len(line) <= 1:
        bbox = draw.textbbox((0, 0), line, font=font)
        return bbox[2] - bbox[0]
    total = 0
    for i, ch in enumerate(line):
        bbox = draw.textbbox((0, 0), ch, font=font)
        total += bbox[2] - bbox[0]
        if i < len(line) - 1:
            total += spacing
    return total


def _draw_text_with_spacing(draw, x, y, line, font, fill, spacing, stroke_width=0, stroke_fill=None):
    """字間を空けて1文字ずつ描画する。ベースラインを行全体で統一。"""
    if spacing <= 0 or len(line) <= 1:
        draw.text((x, y), line, fill=fill, font=font,
                  stroke_width=stroke_width, stroke_fill=stroke_fill)
        return
    # 行全体のベースライン（上端オフセット）を統一して使う
    line_bbox = draw.textbbox((0, 0), line, font=font)
    baseline_y = y - line_bbox[1]
    cx = x
    for ch in line:
        bbox = draw.textbbox((0, 0), ch, font=font)
        draw.text((cx - bbox[0], baseline_y), ch, fill=fill, font=font,
                  stroke_width=stroke_width, stroke_fill=stroke_fill)
        cx += (bbox[2] - bbox[0]) + spacing


def generate_icon(
    lines: List[str],
    font_key: str,
    color_key: str,
    size: int = 128,
    output_path: str = "output.png",
) -> str:
    """複数行テキストからSlackリアクションアイコン画像を生成する。

    テキストの行数・文字数に応じて字間・行間・フォントサイズを自動最適化し、
    128px正方形内で最大限の視認性を確保する。
    """
    color = COLOR_PATTERNS[color_key]
    font_info = FONT_PATTERNS[font_key]
    stroke_ratio = font_info.get("stroke", STROKE_WIDTH_RATIO)

    img = Image.new("RGBA", (size, size), color["bg"])
    draw = ImageDraw.Draw(img)

    padding = int(size * PADDING_RATIO)
    available_w = size - padding * 2
    available_h = size - padding * 2

    font_size = _find_optimal_font_size(
        draw, lines, font_info["path"], available_w, available_h,
        stroke_ratio,
    )
    font = ImageFont.truetype(font_info["path"], font_size)
    stroke_width = _get_stroke_width(font_size, stroke_ratio, len(lines))
    line_spacing = _get_line_spacing(font_size, len(lines))

    # 各行の字間・幅を計算
    line_widths = []
    char_spacings = []
    for line in lines:
        sp = _get_letter_spacing(font_size, len(line))
        char_spacings.append(sp)
        w = _calc_line_width_with_spacing(draw, line, font, sp)
        w += stroke_width * 2
        line_widths.append(w)

    line_height = font_size + stroke_width * 2
    total_height = line_height * len(lines) + line_spacing * (len(lines) - 1)

    y_start = (size - total_height) // 2

    for i, line in enumerate(lines):
        x = (size - line_widths[i]) // 2 + stroke_width
        y = y_start + i * (line_height + line_spacing)
        _draw_text_with_spacing(
            draw, x, y, line, font, fill=color["text"],
            spacing=char_spacings[i],
            stroke_width=stroke_width, stroke_fill=color["text"],
        )

    img.save(output_path)
    return output_path


def _find_optimal_font_size(
    draw: ImageDraw.ImageDraw,
    lines: List[str],
    font_path: str,
    max_w: int,
    max_h: int,
    stroke_ratio: float,
) -> int:
    """テキストが領域に収まる最大フォントサイズを二分探索で求める。"""
    lo, hi = 10, max_h
    best = lo

    while lo <= hi:
        mid = (lo + hi) // 2
        font = ImageFont.truetype(font_path, mid)
        stroke_w = _get_stroke_width(mid, stroke_ratio, len(lines))

        fits = True
        for line in lines:
            sp = _get_letter_spacing(mid, len(line))
            w = _calc_line_width_with_spacing(draw, line, font, sp) + stroke_w * 2
            if w > max_w:
                fits = False
                break

        line_h = mid + stroke_w * 2
        line_sp = _get_line_spacing(mid, len(lines))
        total_h = line_h * len(lines) + line_sp * (len(lines) - 1)
        if total_h > max_h:
            fits = False

        if fits:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1

    return best
