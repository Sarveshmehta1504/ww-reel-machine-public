"""Prepare upscaled cels, RIFE-interpolated action sequences, IS-Net cutouts, and atmospheric noise."""
import json
import runpy
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import onnxruntime as rt
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parent
STACK = ROOT.parents[1] / "tools" / "creative_stack"
ART = ROOT / "art"
STUDIO = ROOT / "studio"
STUDIO.mkdir(parents=True, exist_ok=True)

sys.path[:0] = [str(STACK / p) for p in ["ComfyUI", "Practical-RIFE", "rife426", "ToonCrafter"]]
from comfy.utils import common_upscale  # noqa: E402
from train_log.RIFE_HDv3 import Model  # noqa: E402

resize_numpy_image = runpy.run_path(str(STACK / "ToonCrafter/utils/utils.py"))["resize_numpy_image"]

torch.set_grad_enabled(False)
torch.set_num_threads(4)
device = "mps" if torch.backends.mps.is_available() else "cpu"

print("Loading RIFE 4.26 + waifu2x + IS-Net on", device, flush=True)
rife = Model()
rife.load_model(str(STACK / "rife426/train_log"), -1)
rife.eval()
rife.flownet.to(device)

w2x_model = json.loads((STACK / "waifu2x/models/vgg_7/art_y/scale2.0x_model.json").read_text())
w2x_layers = [(torch.tensor(l["weight"], device=device), torch.tensor(l["bias"], device=device)) for l in w2x_model]

opts = rt.SessionOptions()
opts.intra_op_num_threads = 4
isnet = rt.InferenceSession(str(STACK / "isnetis.onnx"), opts, providers=["CPUExecutionProvider"])


def waifu2x_bgr(bgr: np.ndarray, scale: float = 2.0) -> np.ndarray:
    """Apply waifu2x VGG-7 art_y luma enhancement at target scale."""
    h, w = bgr.shape[:2]
    tw, th = int(round(w * scale)), int(round(h * scale))
    t = torch.from_numpy(bgr.transpose(2, 0, 1).copy())[None].float() / 255.0
    b = common_upscale(t, tw, th, "bicubic", "disabled")
    rgb = b[0].permute(1, 2, 0).clamp(0, 1).contiguous().numpy()
    yc = cv.cvtColor(rgb, cv.COLOR_BGR2YCrCb)
    src = F.pad(torch.tensor(yc[:, :, 0])[None, None], (7, 7, 7, 7), mode="replicate")
    for offset in range(0, len(rgb), 256):
        v = src[:, :, offset : offset + 270].to(device)
        for k, (weights, bias) in enumerate(w2x_layers):
            v = F.conv2d(v, weights, bias)
            if k < len(w2x_layers) - 1:
                v = F.leaky_relu(v, 0.1)
        yc[offset : offset + 256, :, 0] = v[0, 0].cpu().numpy()
    out = np.clip(cv.cvtColor(yc, cv.COLOR_YCrCb2BGR) * 255.0 + 0.5, 0, 255).astype("uint8")
    return out


def isnet_cutout(bgr: np.ndarray) -> np.ndarray:
    """Return BGRA image with clean IS-Net foreground alpha matte."""
    rgb = cv.resize(bgr, (1024, 1024))[:, :, ::-1].transpose(2, 0, 1)[None].astype("float32") / 255.0
    mask = isnet.run(None, {isnet.get_inputs()[0].name: rgb})[0][0, 0]
    alpha = cv.resize((mask.clip(0, 1) * 255).astype("uint8"), (bgr.shape[1], bgr.shape[0]))
    return np.dstack([bgr, alpha])


def crop_grid_4x2(path: Path) -> list[np.ndarray]:
    im = cv.imread(str(path))
    assert im is not None, f"Missing {path}"
    cols = [(4, 330), (341, 667), (677, 1003), (1014, 1340)]
    rows = [(4, 372), (384, 752)]
    cells = []
    for y0, y1 in rows:
        for x0, x1 in cols:
            cells.append(im[y0:y1, x0:x1].copy())
    return cells


def crop_grid_4x1(path: Path) -> list[np.ndarray]:
    im = cv.imread(str(path))
    assert im is not None, f"Missing {path}"
    cols = [(4, 330), (341, 667), (677, 1003), (1014, 1340)]
    return [im[4:752, x0:x1].copy() for x0, x1 in cols]


