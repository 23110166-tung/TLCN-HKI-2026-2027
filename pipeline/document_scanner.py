# -*- coding: utf-8 -*-
"""
Module: Offline CamScanner-Style Document Scanner & Perspective Rectification
Trường Đại học Công nghệ Kỹ thuật Thành phố Hồ Chí Minh (HCMUTE)

Tính năng tiền xử lý tài liệu hành chính (100% Offline bằng OpenCV):
1. Phát hiện 4 góc tờ giấy A4 trên nền bàn (kết hợp phân vùng độ sáng LAB + Canny đa ngưỡng).
2. Nắn phẳng phối cảnh (Perspective Dewarping) về khung chữ nhật chuẩn.
3. Chế độ CamScanner Magic Color (Illumination Division + Contrast Boost + Unsharp Mask):
   - Khử bóng đổ, đưa nền giấy về trắng sạch, làm sắc nét chữ in/viết tay
   - Bảo toàn nguyên vẹn màu mực đỏ của con dấu và mực xanh chữ ký (nếu là bản gốc có màu).
"""

import cv2
import numpy as np
from PIL import Image


def order_points(pts):
    """Sắp xếp 4 đỉnh theo thứ tự chuẩn: [Top-Left, Top-Right, Bottom-Right, Bottom-Left]."""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect


def four_point_transform(image_bgr, pts):
    """Biến đổi phối cảnh (Perspective Transform) duỗi thẳng tài liệu về hình chữ nhật chuẩn."""
    rect = order_points(pts)
    (tl, tr, br, bl) = rect

    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))

    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))

    if maxWidth < 200 or maxHeight < 200:
        return image_bgr

    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, maxHeight - 1],
        [0, maxHeight - 1]
    ], dtype="float32")

    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image_bgr, M, (maxWidth, maxHeight), flags=cv2.INTER_CUBIC)
    return warped


def remove_document_shadows(image_bgr, magic_color=True):
    """
    Bộ lọc kiểu CamScanner Magic Color (Illumination Division + Soft Contrast + Unsharp):
    Chia nền chiếu sáng cục bộ thay vì trừ tuyến tính để giữ chữ nhỏ sắc nét và nền giấy trắng đều.
    """
    h, w = image_bgr.shape[:2]
    k_size = max(31, (min(h, w) // 28) | 1)
    k_size = min(k_size, 81)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_size, k_size))

    norm_planes = []
    for plane in cv2.split(image_bgr):
        dilated = cv2.morphologyEx(plane, cv2.MORPH_DILATE, kernel)
        bg = cv2.medianBlur(dilated, 21)
        bg_safe = np.maximum(bg.astype(np.float32), 1.0)
        # Illumination division: nền bóng tối được nâng về trắng 255, nét chữ đậm giữ nguyên độ tương phản
        divided = np.clip((plane.astype(np.float32) / bg_safe) * 255.0, 0, 255).astype(np.uint8)
        norm_planes.append(divided)

    cleaned = cv2.merge(norm_planes)

    if magic_color:
        # Đẩy nhẹ vùng nền xám nhạt (>225) về trắng tinh và tăng độ đậm chữ (<170) kiểu CamScanner Magic Color
        lut = np.arange(256, dtype=np.float32)
        lut = np.clip((lut - 28.0) * (255.0 / 205.0), 0, 255).astype(np.uint8)
        boosted = cv2.LUT(cleaned, lut)
        cleaned = cv2.addWeighted(cleaned, 0.35, boosted, 0.65, 0)

        # Làm sắc nét nhẹ (Unsharp Mask) giúp OCR chữ nhỏ và số điểm rõ hơn
        blur = cv2.GaussianBlur(cleaned, (0, 0), sigmaX=1.2)
        cleaned = cv2.addWeighted(cleaned, 1.25, blur, -0.25, 0)

    return cleaned


