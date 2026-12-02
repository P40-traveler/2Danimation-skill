"""Character-agnostic 3D-to-2.5D pixel-art kinematics & Z-buffer raster primitives.

Pure NumPy + Pillow toolkit (no rigid animation DSL). Coordinate convention:
world coordinates are (x=right, z=depth_toward_camera, h=height_up) in native pixels.
At yaw=0 (facing +x right), direction(+90)=+z points toward the camera (the
character's anatomical RIGHT side), and direction(-90)=-z points away from the
camera (the character's anatomical LEFT side).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

EMPTY = -1e5


# ---------------------------------------------------------------------------
# 3D geometry, two-segment IK, and monotone cubic curves
# ---------------------------------------------------------------------------

def vec(x: float, z: float, h: float) -> np.ndarray:
    return np.array((x, z, h), dtype=float)


UP = vec(0.0, 0.0, 1.0)
DEFAULT_LIGHT = np.array((-0.36, 0.54, 0.75), dtype=float)
DEFAULT_LIGHT /= np.linalg.norm(DEFAULT_LIGHT)


def unit(v: np.ndarray) -> np.ndarray:
    return v / max(float(np.linalg.norm(v)), 1e-10)


def direction(deg: float) -> np.ndarray:
    a = math.radians(deg)
    return vec(math.cos(a), math.sin(a), 0.0)


def offset(yaw: float, forward: float, toward_right: float, height: float = 0.0) -> np.ndarray:
    """Offset in character frame. Positive toward_right = direction(yaw + 90) = +z (camera-near / anatomical RIGHT) at yaw=0."""
    return forward * direction(yaw) + toward_right * direction(yaw + 90.0) + vec(0.0, 0.0, height)


def mix(a, b, u: float):
    return a + (b - a) * u


def basis(yaw: float, up: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    f = direction(yaw)
    forward = unit(f - up * float(np.dot(f, up)))
    return forward, unit(np.cross(up, forward)), up


def sprite_tilt(up: np.ndarray, tilt: float = 0.235) -> float:
    return math.degrees(math.atan2(float(up[0]), float(up[2] - tilt * up[1])))


def ik(a: np.ndarray, b: np.ndarray, l1: float, l2: float, pref: np.ndarray) -> np.ndarray:
    """Two-segment 3D inverse kinematics returning the middle joint position."""
    d = b - a
    dist = max(0.001, float(np.linalg.norm(d)))
    n = d / dist
    if dist >= l1 + l2:
        return a + d * (l1 / (l1 + l2))
    along = float(np.clip((l1 * l1 - l2 * l2 + dist * dist) / (2.0 * dist), -l1, l1))
    bend = pref - n * float(np.dot(pref, n))
    return a + n * along + unit(bend) * math.sqrt(max(0.0, l1 * l1 - along * along))


class Foot:
    """Grounded or airborne foot frame anchored at the ball of the foot."""

    def __init__(self, ball: np.ndarray, yaw: float, h: float, roll: float = 0.0):
        self.ball = np.asarray(ball, dtype=float)
        self.yaw = yaw
        self.h = h
        self.roll = roll

    def local(self, f: float, l: float, h: float) -> np.ndarray:
        t = math.radians(self.roll)
        return self.ball + offset(
            self.yaw,
            f * math.cos(t) + h * math.sin(t),
            l,
            self.h + h * math.cos(t) + max(0.0, 1.0 - f) * math.sin(t),
        )


def smooth(t: float) -> float:
    t = min(1.0, max(0.0, float(t)))
    return t * t * (3.0 - 2.0 * t)


def interpolate(xs, ys, q: float) -> float:
    """Monotone cubic Hermite interpolation (no overshoot between keyframes)."""
    if q <= xs[0]:
        return float(ys[0])
    if q >= xs[-1]:
        return float(ys[-1])
    j = int(np.searchsorted(xs, q, side="right") - 1)
    width = xs[j + 1] - xs[j]
    u = (q - xs[j]) / width

    def slope(k: int) -> float:
        if k == 0:
            return (ys[1] - ys[0]) / (xs[1] - xs[0])
        if k == len(xs) - 1:
            return (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
        a = (ys[k] - ys[k - 1]) / (xs[k] - xs[k - 1])
        b = (ys[k + 1] - ys[k]) / (xs[k + 1] - xs[k])
        return 0.0 if a * b <= 0 else 2.0 * a * b / (a + b)

    return float(
        (2 * u**3 - 3 * u * u + 1) * ys[j]
        + (u**3 - 2 * u * u + u) * width * slope(j)
        + (-2 * u**3 + 3 * u * u) * ys[j + 1]
        + (u**3 - u * u) * width * slope(j + 1)
    )


def curve(q: float, knots) -> float:
    xs, ys = zip(*knots)
    return interpolate(xs, ys, q)


# ---------------------------------------------------------------------------
# 2.5D oblique projection & per-pixel Z-buffer rasterizer
# ---------------------------------------------------------------------------

_COLOR_CACHE: dict[str, np.ndarray] = {}


def color(c) -> np.ndarray:
    if isinstance(c, str):
        if c not in _COLOR_CACHE:
            _COLOR_CACHE[c] = np.array(ImageColor.getcolor(c, "RGBA"), dtype=np.uint8)
        return _COLOR_CACHE[c]
    arr = np.asarray(c, dtype=np.uint8)
    if arr.shape == (3,):
        return np.array((arr[0], arr[1], arr[2], 255), dtype=np.uint8)
    return arr


def lit(palette, normal: np.ndarray, light: np.ndarray = DEFAULT_LIGHT):
    """Quantize a 3D surface normal onto a dark-to-bright pixel-art color ramp."""
    d = float(np.dot(unit(normal), light))
    n = len(palette)
    if n == 4:
        return palette[0 if d < -0.38 else 1 if d < 0.04 else 2 if d < 0.52 else 3]
    idx = int(np.clip(math.floor(((d + 0.85) / 1.7) * n), 0, n - 1))
    return palette[idx]


@dataclass
class Camera:
    width: int
    height: int
    ox: float
    floor: float
    tilt: float = 0.235
    camera_x: float = 0.0
    light: np.ndarray = field(default_factory=lambda: DEFAULT_LIGHT.copy())

    def set_camera(self, x: float) -> None:
        self.camera_x = float(round(x))

    def project(self, p) -> np.ndarray:
        q = np.asarray(p, dtype=float)
        return np.stack(
            (
                self.ox + q[..., 0] - self.camera_x,
                self.floor - q[..., 2] + self.tilt * q[..., 1],
                q[..., 1] + self.tilt * q[..., 2],
            ),
            axis=-1,
        )

    def layer(self) -> "Layer":
        return Layer(self)


class Layer:
    """RGBA + per-pixel Z-buffer canvas for one body part, limb, cloth, or prop."""

    def __init__(self, cam: Camera):
        self.cam = cam
        self.rgba = np.zeros((cam.height, cam.width, 4), dtype=np.uint8)
        self.depth = np.full((cam.height, cam.width), EMPTY, dtype=np.float32)

    def triangle(self, verts, c=None, uv=None, tex=None, bias: float = 0.0) -> None:
        pt = np.asarray(verts, dtype=float)
        x, y, z = pt.T
        w, h = self.cam.width, self.cam.height
        x0 = max(0, math.ceil(float(np.min(x)) - 1e-4))
        x1 = min(w - 1, math.floor(float(np.max(x)) + 1e-4))
        y0 = max(0, math.ceil(float(np.min(y)) - 1e-4))
        y1 = min(h - 1, math.floor(float(np.max(y)) + 1e-4))
        if x1 < x0 or y1 < y0:
            return
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-4:
            return
        yy, xx = np.ogrid[y0 : y1 + 1, x0 : x1 + 1]
        a = ((y[1] - y[2]) * (xx - x[2]) + (x[2] - x[1]) * (yy - y[2])) / den
        b = ((y[2] - y[0]) * (xx - x[2]) + (x[0] - x[2]) * (yy - y[2])) / den
        d = 1.0 - a - b
        depth = a * z[0] + b * z[1] + d * z[2] + bias
        zd = self.depth[y0 : y1 + 1, x0 : x1 + 1]
        img = self.rgba[y0 : y1 + 1, x0 : x1 + 1]
        mask = (a >= -1e-4) & (b >= -1e-4) & (d >= -1e-4) & (depth >= zd - 1e-4)
        if uv is not None and tex is not None:
            uv_arr = np.asarray(uv, dtype=float)
            tex_arr = np.asarray(tex)
            tx = np.floor(a * uv_arr[0, 0] + b * uv_arr[1, 0] + d * uv_arr[2, 0] + 0.5).astype(int)
            ty = np.floor(a * uv_arr[0, 1] + b * uv_arr[1, 1] + d * uv_arr[2, 1] + 0.5).astype(int)
            mask &= (tx >= 0) & (tx < tex_arr.shape[1]) & (ty >= 0) & (ty < tex_arr.shape[0])
            src = tex_arr[
                np.clip(ty, 0, tex_arr.shape[0] - 1), np.clip(tx, 0, tex_arr.shape[1] - 1)
            ]
            mask &= src[..., 3] > 0
            img[mask] = src[mask]
        else:
            img[mask] = color(c)
        zd[mask] = depth[mask]

    def face(self, world_pts, c, bias: float = 0.0) -> None:
        q = self.cam.project(world_pts)
        for j in range(1, len(q) - 1):
            self.triangle(q[[0, j, j + 1]], c=c, bias=bias)

    def quad_tex(self, world_pts, uv_pts, tex, bias: float = 0.0) -> None:
        """Rasterize a 3D textured quad using nearest-neighbor UV sampling."""
        q = self.cam.project(world_pts)
        uv_arr = np.asarray(uv_pts, dtype=float)
        self.triangle(q[[0, 1, 2]], uv=uv_arr[[0, 1, 2]], tex=tex, bias=bias)
        self.triangle(q[[0, 2, 3]], uv=uv_arr[[0, 2, 3]], tex=tex, bias=bias)

    def line(self, world_pts, c, bias: float = 0.12) -> None:
        pts = self.cam.project(world_pts)
        w, h = self.cam.width, self.cam.height
        rgba_c = color(c)
        for a, b in zip(pts, pts[1:]):
            steps = max(2, int(np.max(np.abs(b[:2] - a[:2])) * 1.5) + 1)
            q = np.linspace(a, b, steps)
            xy = np.floor(q[:, :2] + 0.5).astype(int)
            for (x, y), z in zip(xy, q[:, 2]):
                if 0 <= x < w and 0 <= y < h and z + bias >= self.depth[y, x]:
                    self.rgba[y, x] = rgba_c
                    self.depth[y, x] = z + bias

    def outline(self, ink: str = "#090910", depth_bias: float = 0.14) -> None:
        """Add a 1-px pixel-art outer contour with depth slightly behind the edge."""
        src = self.depth
        ring = np.full_like(src, EMPTY)
        ring[1:] = np.maximum(ring[1:], src[:-1])
        ring[:-1] = np.maximum(ring[:-1], src[1:])
        ring[:, 1:] = np.maximum(ring[:, 1:], src[:, :-1])
        ring[:, :-1] = np.maximum(ring[:, :-1], src[:, 1:])
        sel = (src < EMPTY + 1.0) & (ring > EMPTY + 1.0)
        self.rgba[sel] = color(ink)
        self.depth[sel] = ring[sel] - depth_bias

    def sprite(
        self,
        im: Image.Image,
        pivot: tuple[float, float],
        anchor: np.ndarray,
        angle: float = 0.0,
        thickness: float = 5.0,
        scale: float = 1.0,
        bias: float = 0.0,
    ) -> None:
        """Place a 2D pixel plate in 3D space with a cylindrical depth profile."""
        ax, ay, az = self.cam.project(anchor)
        a = math.radians(angle)
        ct, st = math.cos(a), math.sin(a)
        px, py = pivot
        w, h = self.cam.width, self.cam.height
        rad = int(max(im.size) * max(1.0, abs(scale)) * 1.6) + 2
        x0 = max(0, int(ax) - rad)
        x1 = min(w, int(ax) + rad + 1)
        y0 = max(0, int(ay) - rad)
        y1 = min(h, int(ay) + rad + 1)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.ogrid[y0:y1, x0:x1]
        x = (xx - ax) * ct + (yy - ay) * st
        y = -(xx - ax) * st + (yy - ay) * ct
        sx = np.floor(x / scale + px + 0.5).astype(int)
        sy = np.floor(y + py + 0.5).astype(int)
        data = np.asarray(im.convert("RGBA"))
        mask = (sx >= 0) & (sx < im.width) & (sy >= 0) & (sy < im.height)
        rgba = data[np.clip(sy, 0, im.height - 1), np.clip(sx, 0, im.width - 1)]
        mask &= rgba[..., 3] > 0
        shape = np.sqrt(np.clip(1.0 - (x / max(1.0, im.width * 0.43)) ** 2, 0.0, 1.0))
        dep = az - y * self.cam.tilt + thickness * (0.35 + 0.65 * shape) + bias
        target = self.depth[y0:y1, x0:x1]
        mask &= dep >= target
        self.rgba[y0:y1, x0:x1][mask] = rgba[mask]
        target[mask] = dep[mask]

    def image(self) -> Image.Image:
        return Image.fromarray(self.rgba, mode="RGBA")


def rings(layer: Layer, a: np.ndarray, b: np.ndarray, side: np.ndarray, rows, material, steps: int = 8) -> None:
    """Extrude an articulated 3D elliptical tube along bone a -> b with cel-shaded facets."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    u = unit(b - a)
    lateral = unit(side - u * float(np.dot(side, u)))
    if float(np.linalg.norm(lateral)) < 0.01:
        return
    fwd = unit(np.cross(lateral, u))
    ns = [
        (math.cos(2.0 * math.pi * k / steps), math.sin(2.0 * math.pi * k / steps))
        for k in range(steps)
    ]
    loops = []
    for t, ra, rb in rows:
        center = a + (b - a) * t
        loops.append([center + lateral * (ra * ct) + fwd * (rb * st) for ct, st in ns])
    for j in range(len(loops) - 1):
        for k in range(steps):
            k2 = (k + 1) % steps
            ct, st = ns[k]
            ct2, st2 = ns[k2]
            outward = unit(lateral * (ct + ct2) + fwd * (st + st2))
            pts = [loops[j][k], loops[j][k2], loops[j + 1][k2], loops[j + 1][k]]
            layer.face(pts, material(j, k, outward))
    layer.face(loops[0], material(0, 0, -u))
    layer.face(loops[-1], material(len(rows) - 2, 0, u))