def interpolate_seq(name: str, frames_bgr: list[np.ndarray], substeps: int = 4, target_w: int = 672, target_h: int = 768) -> None:
    """Run RIFE interpolation + waifu2x sharpening across a 4-keyframe pose sequence."""
    # RIFE requires multiples of 64
    rw, rh = 320, 384
    tensors = []
    for cell in frames_bgr:
        t = torch.from_numpy(cell.transpose(2, 0, 1).copy())[None].float().to(device) / 255.0
        t = common_upscale(t, rw, rh, "bicubic", "disabled").clamp(0, 1)
        tensors.append(t)

    idx_out = 0
    for k in range(len(tensors) - 1):
        for s in range(substeps):
            out_path = STUDIO / f"{name}-{idx_out:02d}.jpg"
            if not out_path.exists():
                if s == 0:
                    ten = tensors[k]
                else:
                    ten = rife.inference(tensors[k], tensors[k + 1], s / substeps)
                arr = (ten[0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255.0 + 0.5).astype("uint8")
                up = waifu2x_bgr(arr, scale=2.0)
                up = cv.resize(up, (target_w, target_h), interpolation=cv.INTER_CUBIC)
                cv.imwrite(str(out_path), up, [cv.IMWRITE_JPEG_QUALITY, 96])
            idx_out += 1
    # Final keyframe
    out_path = STUDIO / f"{name}-{idx_out:02d}.jpg"
    if not out_path.exists():
        arr = (tensors[-1][0].permute(1, 2, 0).clamp(0, 1).cpu().numpy() * 255.0 + 0.5).astype("uint8")
        up = waifu2x_bgr(arr, scale=2.0)
        up = cv.resize(up, (target_w, target_h), interpolation=cv.INTER_CUBIC)
        cv.imwrite(str(out_path), up, [cv.IMWRITE_JPEG_QUALITY, 96])
    print(f"Sequence {name}: {idx_out + 1} RIFE+waifu2x frames ready", flush=True)


def main():
    # 1. Process 4-column master_cast panels
    cast_panels = crop_grid_4x1(ART / "master_cast.jpg")
    for label, panel in zip(["leo_ref", "maya_ref", "milo_ref", "goal_panel"], cast_panels):
        up = waifu2x_bgr(panel, scale=2.0)
        cv.imwrite(str(STUDIO / f"{label}.jpg"), up, [cv.IMWRITE_JPEG_QUALITY, 97])
        if label != "goal_panel":
            cut = isnet_cutout(up)
            cv.imwrite(str(STUDIO / f"{label}_cut.png"), cut)
        else:
            # Inpaint out the foreground ball in goal_panel bottom-right so we have a clean sunlit gym + goal plate!
            mask = np.zeros(up.shape[:2], dtype=np.uint8)
            h, w = up.shape[:2]
            cv.circle(mask, (int(w * 0.67), int(h * 0.78)), int(w * 0.24), 255, -1)
            clean_bg = cv.inpaint(up, mask, 12, cv.INPAINT_TELEA)
            cv.imwrite(str(STUDIO / "gym_goal_bg.jpg"), clean_bg, [cv.IMWRITE_JPEG_QUALITY, 97])

    # 2. Upscale arena_wide
    arena = cv.imread(str(ART / "arena_wide.jpg"))
    arena_up = waifu2x_bgr(arena, scale=1.5)
    arena_up = cv.resize(arena_up, (1080, 1920), interpolation=cv.INTER_CUBIC)
    cv.imwrite(str(STUDIO / "arena_wide.jpg"), arena_up, [cv.IMWRITE_JPEG_QUALITY, 97])
    # Also save IS-Net matte of arena_wide characters so we can layer speed lines / ball behind/around!
    arena_cut = isnet_cutout(arena_up)
    cv.imwrite(str(STUDIO / "arena_chars_cut.png"), arena_cut)

    # 3. RIFE sequences for maya_volley (top=volley, bottom=stance)
    mv_cells = crop_grid_4x2(ART / "maya_volley.jpg")
    interpolate_seq("volley", mv_cells[:4], substeps=4)
    interpolate_seq("stance", mv_cells[4:], substeps=4)
    # Save cutout of Maya's fierce front stance (panel 7) for reaction/giggle closeups
    stance_end = waifu2x_bgr(mv_cells[7], scale=2.0)
    cv.imwrite(str(STUDIO / "maya_stance_cut.png"), isnet_cutout(stance_end))

    # 4. RIFE sequences for defeat_baby (top=defeat, bottom=baby)
    db_cells = crop_grid_4x2(ART / "defeat_baby.jpg")
    interpolate_seq("defeat", db_cells[:4], substeps=4)
    interpolate_seq("baby", db_cells[4:], substeps=4)
    # Save cutout of Leo + Milo finale panel
    cv.imwrite(str(STUDIO / "finale_cut.png"), isnet_cutout(waifu2x_bgr(db_cells[7], scale=2.0)))

    # 5. Atmospheric drifting film noise (528 frames @ 90x160)
    atm_path = STUDIO / "atmosphere.raw"
    n_frames = 528
    rng = np.random.default_rng(2027)
    base = rng.normal(128, 22, (160, 90)).astype("float32")
    raw = bytearray()
    for f in range(n_frames):
        rolled = np.roll(np.roll(base, f // 2, axis=0), -(f // 3), axis=1)
        grain = rolled + rng.normal(0, 6, (160, 90))
        raw.extend(np.clip(grain, 0, 255).astype("uint8").tobytes())
    atm_path.write_bytes(bytes(raw))
    print("Wrote atmosphere.raw:", len(raw), "bytes")


if __name__ == "__main__":
    main()
