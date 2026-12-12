# -*- coding: utf-8 -*-
"""立绘标准化 / 合规体检。

本项目的**唯一立绘标准**（所有角色一视同仁，不按角色单独调位置）：

    立绘 portrait   1080 x 1440  RGBA 透明底，人物「脚底」落在 y=1394，头顶落在 y=127
    出战 back       960 x 1400  RGBA 透明底，同一比例（头顶 8.82%，脚底 96.81%）
    头像 avatar     256 x 256   由标准化后的立绘按**固定窗口**裁出（不各裁各的）

只要素材符合标准，代码里就只有一套缩放 / 裁切参数；
素材不合规时**改素材**，而不是给某个角色单独调 zoom / yoffset。

用法：
    python tools/asset_frame.py                 # 体检 + 写 game/data/asset_manifest.json
    python tools/asset_frame.py --fix           # 归一化素材（原图备份到 images/_original/）
    python tools/asset_frame.py --fix --avatar  # 连同头像一起按固定窗口重裁
    python tools/asset_frame.py elin            # 只处理某个角色
"""

from __future__ import print_function

import io
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
CHARS = os.path.join(GAME, "characters")
MANIFEST = os.path.join(GAME, "data", "asset_manifest.json")

# ---- 标准（与 game/scripts/01_assets.rpy 的 CHAR_ART 完全一致）----
STD_PORTRAIT = (1080, 1440)
STD_BACK = (960, 1400)
STD_AVATAR = (256, 256)

BAND_TOP = 0.0882          # 头顶：127 / 1440
BAND_BOTTOM = 0.9681       # 脚底：1394 / 1440
AVATAR_BOX = (0.3056, 0.0694, 0.3889)   # 头像窗口：左 x、上 y、边长（相对立绘画布）

TOL = 8                    # 合规容差（像素）


def load_im(path):
    from PIL import Image
    return Image.open(path).convert("RGBA")


def alpha_bbox(im, thr=16):
    """人物实际占位。先用阈值把「边缘噪点」（alpha 1~2 的灰尘像素）当透明，
    否则整张图会被算满，判断头顶/脚底就全错了。"""
    a = im.split()[3]
    if a.getextrema()[0] >= thr:
        return (0, 0) + im.size
    return a.point(lambda v: 255 if v >= thr else 0).getbbox()


def band_of(canvas):
    """画布 -> (头顶 y, 脚底 y)，按统一比例算"""
    return int(round(canvas[1] * BAND_TOP)), int(round(canvas[1] * BAND_BOTTOM))


def plan(bbox, canvas, subject):
    """给出把人物塞进标准位置所需的 (缩放, 目标框左上角 x, y)。

    规则只有一条：**等比缩放到「头顶—脚底」正好等于标准跨度，水平居中、脚底贴标准线**。
    所有人共用这条规则，所以谁也不需要单独调。
    """
    top, bottom = band_of(canvas)
    span = bottom - top
    bw, bh = max(1, bbox[2] - bbox[0]), max(1, bbox[3] - bbox[1])
    scale = span / float(bh)
    # 太宽的动作（张开手臂）先按宽度收一档，免得横向出画
    max_w = canvas[0] * (0.94 if subject == "back" else 0.86)
    if bw * scale > max_w:
        scale = max_w / float(bw)
    nw, nh = max(1, int(round(bw * scale))), max(1, int(round(bh * scale)))
    x = int(round((canvas[0] - nw) / 2.0))
    y = bottom - nh
    return scale, x, y, nw, nh


def check(path, subject):
    """体检一张图，返回 (info_dict, 问题列表)"""
    try:
        im = load_im(path)
    except Exception as e:
        return None, ["打不开：%s" % e]
    canvas = STD_PORTRAIT if subject == "portrait" else STD_BACK
    problems = []
    if im.size != canvas:
        problems.append("画布 %dx%d 不是标准 %dx%d" % (im.size[0], im.size[1], canvas[0], canvas[1]))
    bb = alpha_bbox(im)
    if not bb:
        return dict(canvas=list(im.size), bbox=None), ["整张全透明，没有人物"]
    if bb == (0, 0) + im.size:
        problems.append("没有透明底（整张不透明），立绘需要抠图")
    top, bottom = band_of(canvas)
    if bb[1] <= 3:
        problems.append("头顶顶到画布上边缘（被裁掉了）")
    if bb[3] >= canvas[1] - 3:
        problems.append("脚（或裙摆）贴到画布下边缘（被裁掉了）")
    if abs(bb[1] - top) > TOL:
        problems.append("头顶 y=%d，标准 %d（差 %+d）" % (bb[1], top, bb[1] - top))
    if abs(bb[3] - bottom) > TOL:
        problems.append("脚底 y=%d，标准 %d（差 %+d）" % (bb[3], bottom, bb[3] - bottom))
    cx, ccx = (bb[0] + bb[2]) / 2.0, canvas[0] / 2.0
    if abs(cx - ccx) > 14:
        problems.append("水平中心 x=%.0f，标准 %.0f（偏 %+.0f）" % (cx, ccx, cx - ccx))
    scale, x, y, nw, nh = plan(bb, canvas, subject)
    info = dict(canvas=list(im.size), bbox=list(bb), scale=round(scale, 4),
                target=[x, y, nw, nh], ok=not problems)
    return info, problems