class AutoDocumentScanner:
    """
    Bộ quét và nắn phẳng tài liệu ngoại tuyến kiểu CamScanner (Smart Document Scanner).
    """

    def __init__(self, target_scale_h=900.0):
        self.target_scale_h = target_scale_h

    def _find_quad_from_mask(self, mask, scaled_w, scaled_h, ratio, min_area_ratio=0.35, max_area_ratio=0.98):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
        img_area = float(scaled_w * scaled_h)

        for c in contours:
            area = cv2.contourArea(c)
            if area < img_area * min_area_ratio or area > img_area * max_area_ratio:
                continue
            hull = cv2.convexHull(c)
            peri = cv2.arcLength(hull, True)
            for eps in (0.02, 0.03, 0.045):
                approx = cv2.approxPolyDP(hull, eps * peri, True)
                if len(approx) == 4 and cv2.isContourConvex(approx):
                    pts = approx.reshape(4, 2).astype("float32") * ratio
                    # Kiểm tra tỷ lệ khung chữ nhật hợp lý (không quá méo)
                    rect = order_points(pts)
                    w_top = np.linalg.norm(rect[1] - rect[0])
                    w_bot = np.linalg.norm(rect[2] - rect[3])
                    h_left = np.linalg.norm(rect[3] - rect[0])
                    h_right = np.linalg.norm(rect[2] - rect[1])
                    if min(w_top, w_bot, h_left, h_right) < 100:
                        continue
                    aspect = max(w_top, w_bot) / max(1.0, max(h_left, h_right))
                    if 0.45 <= aspect <= 1.6:
                        return pts
        return None

    def detect_paper_corners(self, image_bgr):
        """
        Tìm 4 góc tờ giấy trong bức ảnh chụp bằng 2 chiến lược:
        1. Phân vùng sáng tờ giấy trên nền bàn (LAB L-channel Otsu) -> rất ổn định với bàn gỗ/xám.
        2. Dò cạnh Canny đa ngưỡng dự phòng.
        """
        h_orig, w_orig = image_bgr.shape[:2]
        ratio = h_orig / float(self.target_scale_h)
        scaled_w = max(1, int(w_orig / ratio))
        scaled_h = int(self.target_scale_h)

        resized = cv2.resize(image_bgr, (scaled_w, scaled_h))

        # Chiến lược 1: Phân vùng tờ giấy trắng theo độ sáng kênh L (LAB)
        lab = cv2.cvtColor(resized, cv2.COLOR_BGR2LAB)
        l_chan = cv2.GaussianBlur(lab[:, :, 0], (7, 7), 0)
        _, paper_mask = cv2.threshold(l_chan, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        k_close = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
        paper_mask = cv2.morphologyEx(paper_mask, cv2.MORPH_CLOSE, k_close, iterations=2)
        paper_mask = cv2.morphologyEx(paper_mask, cv2.MORPH_OPEN, k_close, iterations=1)
        pts = self._find_quad_from_mask(paper_mask, scaled_w, scaled_h, ratio)
        if pts is not None:
            return pts

        # Chiến lược 2: Dò cạnh Canny đa ngưỡng
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        for low_th, high_th in [(40, 140), (25, 90), (15, 60)]:
            edged = cv2.Canny(blurred, low_th, high_th)
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
            closed = cv2.morphologyEx(edged, cv2.MORPH_CLOSE, kernel, iterations=2)
            pts = self._find_quad_from_mask(closed, scaled_w, scaled_h, ratio)
            if pts is not None:
                return pts

        return None

    def scan(self, input_image, auto_warp=True, auto_shadow_removal=True, magic_color=True):
        """
        Thực hiện tiền xử lý quét tài liệu kiểu CamScanner hoàn chỉnh.
        Đầu vào: PIL Image hoặc np.ndarray (RGB/BGR).
        Đầu ra: (PIL.Image đã quét, metadata_dict).
        """
        if isinstance(input_image, Image.Image):
            rgb_np = np.array(input_image.convert("RGB"))
            bgr_np = cv2.cvtColor(rgb_np, cv2.COLOR_RGB2BGR)
        else:
            bgr_np = input_image.copy()

        corners = None
        was_warped = False
        processed_bgr = bgr_np

        if auto_warp:
            corners = self.detect_paper_corners(bgr_np)
            if corners is not None:
                processed_bgr = four_point_transform(bgr_np, corners)
                was_warped = True

        was_shadow_removed = False
        if auto_shadow_removal:
            processed_bgr = remove_document_shadows(processed_bgr, magic_color=magic_color)
            was_shadow_removed = True

        out_rgb = cv2.cvtColor(processed_bgr, cv2.COLOR_BGR2RGB)
        out_pil = Image.fromarray(out_rgb)

        metadata = {
            "perspective_warped": was_warped,
            "corners_detected": corners.tolist() if corners is not None else None,
            "shadow_removed": was_shadow_removed,
            "magic_color": magic_color,
            "original_size": (bgr_np.shape[1], bgr_np.shape[0]),
            "scanned_size": out_pil.size,
        }
        return out_pil, metadata


# Singleton instance
default_scanner = AutoDocumentScanner()