def compose_z(layers: list[Layer]) -> tuple[np.ndarray, np.ndarray]:
    """Merge Layer objects by per-pixel maximum Z-depth."""
    if not layers:
        raise ValueError("compose_z requires at least one layer")
    h, w = layers[0].rgba.shape[:2]
    out_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    out_depth = np.full((h, w), EMPTY, dtype=np.float32)
    for lyr in layers:
        vis = (lyr.rgba[..., 3] > 0) & (lyr.depth >= out_depth - 1e-4)
        out_rgba[vis] = lyr.rgba[vis]
        out_depth[vis] = lyr.depth[vis]
    return out_rgba, out_depth


def compose(layers: list[Layer]) -> Image.Image:
    rgba, _ = compose_z(layers)
    return Image.fromarray(rgba, mode="RGBA")


def composite_rgba(images: list[Image.Image]) -> Image.Image:
    out = Image.new("RGBA", images[0].size, (0, 0, 0, 0))
    for im in images:
        out.alpha_composite(im)
    return out


# ---------------------------------------------------------------------------
# Rounded geometry and inspection of rendered frames
# ---------------------------------------------------------------------------

def _is_single_color(c) -> bool:
    if isinstance(c, str):
        return True
    if isinstance(c, np.ndarray):
        return c.ndim == 1 and c.shape[0] in (3, 4)
    if isinstance(c, (tuple, list)) and len(c) in (3, 4) and all(isinstance(v, (int, np.integer)) for v in c):
        return True
    return False