def fit_image(im, subject):
    """把人物塞进标准位（等比缩放 + 水平居中 + 脚底贴标准线），返回新画布"""
    canvas = STD_PORTRAIT if subject == "portrait" else STD_BACK
    bb = alpha_bbox(im)
    if not bb:
        return None
    scale, x, y, nw, nh = plan(bb, canvas, subject)
    fig = im.crop(bb).resize((nw, nh), 1)   # 1 == Image.LANCZOS
    from PIL import Image
    out = Image.new("RGBA", canvas, (0, 0, 0, 0))
    out.paste(fig, (x, y), fig)
    return out


def normalize_path(src, dst, subject):
    """按标准重排后另存（导入新角色时用：源文件不动，产物直接合规）"""
    out = fit_image(load_im(src), subject)
    if out is None:
        return False
    out.save(dst)
    return True


def normalize(path, subject, backup_dir):
    """把一张图按标准重排（等比缩放 + 居中 + 脚底贴标准线），原图先备份"""
    im = load_im(path)
    canvas = STD_PORTRAIT if subject == "portrait" else STD_BACK
    bb = alpha_bbox(im)
    if not bb:
        return False
    if im.size == canvas and _is_std(bb, canvas):
        return False                      # 已经合规，不动它
    if backup_dir:
        if not os.path.isdir(backup_dir):
            os.makedirs(backup_dir)
        bak = os.path.join(backup_dir, os.path.basename(path))
        if not os.path.isfile(bak):
            shutil.copyfile(path, bak)
    out = fit_image(im, subject)
    if out is None:
        return False
    out.save(path)
    return True


def _is_std(bb, canvas):
    top, bottom = band_of(canvas)
    cx = (bb[0] + bb[2]) / 2.0
    return (abs(bb[1] - top) <= 3 and abs(bb[3] - bottom) <= 3
            and abs(cx - canvas[0] / 2.0) <= 6)


def make_avatar(portrait_path, avatar_path):
    """头像按固定窗口从（标准化后的）立绘裁：所有人同一块位置"""
    im = load_im(portrait_path)
    w, h = im.size
    side = int(round(w * AVATAR_BOX[2] * (1440.0 / h)))
    left = int(round(w * AVATAR_BOX[0]))
    top = int(round(h * AVATAR_BOX[1]))
    side = min(side, w - left, h - top)
    im.crop((left, top, left + side, top + side)).resize(STD_AVATAR, 1).save(avatar_path)
    return True


def subjects(cid):
    """一个角色目录下的图：(路径, 类型)；类型 = portrait / back / avatar"""
    d = os.path.join(CHARS, cid, "images")
    if not os.path.isdir(d):
        return []
    out = []
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if not f.lower().endswith(".png"):
            continue
        if f == "avatar.png":
            out.append((p, "avatar"))
        elif f.endswith("_back.png") or "_back_" in f:
            out.append((p, "back"))
        else:
            out.append((p, "portrait"))
    return out


def main(argv):
    chars = [a for a in argv[1:] if not a.startswith("--")]
    fix = "--fix" in argv
    avatar = "--avatar" in argv
    if not os.path.isdir(CHARS):
        raise SystemExit("找不到 characters 目录：%s" % CHARS)
    chars = chars or sorted([d for d in os.listdir(CHARS)
                            if os.path.isdir(os.path.join(CHARS, d)) and not d.startswith("_")])

    manifest, bad = {}, 0
    print("标准：立绘 %dx%d / 出战 %dx%d / 头像 %dx%d，头顶 %.2f%%，脚底 %.2f%%\n"
          % (STD_PORTRAIT + STD_BACK + STD_AVATAR + (BAND_TOP * 100, BAND_BOTTOM * 100)))
    for cid in chars:
        rows = subjects(cid)
        if not rows:
            continue
        print("[%s]" % cid)
        for path, kind in rows:
            rel = os.path.relpath(path, GAME).replace("\\", "/")
            if kind == "avatar":
                im = load_im(path)
                bb = alpha_bbox(im)
                ok = im.size == STD_AVATAR and bool(bb)
                manifest[rel] = dict(kind="avatar", canvas=list(im.size), ok=ok)
                print("  %-6s %-42s %-11s %s" % ("头像", rel, "%dx%d" % im.size,
                                                "OK" if ok else "画布应为 256x256"))
                if not ok:
                    bad += 1
                continue
            info, problems = check(path, kind)
            if info is None:
                print("  !! %s %s" % (rel, problems[0]))
                bad += 1
                continue
            manifest[rel] = dict(kind=kind, **info)
            if problems:
                bad += 1
            label = "立绘" if kind == "portrait" else "出战"
            print("  %-6s %-42s %-11s %s" % (label, rel, "%dx%d" % tuple(info["canvas"]),
                                            "OK" if not problems else "需修："))
            for p in problems:
                print("         - %s" % p)
            if fix and problems:
                if normalize(path, kind, os.path.join(CHARS, cid, "images", "_original")):
                    print("         ~ 已按标准归一化（原图备份在 images/_original/）")
            if avatar and kind == "portrait" and path.endswith("_normal.png"):
                av = os.path.join(CHARS, cid, "images", "avatar.png")
                make_avatar(path, av)
                print("         ~ 头像已按固定窗口重裁：%s" % os.path.relpath(av, GAME))
        print("")

    with io.open(MANIFEST, "w", encoding="utf-8") as f:
        f.write(json.dumps(constrained(manifest), ensure_ascii=False, indent=1))
    print("清单已写入 %s" % os.path.relpath(MANIFEST, ROOT))
    print("不合规 %d 张。%s" % (bad, "" if (fix or not bad) else "加 --fix 归一化，加 --avatar 重裁头像。"))
    return 0 if (not bad or fix) else 1


def constrained(manifest):
    """按路径排序，读起来稳定"""
    return dict(sorted(manifest.items()))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
