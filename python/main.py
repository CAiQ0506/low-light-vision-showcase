"""低照度图像增强、显著性检测、前景分割与图像合成。"""

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np


def read_image(path):
    """使用 imdecode 支持 Windows 中文路径。"""
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f'无法读取图像：{path}')
    return image


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(path.suffix, image)
    if not ok:
        raise ValueError(f'无法编码图像：{path}')
    encoded.tofile(path)


def enhance_image(image):
    """以高分位亮度估计曝光增益，再进行 Gamma 校正和保边降噪。"""
    high = float(np.percentile(image.max(axis=2), 99.7))
    gain = float(np.clip(235.0 / max(high, 1.0), 1.0, 12.0))
    normalized = np.clip(image.astype(np.float32) * gain / 255.0, 0, 1)
    corrected = np.power(normalized, 0.88)
    enhanced = np.rint(corrected * 255).astype(np.uint8)
    enhanced = cv2.bilateralFilter(enhanced, 9, 25, 7)
    return enhanced, gain


def detect_saliency(image, return_diagnostics=False):
    """Lab 边界背景颜色模型 + 中心先验，生成连续的显著性图。"""
    h, w = image.shape[:2]
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab = cv2.GaussianBlur(lab, (7, 7), 0)
    border_width = max(2, round(min(h, w) * 0.04))
    samples = np.concatenate([
        lab[:border_width].reshape(-1, 3), lab[-border_width:].reshape(-1, 3),
        lab[:, :border_width].reshape(-1, 3), lab[:, -border_width:].reshape(-1, 3),
    ])[::5].copy()
    cv2.setRNGSeed(42)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.1)
    _, _, centers = cv2.kmeans(samples, 5, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    # 近似背景色的像素得分较小。Lab 中适度提高色度分量权重。
    weights = np.array([1.0, 1.45, 1.45], dtype=np.float32)
    distances = np.full((h, w), np.inf, dtype=np.float32)
    for center in centers:
        delta = (lab - center) * weights
        distances = np.minimum(distances, np.sqrt(np.sum(delta * delta, axis=2)))
    scale = max(float(np.percentile(distances, 99)), 1.0)
    contrast = np.clip(distances / scale, 0, 1)
    y, x = np.mgrid[:h, :w].astype(np.float32)
    center_prior = np.exp(-0.5 * (((x - w * 0.5) / (w * 0.43)) ** 2 +
                                  ((y - h * 0.53) / (h * 0.48)) ** 2))
    saliency = contrast * (0.55 + 0.45 * center_prior)
    saliency = cv2.GaussianBlur(saliency, (9, 9), 0)
    saliency = np.clip(saliency / max(float(np.percentile(saliency, 99)), 0.001), 0, 1)
    saliency = saliency.astype(np.float32)
    if return_diagnostics:
        return saliency, {'contrast': contrast, 'center_prior': center_prior,
                          'centers_lab': centers, 'border_width': border_width}
    return saliency


def largest_component(mask):
    """保留最大连通区域，删除独立背景噪声。"""
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if count < 2:
        raise ValueError('未检测到有效前景，请检查输入图像。')
    label = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return np.where(labels == label, 255, 0).astype(np.uint8)


def segment_foreground(image, saliency, return_diagnostics=False):
    """四类显著性种子驱动 GrabCut，再进行连通域与轮廓修复。"""
    h, w = image.shape[:2]
    mask = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    mask[saliency >= 0.21] = cv2.GC_PR_FGD
    mask[saliency >= 0.65] = cv2.GC_FGD
    mask[saliency < 0.065] = cv2.GC_BGD
    border = max(2, round(min(h, w) * 0.025))
    mask[:border] = mask[-border:] = cv2.GC_BGD
    mask[:, :border] = mask[:, -border:] = cv2.GC_BGD
    initial = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    seeds = mask.copy() if return_diagnostics else None

    bg_model = np.zeros((1, 65), dtype=np.float64)
    fg_model = np.zeros((1, 65), dtype=np.float64)
    cv2.grabCut(image, mask, None, bg_model, fg_model, 5, cv2.GC_INIT_WITH_MASK)
    binary = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    raw = binary.copy() if return_diagnostics else None
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    closed = binary.copy() if return_diagnostics else None
    binary = largest_component(binary)
    connected = binary.copy() if return_diagnostics else None
    # 填充前景内部的封闭空洞，并保留外轮廓。
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(binary, contours, -1, 255, cv2.FILLED)
    inner = cv2.erode(binary, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    alpha = cv2.GaussianBlur(inner, (7, 7), 1.1)
    if return_diagnostics:
        return initial, binary, alpha, {'seeds': seeds, 'raw': raw, 'closed': closed, 'connected': connected}
    return initial, binary, alpha


def make_background(width, height):
    """创建一张可复现的独立背景图。"""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    light = np.exp(-(((x - width * 0.47) / (width * 0.65)) ** 2 +
                     ((y - height * 0.28) / (height * 0.70)) ** 2))
    # BGR，从深青灰到浅青白，底部平滑过渡为地面。
    far = np.array([115, 117, 83], dtype=np.float32)
    near = np.array([224, 236, 221], dtype=np.float32)
    canvas = far + light[..., None] * (near - far)
    floor = np.clip((y / height - 0.70) / 0.30, 0, 1)[..., None]
    canvas = canvas * (1 - floor * 0.28) + np.array([156, 173, 155]) * floor * 0.28
    return np.rint(canvas).astype(np.uint8)


def crop_cutout(image, binary, alpha):
    x, y, w, h = cv2.boundingRect(binary)
    pad = 3
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(image.shape[1], x + w + pad), min(image.shape[0], y + h + pad)
    cutout = np.dstack([image[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
    return cutout, (x0, y0, x1 - x0, y1 - y0)


def resize_cutout(cutout, scale):
    """预乘 Alpha 后缩放，避免透明像素的颜色污染边缘。"""
    if abs(scale - 1) < 1e-6:
        return cutout.copy()
    h, w = cutout.shape[:2]
    size = (max(1, round(w * scale)), max(1, round(h * scale)))
    alpha = cutout[..., 3:4].astype(np.float32) / 255
    premult = np.concatenate([cutout[..., :3].astype(np.float32) * alpha, alpha], axis=2)
    sampled = cv2.resize(premult, size, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    new_alpha = sampled[..., 3:4]
    rgb = np.divide(sampled[..., :3], new_alpha, out=np.zeros_like(sampled[..., :3]), where=new_alpha > 1e-6)
    return np.rint(np.clip(np.concatenate([rgb, new_alpha * 255], axis=2), 0, 255)).astype(np.uint8)


def paste_alpha(background, foreground, x, y):
    """在指定坐标进行逐像素 Alpha 合成。"""
    h, w = foreground.shape[:2]
    roi = background[y:y + h, x:x + w]
    if roi.shape[:2] != (h, w):
        raise ValueError('前景超出背景画布范围。')
    alpha = foreground[..., 3:4].astype(np.float32) / 255
    result = foreground[..., :3] * alpha + roi * (1 - alpha)
    roi[:] = np.rint(result).astype(np.uint8)


def compose(background, cutout, small_scale):
    """在任意尺寸画布中并排放置原尺寸前景和它的等比缩小版本。"""
    bh, bw = background.shape[:2]
    ch, cw = cutout.shape[:2]
    if min(bh, bw) < 32:
        raise ValueError('背景尺寸至少需为 32 × 32 像素。')
    gap = max(2, round(bw * 0.065))
    margin = max(1, round(min(bw, bh) * 0.07))
    fit = min(1.0, (bw - gap - 2 * margin) / (cw * (1 + small_scale)), (bh - 2 * margin) / ch)
    large = resize_cutout(cutout, fit)
    small = resize_cutout(cutout, fit * small_scale)
    lh, lw = large.shape[:2]
    sh, sw = small.shape[:2]
    x1 = (bw - lw - sw - gap) // 2
    x2 = x1 + lw + gap
    baseline = bh - margin
    y1, y2 = baseline - lh, baseline - sh
    result = background.copy()
    paste_alpha(result, large, x1, y1)
    paste_alpha(result, small, x2, y2)
    return result, small, {'large_scale': fit, 'small_scale_relative': small_scale,
                           'large_xywh': [x1, y1, lw, lh], 'small_xywh': [x2, y2, sw, sh]}


def stats(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return {'mean': float(gray.mean()), 'std': float(gray.std()),
            'min': int(gray.min()), 'max': int(gray.max()),
            'p01': float(np.percentile(gray, 1)), 'p99': float(np.percentile(gray, 99))}


def draw_histograms(original, enhanced):
    """用 OpenCV 绘制两条按峰值归一化的灰度直方图。"""
    plot = np.full((400, 900, 3), 255, dtype=np.uint8)
    left, top, width, height = 85, 65, 765, 265
    for val in (0, 0.25, 0.5, 0.75, 1):
        y = round(top + height * (1 - val))
        cv2.line(plot, (left, y), (left + width, y), (225, 225, 225), 1)
        cv2.putText(plot, f'{val:.2f}', (15, y + 5), cv2.FONT_HERSHEY_SIMPLEX, .5, (80, 80, 80), 1, cv2.LINE_AA)
    for image, color, label, pos in ((original, (90, 95, 230), 'Original', 570), (enhanced, (180, 135, 30), 'Enhanced', 710)):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel()
        hist /= max(hist.max(), 1)
        points = np.column_stack([np.rint(left + np.arange(256) * width / 255), np.rint(top + height * (1 - hist))]).astype(np.int32)
        cv2.polylines(plot, [points], False, color, 2, cv2.LINE_AA)
        cv2.line(plot, (pos, 32), (pos + 26, 32), color, 3, cv2.LINE_AA)
        cv2.putText(plot, label, (pos + 32, 38), cv2.FONT_HERSHEY_SIMPLEX, .5, color, 1, cv2.LINE_AA)
    cv2.line(plot, (left, top), (left, top + height), (60, 60, 60), 1)
    cv2.line(plot, (left, top + height), (left + width, top + height), (60, 60, 60), 1)
    for value in [0, 64, 128, 192, 255]:
        x = round(left + value * width / 255)
        cv2.putText(plot, str(value), (x - 12, top + height + 24), cv2.FONT_HERSHEY_SIMPLEX, .5, (60, 60, 60), 1, cv2.LINE_AA)
    cv2.putText(plot, 'Gray level', (390, 390), cv2.FONT_HERSHEY_SIMPLEX, .55, (60, 60, 60), 1, cv2.LINE_AA)
    return plot


def run(input_path, background_path, output_dir, small_scale):
    start = time.perf_counter()
    cv2.setRNGSeed(42)
    original = read_image(input_path)
    enhanced, gain = enhance_image(original)
    saliency = detect_saliency(enhanced)
    initial, binary, alpha = segment_foreground(enhanced, saliency)
    cutout, bbox = crop_cutout(enhanced, binary, alpha)
    background = read_image(background_path) if background_path else make_background(1700, 1260)
    result, small, placement = compose(background, cutout, small_scale)

    saliency_u8 = np.rint(saliency * 255).astype(np.uint8)
    overlay = enhanced.copy()
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(overlay, contours, -1, (55, 240, 105), 3)
    extracted_black = np.rint(enhanced.astype(np.float32) * (alpha[..., None] / 255)).astype(np.uint8)
    images = {
        '01_original.png': original, '02_enhanced.png': enhanced,
        '03_saliency.png': saliency_u8, '04_saliency_heatmap.png': cv2.applyColorMap(saliency_u8, cv2.COLORMAP_VIRIDIS),
        '05_initial_mask.png': initial, '06_binary_mask.png': binary,
        '07_contour_overlay.png': overlay, '08_alpha_mask.png': alpha,
        '09_extracted_foreground.png': extracted_black, '10_cutout_rgba.png': cutout,
        '11_small_rgba.png': small, '12_background.png': background, '13_final_composite.png': result,
        '14_histogram.png': draw_histograms(original, enhanced),
    }
    output_dir = Path(output_dir)
    for name, image in images.items():
        save_image(output_dir / name, image)
    metrics = {'input_wh': [original.shape[1], original.shape[0]], 'gamma': 0.88,
               'exposure_gain': gain, 'original_gray': stats(original), 'enhanced_gray': stats(enhanced),
               'foreground_pixels': int(np.count_nonzero(binary)), 'foreground_ratio': float(np.mean(binary > 0)),
               'cutout_xywh': list(bbox), 'background_wh': [background.shape[1], background.shape[0]],
               'placement': placement, 'runtime_seconds': time.perf_counter() - start}
    (output_dir / 'metrics.json').write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parent
    parser.add_argument('--input', type=Path, default=root / 'test_image.png', help='待增强输入图像')
    parser.add_argument('--background', type=Path, default=None, help='自定义背景图，省略时生成实验背景')
    parser.add_argument('--output', type=Path, default=root / 'results', help='结果输出目录')
    parser.add_argument('--scale', type=float, default=0.52, help='缩小版相对主物体的缩放比例')
    args = parser.parse_args()
    if not 0.1 <= args.scale < 1:
        parser.error('--scale 必须在 [0.1, 1) 内')
    run(args.input, args.background, args.output, args.scale)


if __name__ == '__main__':
    main()