def capsule(
    layer: Layer,
    a,
    b,
    r0: float,
    r1: float,
    c_or_palette,
    side=None,
    steps: int = 8,
    end_taper: float = 0.62,
) -> None:
    """Draw a tapered round part between two joints, with a flat color or a shaded ramp."""
    pa = np.asarray(a, dtype=float)
    pb = np.asarray(b, dtype=float)
    d = pb - pa
    dist = float(np.linalg.norm(d))
    if dist < 1e-4:
        r = max(float(r0), float(r1), 0.5)
        pa = pa - UP * r
        pb = pb + UP * r
        u = UP
    else:
        u = d / dist
    if side is None:
        side = UP if abs(float(np.dot(u, UP))) < 0.92 else vec(1.0, 0.0, 0.0)
    rows = [
        (0.0, r0 * end_taper, r0 * end_taper),
        (0.14, r0, r0),
        (0.86, r1, r1),
        (1.0, r1 * end_taper, r1 * end_taper),
    ]
    if _is_single_color(c_or_palette):
        col = color(c_or_palette)
        mat = lambda j, k, n: col
    else:
        pal = list(c_or_palette)
        light = layer.cam.light
        mat = lambda j, k, n: lit(pal, n, light)
    rings(layer, pa, pb, np.asarray(side, dtype=float), rows, mat, steps=steps)


