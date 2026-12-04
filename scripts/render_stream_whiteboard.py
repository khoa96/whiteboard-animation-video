#!/usr/bin/env python3
"""
SRT 白板动画 - 整合渲染器（mask 编排 + stream 画法）

把一张线稿图 + 同名 annotation.json 渲染成白板手绘动画：
  - 编排沿用 whiteboard-mask-animation：按 sequence/startMs 顺序逐区域揭示，
    每个区域的可作画范围 = 矩形 region 扣除「后续区域 + protectedRegions」，
    未开始的区域因掩码限制不会提前露线（mask 的核心不变量）。
  - 画法换成 whiteboard-stream-animation：每个区域在自己的允许掩码内，
    沿骨架/网格笔迹连续落墨（起笔 ink → 添彩 color），笔尖跟随真实笔迹，
    所有区域共享同一张持久画布，已画完的区域保留在画布上。

与 mask 的矩形擦除揭示不同：这里是「笔尖沿线滑行、边走边落墨」的连贯笔迹。
输出末行打印 OUTPUT=<路径>，便于上层捕获。

用法：
  <ENV_PY> render_stream_whiteboard.py <图片> <标注json> <输出mp4> [手部素材png]
  可选参数见 --help（--ink-path / --color-fill / --pause / --total-ms 等）。
  --total-ms 缺省时用标注里的 sceneDurationMs。
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

# 复用 stream 渲染器的全部构件（同目录）
_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))
import stream_render as sr  # noqa: E402

DEFAULT_HAND = _SCRIPT_DIR.parent / "assets" / "drawing-hand.png"


# ──────────────────────────────────────────────────────────────
# 区域几何：把标注画布坐标缩放到输出尺寸
# ──────────────────────────────────────────────────────────────
def _scaled_rect(region: dict, sx: float, sy: float, out_w: int, out_h: int) -> tuple[int, int, int, int]:
    x0 = int(round(region["x"] * sx))
    y0 = int(round(region["y"] * sy))
    x1 = int(round((region["x"] + region["width"]) * sx))
    y1 = int(round((region["y"] + region["height"]) * sy))
    x0 = max(0, min(out_w, x0))
    x1 = max(0, min(out_w, x1))
    y0 = max(0, min(out_h, y0))
    y1 = max(0, min(out_h, y1))
    return x0, y0, x1, y1


def _frame_progress_indices(n_steps: int, target_frames: int) -> list[int]:
    """把 n_steps 个笔尖位置均匀映射到 target_frames 帧。"""
    if n_steps == 0 or target_frames <= 0:
        return []
    if target_frames == 1:
        return [n_steps - 1]
    return [round(f * (n_steps - 1) / (target_frames - 1)) for f in range(target_frames)]


def _get_elem_start_ms(e: dict) -> float:
    rev = e.get("reveal", {})
    if "startMs" in rev:
        return float(rev["startMs"])
    return float(e.get("startMs", 0))


def _get_elem_duration_ms(e: dict) -> float:
    rev = e.get("reveal", {})
    if "durationMs" in rev:
        return float(rev["durationMs"])
    if "endMs" in rev and "startMs" in rev:
        return float(rev["endMs"] - rev["startMs"])
    if "durationMs" in e:
        return float(e["durationMs"])
    if "endMs" in e and "startMs" in e:
        return float(e["endMs"] - e["startMs"])
    return 1000.0


def _is_container_elem(el: dict) -> bool:
    el_type = (el.get("elementType") or el.get("type") or el.get("role") or "").lower()
    return el_type == "container"


def _has_solid_color_fill(crop_bgr: np.ndarray, min_area: int = 500) -> bool:
    """Kiểm tra xem vùng cắt có chứa khối màu nền (solid fill) đáng kể hay không.
    Nét vẽ đường đơn (đường viền/text) có diện tích/độ dày màu nhỏ nên trả về False.
    Chỉ khi có mảng màu diện tích lớn và khoảng cách từ tâm vùng màu tới biên > 7px thì mới trả về True.
    """
    if crop_bgr is None or crop_bgr.size == 0:
        return False
    hsv = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1]
    colored = sat > 40
    if not colored.any():
        return False
    dist = cv2.distanceTransform(colored.astype(np.uint8), cv2.DIST_L2, 5)
    thick_colored = dist > 7.0
    return int(np.count_nonzero(thick_colored)) > 60 and int(np.count_nonzero(colored)) > min_area


# ──────────────────────────────────────────────────────────────
# 每区域的 stream 笔迹渲染，写入共享持久画布
# ──────────────────────────────────────────────────────────────
class RegionStreamRenderer:
    """持有整段渲染的共享状态；逐区域把 stream 笔迹画进同一张画布。"""

    def __init__(self, image_bgr: np.ndarray, annotation: dict, cfg: sr.Config,
                 hand_png: Path | None, bare_tip: bool) -> None:
        self.cfg = cfg
        self.ann = annotation
        self.canvas_bgr = sr._hex_to_bgr(cfg.canvas_hex)

        # 输出尺寸：长边限到 cap，对齐到 grid_edge 的偶数倍（编码要求偶数）
        h0, w0 = image_bgr.shape[:2]
        scale = cfg.cap_long_edge / max(h0, w0)
        align = cfg.grid_edge if cfg.grid_edge % 2 == 0 else cfg.grid_edge * 2
        w = max(align, (int(round(w0 * scale)) // align) * align)
        h = max(align, (int(round(h0 * scale)) // align) * align)
        self.out_w, self.out_h = w, h

        # 标注画布坐标 → 输出坐标的缩放比
        cw = annotation["canvas"]["width"]
        ch = annotation["canvas"]["height"]
        self.sx = self.out_w / cw
        self.sy = self.out_h / ch

        self.color_img = cv2.resize(image_bgr, (self.out_w, self.out_h), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(self.color_img, cv2.COLOR_BGR2GRAY)
        self.thresh_map = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 10
        )
        # Tự động phát hiện mực chính xác tuyệt đối: kết hợp adaptive threshold, global darkness
        # và độ bão hòa màu (bắt trọn cả mảng màu cam/xanh/teal sáng mà không cần MORPH_CLOSE lớn gây dính nét).
        hsv = cv2.cvtColor(self.color_img, cv2.COLOR_BGR2HSV)
        ink_adaptive = self.thresh_map < cfg.ink_threshold
        ink_darkness = gray < 225
        ink_chromatic = (hsv[:, :, 1] > 45) & (hsv[:, :, 2] < 248)
        ink_combined = ink_adaptive | ink_darkness | ink_chromatic
        # Chỉ khép vi lỗ nhỏ ở độ phân giải cao (>=1400px); ở bản nháp (960p) KHÔNG dùng MORPH_CLOSE 5x5
        # để tránh bắc cầu nối nhầm hai ký tự hoặc nối chữ với gạch chân ngay bên dưới.
        if max(self.out_w, self.out_h) >= 1400:
            k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            self.ink_pixels = cv2.morphologyEx(ink_combined.astype(np.uint8), cv2.MORPH_CLOSE, k_close).astype(bool)
        else:
            self.ink_pixels = ink_combined
        self.ink_raw_pixels = ink_combined
        self.thresh_map[self.ink_pixels] = 0

        self.grid_blocks = sr._to_grid_blocks(self.thresh_map, cfg.grid_edge)
        self.active_all = sr._active_mask(self.thresh_map, cfg.grid_edge, cfg.ink_threshold)
        self.ink_paint = np.repeat(self.thresh_map[:, :, None], 3, axis=2).astype(np.float32)

        # 背景染成画布底色，让上色阶段背景与起笔一致（不碰墨迹）
        if cfg.match_bg:
            self._match_original_background()

        # 共享持久画布
        self.drawn = np.empty((self.out_h, self.out_w, 3), dtype=np.float32)
        self.drawn[...] = self.canvas_bgr.astype(np.float32)

        # 笔尖覆盖
        self.tip: sr.TipOverlay | None = None
        if not bare_tip:
            hand_data = sr._load_hand(hand_png, cfg.target_hand_height) if hand_png else None
            ax, ay = cfg.tip_anchor_x, cfg.tip_anchor_y
            if hand_data is None:
                hand_data = sr._procedural_tip(cfg.target_hand_height)
                ax, ay = 0.5, 0.70
            self.tip = sr.TipOverlay(hand_data[0], hand_data[1], tip_anchor_x=ax, tip_anchor_y=ay)

        # Sắp xếp elements nhất quán theo startMs (khớp tuyệt đối với thứ tự vẽ trong render_to)
        # trước khi trích xuất & gán Connected Components để chỉ số idx luôn đồng bộ 100%.
        self.elements = sorted(
            annotation.get("elements", []),
            key=lambda e: (_get_elem_start_ms(e), int(e.get("sequence", 0))),
        )
        self._init_element_ink_masks()

    # 采样原图四角，把接近背景色的像素替换为画布底色
    def _match_original_background(self) -> None:
        img = self.color_img
        h, w = img.shape[:2]
        margin = max(3, min(h, w) // 50)
        samples = [img[:margin, :margin], img[:margin, -margin:],
                   img[-margin:, :margin], img[-margin:, -margin:]]
        bg = np.median(np.concatenate([s.reshape(-1, 3) for s in samples]), axis=0)
        diff = np.abs(img.astype(np.int16) - bg.astype(np.int16)).sum(axis=2)
        img[diff < self.cfg.match_bg_threshold] = self.canvas_bgr

    def _cell_center(self, cell: tuple[int, int]) -> tuple[int, int]:
        r, c = cell
        e = self.cfg.grid_edge
        return (c * e + e // 2, r * e + e // 2)

    def _snapshot_with_tip(self, px: int, py: int) -> np.ndarray:
        snap = self.drawn.astype(np.uint8)
        if self.tip is not None:
            self.tip.stamp(snap, px, py)
        return snap

    def _init_element_ink_masks(self) -> None:
        """Phân tích các thành phần liên thông (CC) của mực và gán độc quyền về đúng element.
        Bảo đảm 3 bất biến cốt lõi ở mọi độ phân giải (960p draft & 1920p Full HD):
          1. Container Frame Isolation: Khung `container` chỉ được nhận nét viền ngoài của chính nó,
             tuyệt đối không chiếm đoạt chữ/hình nằm bên trong và `safe_mask` là khung rỗng.
          2. Zero Cross-Element Bridging: Nếu thu nhỏ ảnh làm 2 phần tử sát nhau dính nét (vd: đuôi chữ
             chạm gạch chân), tự động tách CC ở mức pixel theo đúng `element_rect_masks`.
          3. No Under-Bounding Loss: Dấu tiếng Việt/chấm câu nằm sát mép hộp được neo về đúng phần tử gần nhất.
        """
        n_elems = len(self.elements)
        self.element_rects = []
        self.element_rect_masks = []
        self.element_is_container = []
        self.container_border_masks: list[np.ndarray | None] = []

        border_band = max(10, int(round(26 * min(self.sx, self.sy))))
        frame_tol = max(8, int(round(22 * min(self.sx, self.sy))))

        for el in self.elements:
            x0, y0, x1, y1 = _scaled_rect(el["region"], self.sx, self.sy, self.out_w, self.out_h)
            self.element_rects.append((x0, y0, x1, y1))
            is_cont = _is_container_elem(el)
            self.element_is_container.append(is_cont)

            m = np.zeros((self.out_h, self.out_w), dtype=bool)
            subs = el.get("subRegions")
            if isinstance(subs, list) and subs and not el.get("manualLocked"):
                for sr_box in subs:
                    sx0, sy0, sx1, sy1 = _scaled_rect(sr_box, self.sx, self.sy, self.out_w, self.out_h)
                    m[sy0:sy1, sx0:sx1] = True
            else:
                m[y0:y1, x0:x1] = True
            self.element_rect_masks.append(m)

            if is_cont:
                # Vành viền rỗng quanh chu vi khung container (dùng để nhận diện các nét viền đứt đoạn)
                ring = np.zeros((self.out_h, self.out_w), dtype=bool)
                ring[y0:y1, x0:x1] = True
                ix0, iy0 = x0 + border_band, y0 + border_band
                ix1, iy1 = x1 - border_band, y1 - border_band
                if ix1 > ix0 and iy1 > iy0:
                    ring[iy0:iy1, ix0:ix1] = False
                self.container_border_masks.append(ring)
            else:
                self.container_border_masks.append(None)

        self.element_areas = [max(1, int(np.count_nonzero(m))) for m in self.element_rect_masks]
        self.element_ink_mask = [np.zeros((self.out_h, self.out_w), dtype=bool) for _ in range(n_elems)]

        # Trích xuất Connected Components trên ảnh mực gốc CHƯA bị giãn/khép gây bắc cầu
        cc_source = self.ink_raw_pixels.astype(np.uint8)
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(cc_source)

        for cc_id in range(1, num_labels):
            cc_area = int(stats[cc_id, cv2.CC_STAT_AREA])
            if cc_area < 2:
                continue
            cx0 = int(stats[cc_id, cv2.CC_STAT_LEFT])
            cy0 = int(stats[cc_id, cv2.CC_STAT_TOP])
            cw = int(stats[cc_id, cv2.CC_STAT_WIDTH])
            ch = int(stats[cc_id, cv2.CC_STAT_HEIGHT])
            cx1, cy1 = cx0 + cw, cy0 + ch
            cc_mask = (labels == cc_id)

            # 1) Tìm các phần tử NON-CONTAINER giao với CC này
            non_cont_hits: list[tuple[int, int]] = []
            for e_idx in range(n_elems):
                if self.element_is_container[e_idx]:
                    continue
                ov = int(np.count_nonzero(cc_mask & self.element_rect_masks[e_idx]))
                if ov > 0:
                    non_cont_hits.append((e_idx, ov))

            # 2) Kiểm tra xem CC có phải chính là đường viền khung của 1 container hay không
            cont_frame_hits: list[tuple[int, int]] = []
            for e_idx in range(n_elems):
                if not self.element_is_container[e_idx]:
                    continue
                rx0, ry0, rx1, ry1 = self.element_rects[e_idx]
                is_frame_loop = (
                    abs(cx0 - rx0) <= frame_tol and abs(cy0 - ry0) <= frame_tol
                    and abs(cx1 - rx1) <= frame_tol and abs(cy1 - ry1) <= frame_tol
                )
                ring = self.container_border_masks[e_idx]
                ring_ov = int(np.count_nonzero(cc_mask & ring)) if ring is not None else 0
                is_perimeter_piece = (ring_ov >= 0.85 * cc_area) and (len(non_cont_hits) == 0)
                if is_frame_loop or is_perimeter_piece:
                    ov = int(np.count_nonzero(cc_mask & self.element_rect_masks[e_idx]))
                    if ov > 0:
                        cont_frame_hits.append((e_idx, ov))

            # Nếu CC chính là khung viền khép kín của container -> gán thẳng cho container
            if cont_frame_hits and (not non_cont_hits or any(
                abs(cx0 - self.element_rects[e][0]) <= frame_tol
                and abs(cy0 - self.element_rects[e][1]) <= frame_tol
                and abs(cx1 - self.element_rects[e][2]) <= frame_tol
                and abs(cy1 - self.element_rects[e][3]) <= frame_tol
                for e, _ in cont_frame_hits
            )):
                best_c = max(cont_frame_hits, key=lambda t: (t[1], -self.element_areas[t[0]]))[0]
                self.element_ink_mask[best_c] |= cc_mask
                continue

            # 3) Gán cho phần tử non-container: nếu CC bị bắc cầu qua >= 2 phần tử thực sự -> tách ở mức pixel
            if len(non_cont_hits) == 1:
                self.element_ink_mask[non_cont_hits[0][0]] |= cc_mask
                continue
            elif len(non_cont_hits) >= 2:
                significant = [
                    (e_idx, ov) for e_idx, ov in non_cont_hits
                    if ov >= 6 and (ov / self.element_areas[e_idx] >= 0.04 or ov >= 0.12 * cc_area)
                ]
                if len(significant) >= 2:
                    # Tách CC bị dính/bắc cầu ở mức pixel theo đúng hộp ưu tiên (hộp đặc hiệu nhỏ hơn thắng khi chồng nhẹ)
                    ordered = sorted(significant, key=lambda t: self.element_areas[t[0]])
                    remaining = cc_mask.copy()
                    for e_idx, _ in ordered:
                        take = remaining & self.element_rect_masks[e_idx]
                        if take.any():
                            self.element_ink_mask[e_idx] |= take
                            remaining &= ~take
                    # Các pixel cầu nối còn dư ngoài các hộp -> gán cho phần tử gần nhất trong nhóm significant
                    if remaining.any():
                        rem_ys, rem_xs = np.where(remaining)
                        best_dists = np.full(rem_xs.shape, np.inf, dtype=np.float32)
                        best_owners = np.full(rem_xs.shape, ordered[0][0], dtype=np.int32)
                        for e_idx, _ in ordered:
                            rx0, ry0, rx1, ry1 = self.element_rects[e_idx]
                            dx = np.maximum(np.maximum(rx0 - rem_xs, 0), rem_xs - rx1).astype(np.float32)
                            dy = np.maximum(np.maximum(ry0 - rem_ys, 0), rem_ys - ry1).astype(np.float32)
                            d2 = dx * dx + dy * dy
                            better = d2 < best_dists
                            best_dists[better] = d2[better]
                            best_owners[better] = e_idx
                        for e_idx, _ in ordered:
                            sel = best_owners == e_idx
                            if sel.any():
                                self.element_ink_mask[e_idx][rem_ys[sel], rem_xs[sel]] = True
                else:
                    best_e = max(non_cont_hits, key=lambda t: (t[1], -self.element_areas[t[0]]))[0]
                    self.element_ink_mask[best_e] |= cc_mask
                continue

            # 4) Fallback: CC nằm ngoài mép các bounding box (dấu tiếng Việt, dấu chấm, chóp mũi tên)
            # -> gán cho phần tử NON-CONTAINER gần nhất (tuyệt đối không gán nhầm vào khung container)
            cx, cy = centroids[cc_id]
            best_elem = -1
            best_dist = float('inf')
            for e_idx in range(n_elems):
                if self.element_is_container[e_idx]:
                    continue
                x0, y0, x1, y1 = self.element_rects[e_idx]
                dx = max(x0 - cx, 0, cx - x1)
                dy = max(y0 - cy, 0, cy - y1)
                dist = dx * dx + dy * dy
                if dist < best_dist:
                    best_dist = dist
                    best_elem = e_idx
            max_fallback = max(40, int(round(80 * min(self.sx, self.sy))))
            if best_elem != -1 and best_dist <= max_fallback * max_fallback:
                self.element_ink_mask[best_elem] |= cc_mask

        # Xây dựng safe_mask riêng biệt cho từng element:
        # - Với `container`: CHỈ lấy viền khung thực tế (KHÔNG lấy hình chữ nhật đặc che ruột!)
        # - Với phần tử thường: lấy vùng rect/subRegions hợp với mực giãn nhẹ, rồi loại trừ mực mọi phần tử khác.
        k_size = 7 if max(self.out_w, self.out_h) >= 1400 else 5
        k_dilate = np.ones((k_size, k_size), np.uint8)
        all_ink_union = np.zeros((self.out_h, self.out_w), dtype=bool)
        for e_idx in range(n_elems):
            all_ink_union |= self.element_ink_mask[e_idx]

        self.element_safe_mask = []
        for e_idx in range(n_elems):
            other_ink = all_ink_union & ~self.element_ink_mask[e_idx]
            if self.element_is_container[e_idx]:
                if self.element_ink_mask[e_idx].any():
                    safe = cv2.dilate(self.element_ink_mask[e_idx].astype(np.uint8), k_dilate).astype(bool)
                else:
                    safe = self.container_border_masks[e_idx].copy()
                safe &= ~other_ink
            else:
                safe = self.element_rect_masks[e_idx].copy()
                if self.element_ink_mask[e_idx].any():
                    ink_dilated = cv2.dilate(self.element_ink_mask[e_idx].astype(np.uint8), k_dilate).astype(bool)
                    safe |= ink_dilated
                safe &= ~other_ink
            self.element_safe_mask.append(safe)

    # ── Đơn vị mask thông minh: Safe mask - Mực của các element sau - protectedRegions ──
    def _allowed_mask(self, idx: int, element: dict, later_elements: list[dict]) -> np.ndarray:
        # Bắt đầu bằng safe mask bao trọn toàn bộ ink của element này
        mask = self.element_safe_mask[idx].copy()

        # Thay vì khoét cả hình chữ nhật của các element sau (gây mất nét hoặc khoét lẹm chữ),
        # chỉ trừ các pixel thực sự thuộc về nét mực của element sau (được giãn nhẹ 2px).
        # Nhờ đó khoảng trắng hoặc đường biên không bao giờ khoét thủng nét vẽ của element trước!
        k_ink = np.ones((3, 3), np.uint8)
        for later_idx in range(idx + 1, len(self.elements)):
            later_ink = self.element_ink_mask[later_idx]
            if later_ink.any():
                later_ink_d = cv2.dilate(later_ink.astype(np.uint8), k_ink).astype(bool)
                mask &= ~later_ink_d

        for prot in element.get("reveal", {}).get("protectedRegions", []):
            px0, py0, px1, py1 = _scaled_rect(prot, self.sx, self.sy, self.out_w, self.out_h)
            mask[py0:py1, px0:px1] = False
        return mask

    # ── 区域内笔迹路径 ──
    def _region_grid_path(self, allowed: np.ndarray) -> list[tuple[int, int]]:
        """网格模式：把区域内含墨的格聚类并串成连续格路径。"""
        allowed_u8 = allowed.astype(np.uint8)
        allowed_cell = sr._to_grid_blocks(allowed_u8, self.cfg.grid_edge).any(axis=(2, 3))
        active = self.active_all & allowed_cell
        if not active.any():
            return []
        streams = sr.cluster_ink_streams(active)
        return sr.flatten_streams(streams)

    def _region_skeleton_strokes(self, allowed: np.ndarray, element: dict | None = None) -> list[list[tuple[int, int]]]:
        """骨架模式：支持 vector gesture 自动生成，以及文本自然书写排序。"""
        cfg = self.cfg
        el_type = (element.get("elementType") or element.get("type") or element.get("role") or "object").lower() if element else "object"

        # 1. Nếu là các cử chỉ hình học vector tổng hợp (khi vùng không chứa nét mực gốc, hoặc circle/arrow/box)
        region_ink = self.ink_pixels & allowed
        if element and el_type in ["circle", "arrow", "box"] and not region_ink.any():
            x0, y0, x1, y1 = _scaled_rect(element["region"], self.sx, self.sy, self.out_w, self.out_h)
            if el_type == "circle":
                return sr.generate_circle_strokes(x0, y0, x1, y1, clockwise=True, spacing=cfg.skeleton_resample_spacing)
            elif el_type == "arrow":
                direction = element.get("reveal", {}).get("direction", "left_to_right")
                return sr.generate_arrow_strokes(x0, y0, x1, y1, direction=direction)
            elif el_type == "box":
                return sr.generate_box_strokes(x0, y0, x1, y1)
        if element and el_type == "underline" and not region_ink.any():
            x0, y0, x1, y1 = _scaled_rect(element["region"], self.sx, self.sy, self.out_w, self.out_h)
            return sr.generate_underline_strokes(x0, y0, x1, y1, spacing=cfg.skeleton_resample_spacing)

        # 2. Trích xuất skeleton từ ma trận pixel mực thực tế (bám sát 100% nét vẽ tay thật của chữ, gạch chân, dấu tích ✓)
        if not region_ink.any():
            return []
        skel = sr._zhang_suen_skeleton(region_ink, max_iterations=160)
        # Hạ min_points = 2 cho mọi đối tượng để không bỏ sót bất kỳ nét nhỏ, dấu câu, chi tiết biểu tượng nào
        min_pts = 2
        raw = sr.trace_8connected(skel, min_points=min_pts)
        if not raw:
            return []
        spacing = cfg.skeleton_resample_spacing
        out: list[list[tuple[int, int]]] = []
        for stroke in raw:
            pts = [(float(x), float(y)) for x, y in stroke]
            if len(pts) == 1:
                pts = [pts[0], pts[0]]
            pts = sr._resample_stroke_points(pts, spacing)
            pts = sr._chaikin_smooth(pts, iterations=1)
            pts = sr._resample_stroke_points(pts, spacing)
            if len(pts) >= 1:
                out.append([(int(round(x)), int(round(y))) for x, y in pts])

        # Luôn dùng thuật toán Smart Component Flow v3.0 hoàn thiện dứt điểm từng dòng, từng chữ và đi chuẩn hướng ký hiệu
        direction = element.get("reveal", {}).get("direction", "left_to_right") if element else "left_to_right"
        return sr.order_smart_strokes(out, direction=direction, elem_type=el_type)

    # ── 落墨（限制在 allowed 内）──
    def _reveal_ink_segment(self, a: tuple[int, int], b: tuple[int, int], allowed: np.ndarray, radius: int | None = None) -> None:
        r = radius if radius is not None else self.cfg.ink_reveal_radius
        seg = np.zeros((self.out_h, self.out_w), dtype=np.uint8)
        thick = max(1, r * 2 + 1)
        cv2.line(seg, a, b, 255, thickness=thick, lineType=cv2.LINE_AA)
        revealed = (seg > 0) & allowed
        # Lấy trực tiếp màu sắc từ color_img để giữ nguyên màu bút thật (đỏ, xanh, đen...)
        self.drawn[revealed] = self.color_img[revealed].astype(np.float32)

    def _ink_stamp_cell(self, cell: tuple[int, int], allowed: np.ndarray) -> None:
        r, c = cell
        e = self.cfg.grid_edge
        block = self.grid_blocks[r, c]
        allow_block = allowed[r * e:r * e + e, c * e:c * e + e]
        ink_region = (block < self.cfg.ink_threshold) & allow_block
        target = self.drawn[r * e:r * e + e, c * e:c * e + e]
        source = self.color_img[r * e:r * e + e, c * e:c * e + e].astype(np.float32)
        target[ink_region] = source[ink_region]

    def _color_stamp(self, px: int, py: int, disk: np.ndarray, allowed: np.ndarray) -> None:
        radius = self.cfg.brush_radius
        h, w = self.out_h, self.out_w
        y0, y1 = max(0, py - radius), min(h, py + radius + 1)
        x0, x1 = max(0, px - radius), min(w, px + radius + 1)
        if y1 <= y0 or x1 <= x0:
            return
        by0, by1 = y0 - (py - radius), disk.shape[0] - ((py + radius + 1) - y1)
        bx0, bx1 = x0 - (px - radius), disk.shape[1] - ((px + radius + 1) - x1)
        m = disk[by0:by1, bx0:bx1] * allowed[y0:y1, x0:x1]
        inv = 1.0 - m
        target = self.drawn[y0:y1, x0:x1]
        source = self.color_img[y0:y1, x0:x1].astype(np.float32)
        for ch in range(3):
            target[:, :, ch] = target[:, :, ch] * inv + source[:, :, ch] * m


    # ── 起笔段（骨架模式）：沿笔迹逐段揭原图墨迹，无块填充 ──
    def _lay_ink(self, writer, frames: int, samples: list[tuple[int, int]],
                 pen_lifts: set[int], allowed: np.ndarray, radius: int | None = None) -> None:
        if frames <= 0:
            return
        n = len(samples)
        if n == 0:
            for _ in range(frames):
                writer.write(self._snapshot_with_tip(self.out_w // 2, self.out_h // 2))
            return
        idx_for_frame = _frame_progress_indices(n, frames)
        last: int | None = None
        for si in idx_for_frame:
            if last is None:
                self._reveal_ink_segment(samples[si], samples[si], allowed, radius=radius)
            else:
                for k in range(last + 1, si + 1):
                    if k in pen_lifts:
                        continue
                    self._reveal_ink_segment(samples[k - 1], samples[k], allowed, radius=radius)
            sx, sy = samples[si]
            writer.write(self._snapshot_with_tip(sx, sy))
            last = si

    # ── 添彩段：brush 或 contour-wipe，限制在 allowed 内 ──
    def _wash_brush(self, writer, frames: int, centers: list[tuple[int, int]], allowed: np.ndarray) -> None:
        if frames <= 0:
            return
        n = len(centers)
        if n == 0:
            for _ in range(frames):
                writer.write(self._snapshot_with_tip(self.out_w // 2, self.out_h // 2))
            return
        disk = sr._feathered_disk(self.cfg.brush_radius)
        idx_for_frame = _frame_progress_indices(n, frames)
        last: int | None = None
        for ci in idx_for_frame:
            if last is None:
                self._color_stamp(*centers[ci], disk, allowed)
            else:
                for k in range(last + 1, ci + 1):
                    self._color_stamp(*centers[k], disk, allowed)
            cx, cy = centers[ci]
            writer.write(self._snapshot_with_tip(cx, cy))
            last = ci

    def _wash_contour(self, writer, frames: int, allowed: np.ndarray) -> None:
        if frames <= 0:
            return
        cfg = self.cfg
        ys_all, xs_all = np.where(allowed)
        if ys_all.size == 0:
            return
        top, bottom = int(ys_all.min()), int(ys_all.max())
        left, right = int(xs_all.min()), int(xs_all.max())
        region_h = bottom - top + 1
        region_w = right - left + 1

        # 区域内的阻力场（墨线膨胀 + 模糊 + 逐行向下衰减）
        ink_u8 = ((self.ink_pixels & allowed)[top:bottom + 1, left:right + 1].astype(np.uint8)) * 255
        spread = int(np.clip(min(region_w, region_h) // 32, 3, 17))
        if spread % 2 == 0:
            spread = max(3, spread - 1)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (spread, spread))
        dilated = cv2.dilate(ink_u8, kernel, iterations=1)
        blur_r = max(1, int(round(min(region_w, region_h) / 220.0)))
        if blur_r % 2 == 0:
            blur_r += 1
        resistance = cv2.GaussianBlur(dilated, (blur_r, blur_r), 0).astype(np.float32)
        peak = float(resistance.max())
        resistance = resistance / peak if peak > 1e-6 else np.zeros_like(resistance)
        decay = cfg.wipe_decay
        for row in range(1, region_h):
            resistance[row] = np.maximum(resistance[row], resistance[row - 1] * decay)

        wave = sr._build_wipe_wave(region_w)
        delay_px = int(np.clip(region_h * cfg.wipe_delay_ratio, 12, 52))
        ys = np.arange(region_h, dtype=np.float32)[:, None]
        sweep = region_h + 2 * delay_px
        blocks = max(1, cfg.wipe_blocks)

        allowed_crop = allowed[top:bottom + 1, left:right + 1]
        color_crop = self.color_img[top:bottom + 1, left:right + 1].astype(np.float32)
        drawn_crop = self.drawn[top:bottom + 1, left:right + 1]

        for fi in range(frames):
            progress = 1.0 if frames == 1 else fi / (frames - 1)
            lead = sr._ease_in_out_sine(progress) * sweep - delay_px
            threshold = lead + wave[None, :] - resistance * delay_px
            reveal = (ys <= threshold) & allowed_crop
            drawn_crop[reveal] = color_crop[reveal]

            lane = sr._ease_in_out_sine((fi / blocks * 2.0) % 1.0)
            forward = (int(fi // blocks) % 2 == 0)
            cx = int(lane * region_w) if forward else int((1.0 - lane) * region_w)
            cx = max(0, min(region_w - 1, cx))
            col = np.where(reveal[:, cx])[0]
            cy = int(col[-1]) if col.size > 0 else 0
            writer.write(self._snapshot_with_tip(left + cx, top + cy))

        # 收尾：确保区域内允许像素全部揭示
        drawn_crop[allowed_crop] = color_crop[allowed_crop]

    # ── 网格路径的采样计划（插值 + 抬笔 + 块填充索引）──
    def _grid_plan(self, path: list[tuple[int, int]]):
        samples: list[tuple[int, int]] = []
        pen_lifts: set[int] = set()
        sample_cell: list[int] = []
        for idx, cell in enumerate(path):
            cx, cy = self._cell_center(cell)
            if idx == 0:
                samples.append((cx, cy))
                sample_cell.append(idx)
                continue
            prev_cell = path[idx - 1]
            prev = self._cell_center(prev_cell)
            if math.hypot(cell[0] - prev_cell[0], cell[1] - prev_cell[1]) > math.sqrt(2):
                pen_lifts.add(len(samples))
                samples.append((cx, cy))
                sample_cell.append(idx)
                continue
            steps = max(1, int(math.hypot(cx - prev[0], cy - prev[1]) / self.cfg.sample_step))
            for s in range(1, steps + 1):
                samples.append((int(prev[0] + (cx - prev[0]) * s / steps),
                                int(prev[1] + (cy - prev[1]) * s / steps)))
                sample_cell.append(idx)
        return samples, pen_lifts, sample_cell

    # ── 主渲染 ──
    def render_to(self, raw_path: Path, total_ms: int) -> Path:
        cfg = self.cfg
        elements = self.elements
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(raw_path), fourcc, cfg.fps, (self.out_w, self.out_h))
        if not writer.isOpened():
            raise RuntimeError("无法打开视频写入器")

        weight_sum = cfg.ink_weight + cfg.color_weight
        cur_ms = 0.0
        ms_per_frame = 1000.0 / cfg.fps

        def fill_static(until_ms: float) -> None:
            nonlocal cur_ms
            n = int(round((until_ms - cur_ms) / ms_per_frame))
            if n <= 0:
                return
            snap = self.drawn.astype(np.uint8)
            for _ in range(n):
                writer.write(snap)
            cur_ms += n * ms_per_frame

        try:
            for idx, element in enumerate(elements):
                start_ms = _get_elem_start_ms(element)
                dur_ms = _get_elem_duration_ms(element)
                fill_static(start_ms)

                allowed = self._allowed_mask(idx, element, elements[idx + 1:])

                # Quyết định pha tô màu thông minh
                el_type = (element.get("elementType") or element.get("type") or element.get("role") or "object").lower()
                el_color_mode = element.get("colorMode", "auto")
                x0, y0, x1, y1 = _scaled_rect(element["region"], self.sx, self.sy, self.out_w, self.out_h)
                crop = self.color_img[y0:y1, x0:x1]

                color_mode_opt = getattr(cfg, "color_mode", "auto")
                if color_mode_opt == "never":
                    needs_color_wash = False
                elif color_mode_opt == "always":
                    needs_color_wash = True
                else:  # auto
                    if el_color_mode == "none":
                        needs_color_wash = False
                    elif el_color_mode == "wash":
                        needs_color_wash = True
                    elif el_type in ["text", "title", "container", "connector", "accent", "checkmark", "answer_reveal", "item_row", "box", "underline", "circle", "arrow", "icon", "line_art"]:
                        needs_color_wash = False
                    else:
                        needs_color_wash = _has_solid_color_fill(crop)

                total_element_frames = max(1, round(dur_ms * cfg.fps / 1000))
                if needs_color_wash:
                    # Chuẩn tỉ lệ 90:10 (90% phác nét ink, 10% quét màu color siêu tốc)
                    ink_frames = max(1, round(total_element_frames * 0.90))
                    color_frames = max(1, total_element_frames - ink_frames)
                else:
                    ink_frames = total_element_frames
                    color_frames = 0

                label_name = element.get("label", f"region_{idx+1}")
                print(f"  [{label_name}] type={el_type} ink={ink_frames}f color={color_frames}f")

                elem_ink = self.element_ink_mask[idx]
                if elem_ink.any():
                    sub_ink = elem_ink[y0:y1, x0:x1].astype(np.uint8)
                    dist = cv2.distanceTransform(sub_ink, cv2.DIST_L2, 5)
                    max_half_stroke = float(dist.max()) if dist.size > 0 else 5.0
                    reveal_radius = int(np.clip(np.ceil(max_half_stroke) + 3, 8, 22))
                else:
                    reveal_radius = 14 if el_type in ["text", "title"] else self.cfg.ink_reveal_radius
                if cfg.ink_path_mode == "skeleton":
                    strokes = self._region_skeleton_strokes(allowed, element)
                    if strokes:
                        samples, pen_lifts = [], set()
                        for si, stroke in enumerate(strokes):
                            if si > 0:
                                pen_lifts.add(len(samples))
                            samples.extend(stroke)
                        self._lay_ink(writer, ink_frames, samples, pen_lifts, allowed, radius=reveal_radius)
                        centers = samples
                    else:
                        path = self._region_grid_path(allowed)
                        samples, pen_lifts, _ = self._grid_plan(path) if path else ([], set(), [])
                        self._lay_ink(writer, ink_frames, samples, pen_lifts, allowed, radius=reveal_radius)
                        centers = [self._cell_center(c) for c in path]
                else:
                    path = self._region_grid_path(allowed)
                    if path:
                        samples, pen_lifts, sample_cell = self._grid_plan(path)
                        # 块填充：随笔尖推进逐格铺满（保证文字/大块实心）
                        self._lay_ink_grid(writer, ink_frames, samples, pen_lifts, sample_cell, path, allowed)
                        centers = [self._cell_center(c) for c in path]
                    else:
                        self._lay_ink(writer, ink_frames, [], set(), allowed)
                        centers = []

                # Đảm bảo 100% pixel mực thuộc về element này hiển thị sắc nét hoàn chỉnh ngay khi nét bút vẽ xong
                # (luôn giao với `allowed` để bất biến không bao giờ làm lộ nét của các phần tử sau!)
                if self.element_ink_mask[idx].any():
                    final_ink = self.element_ink_mask[idx] & allowed
                    self.drawn[final_ink] = self.color_img[final_ink].astype(np.float32)
                else:
                    self.drawn[allowed & self.ink_pixels] = self.color_img[allowed & self.ink_pixels].astype(np.float32)

                cur_ms += ink_frames * ms_per_frame

                if color_frames > 0:
                    # Loại trừ hoàn toàn pixel mực của các phần tử viết sau khỏi allowed_wash
                    # để tuyệt đối không làm lộ trước chữ hoặc chi tiết nét vẽ sau
                    allowed_wash = allowed.copy()
                    k_wash = np.ones((5, 5), np.uint8)
                    for later_idx in range(idx + 1, len(elements)):
                        later_ink = self.element_ink_mask[later_idx]
                        if later_ink.any():
                            later_ink_d = cv2.dilate(later_ink.astype(np.uint8), k_wash).astype(bool)
                            allowed_wash &= ~later_ink_d

                    if cfg.color_fill == "contour-wipe":
                        self._wash_contour(writer, color_frames, allowed_wash)
                    else:
                        self._wash_brush(writer, color_frames, centers, allowed_wash)
                    cur_ms += color_frames * ms_per_frame

            # 凝视：补到 total_ms，并确保结尾至少停留 0.5s 完整原图
            gaze_until = max(total_ms, cur_ms + 500)
            # 最终帧显示完整原图（凝视）
            self.drawn[...] = self.color_img.astype(np.float32)
            fill_static(gaze_until)
        finally:
            writer.release()
        return raw_path

    # 网格起笔专用：带块填充，笔尖与揭墨同步
    def _lay_ink_grid(self, writer, frames: int, samples, pen_lifts, sample_cell, path, allowed) -> None:
        if frames <= 0:
            return
        n = len(samples)
        if n == 0:
            for _ in range(frames):
                writer.write(self._snapshot_with_tip(self.out_w // 2, self.out_h // 2))
            return
        idx_for_frame = _frame_progress_indices(n, frames)
        cells_done = 0
        last: int | None = None
        for si in idx_for_frame:
            if last is None:
                self._reveal_ink_segment(samples[si], samples[si], allowed)
            else:
                for k in range(last + 1, si + 1):
                    if k in pen_lifts:
                        continue
                    self._reveal_ink_segment(samples[k - 1], samples[k], allowed)
            target_cell = sample_cell[si]
            while cells_done <= target_cell and cells_done < len(path):
                self._ink_stamp_cell(path[cells_done], allowed)
                cells_done += 1
            sx, sy = samples[si]
            writer.write(self._snapshot_with_tip(sx, sy))
            last = si
        while cells_done < len(path):
            self._ink_stamp_cell(path[cells_done], allowed)
            cells_done += 1


def _parse_args(argv=None):
    p = argparse.ArgumentParser(description="SRT 白板动画整合渲染器（mask 编排 + stream 画法）")
    p.add_argument("image", help="线稿图路径")
    p.add_argument("annotation", help="同名 annotation.json 路径")
    p.add_argument("output", help="输出 MP4 路径")
    p.add_argument("hand", nargs="?", default=str(DEFAULT_HAND), help="手部素材 PNG（默认内置）")
    p.add_argument("--total-ms", type=int, default=None, help="总时长；缺省用标注 sceneDurationMs")
    p.add_argument("--bare-tip", action="store_true", help="不叠加笔尖/手部")
    p.add_argument("--ink-path", default="skeleton", choices=["skeleton", "grid"],
                   help="笔迹路径: skeleton 骨架追踪(默认, viết tự nhiên); grid 网格")
    p.add_argument("--color-fill", default="contour-wipe", choices=["contour-wipe", "brush"],
                   help="上色: contour-wipe 轮廓扫描(默认); brush 沿轨迹刷")
    p.add_argument("--color-mode", default="auto", choices=["auto", "always", "never"],
                   help="Chế độ tô màu: auto (tự động: text/gesture không tô, ảnh màu tô); always; never")
    p.add_argument("--canvas-hex", default="#FFFFFF",
                   help="Màu nền bảng canvas (mặc định #FFFFFF trắng thuần)")
    p.add_argument("--pause", default="heavy", choices=["heavy", "auto", "light", "off"],
                   help="起笔段停顿节奏（预留，逐区域画法下影响较弱）")
    p.add_argument("--fps", type=int, default=None)
    p.add_argument("--grid-edge", type=int, default=None)
    p.add_argument("--brush-radius", type=int, default=None)
    p.add_argument("--cap-long-edge", type=int, default=None,
                   help="输出长边像素上限（预览可调小加速，默认 1080）")
    return p.parse_args(argv)


def _build_cfg(args) -> sr.Config:
    kw: dict = {}
    if args.fps is not None:
        kw["fps"] = args.fps
    if args.grid_edge is not None:
        kw["grid_edge"] = args.grid_edge
    if args.brush_radius is not None:
        kw["brush_radius"] = args.brush_radius
    if args.cap_long_edge is not None:
        kw["cap_long_edge"] = args.cap_long_edge
    if args.canvas_hex:
        kw["canvas_hex"] = args.canvas_hex
    kw["ink_path_mode"] = args.ink_path
    kw["color_fill"] = args.color_fill
    kw["color_mode"] = args.color_mode
    kw["pause_mode"] = args.pause
    return sr.Config(**kw)



def main(argv=None) -> int:
    args = _parse_args(argv)
    cfg = _build_cfg(args)

    print("=" * 60)
    print("Engine Render Bảng Trắng Whiteboard (Mask Orchestration + Stream Drawing)")
    print("=" * 60)

    image_bgr = sr._imread_any(args.image)
    if image_bgr is None:
        print(f"[Lỗi] Không thể đọc ảnh: {args.image}")
        return 1
    try:
        annotation = json.loads(Path(args.annotation).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"[Lỗi] Không thể đọc file annotation: {e}")
        return 1
    if not annotation.get("elements"):
        print("[Lỗi] File annotation không chứa elements")
        return 1

    total_ms = args.total_ms if args.total_ms is not None else annotation.get("sceneDurationMs")
    if not total_ms:
        last = max(e["reveal"]["startMs"] + e["reveal"]["durationMs"] for e in annotation["elements"])
        total_ms = last + 1000

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = out_path.with_name(out_path.stem + "_raw.mp4")

    hand_png = Path(args.hand) if args.hand else None
    renderer = RegionStreamRenderer(image_bgr, annotation, cfg, hand_png, args.bare_tip)
    print(f"  • Ảnh đầu vào : {args.image}")
    print(f"  • Độ phân giải : {renderer.out_w}x{renderer.out_h}, Tốc độ: {cfg.fps} fps")
    print(f"  • Số vùng vẽ   : {len(annotation['elements'])}, Thời lượng: {total_ms}ms")
    print(f"  • Thuật toán   : Nét bút={cfg.ink_path_mode}, Kiểu màu={cfg.color_fill}, Chế độ màu={cfg.color_mode}")

    renderer.render_to(raw_path, total_ms)
    final = sr.transcode_h264(raw_path, out_path)

    size_mb = final.stat().st_size / (1024 * 1024)
    print(f"\n🎉 Video hoàn thành: {final}  ({size_mb:.2f} MB)")
    print("=" * 60)
    print(f"OUTPUT={final}")
    return 0



if __name__ == "__main__":
    sys.exit(main())