def silhouette(
    source,
    fg: str = "#14141c",
    bg: str = "#e9e9ef",
    floor_y: int | None = None,
    floor_color: str = "#c2c2cc",
) -> Image.Image:
    """Show the supplied pixels' nonzero alpha as a flat shape on an opaque background."""
    if isinstance(source, Layer):
        rgba = source.rgba
    elif isinstance(source, (list, tuple)):
        rgba, _ = compose_z(list(source))
    elif isinstance(source, Image.Image):
        rgba = np.asarray(source.convert("RGBA"))
    else:
        rgba = np.asarray(source)
    h, w = rgba.shape[:2]
    out = np.empty((h, w, 3), dtype=np.uint8)
    out[:, :] = color(bg)[:3]
    if floor_y is not None and 0 <= int(floor_y) < h:
        out[int(floor_y), :] = color(floor_color)[:3]
    out[rgba[..., 3] > 0] = color(fg)[:3]
    return Image.fromarray(out, mode="RGB")


@lru_cache(maxsize=16)
def _label_font(size: int) -> ImageFont.ImageFont:
    for path in (
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def compare_frames(
    first: Image.Image,
    second: Image.Image,
    *,
    scale: int = 1,
    layout: str = "side",
    divider_px: int = 2,
    header: str = "",
    header_px: int = 28,
    second_label: str = "",
) -> Image.Image:
    """Compare two already-matted frames at the same nearest-neighbor scale, side by side or stacked."""
    scale = max(1, int(scale))
    first = first.convert("RGB").resize((first.width * scale, first.height * scale), Image.Resampling.NEAREST)
    second = second.convert("RGB").resize((second.width * scale, second.height * scale), Image.Resampling.NEAREST)
    bar_h = header_px if header else 0
    if layout == "side":
        size = (first.width + divider_px + second.width, bar_h + max(first.height, second.height))
        x, y = first.width + divider_px, bar_h
    else:
        size = (max(first.width, second.width), bar_h + first.height + divider_px + second.height)
        x, y = 0, bar_h + first.height + divider_px
    canvas = Image.new("RGB", size, (28, 26, 34))
    canvas.paste(first, (0, bar_h))
    canvas.paste(second, (x, y))
    if not (header or second_label):
        return canvas
    draw = ImageDraw.Draw(canvas)
    if header:
        font = _label_font(max(12, min(15, header_px - 12)))
        draw.text((10, bar_h // 2), header, fill=(242, 238, 230), font=font, anchor="lm")
    if second_label:
        draw.rectangle([x + 6, y + 5, x + 84, y + 21], fill=(228, 228, 235))
        draw.text((x + 10, y + 13), second_label, fill=(65, 65, 80), font=_label_font(11), anchor="lm")
    return canvas


def blocking_split_frame(
    main_im: Image.Image,
    sil_im: Image.Image,
    header: str = "",
    scale: int = 3,
    layout: str = "stack",
    divider_px: int = 2,
    header_px: int = 28,
    sil_tag: str = "SILHOUETTE",
) -> Image.Image:
    """Keep the positional arguments and panel defaults used by earlier callers."""
    return compare_frames(
        main_im, sil_im, scale=scale, layout=layout, divider_px=divider_px,
        header=header, header_px=header_px, second_label=sil_tag,
    )
