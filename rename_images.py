"""
将 VLM_Base_Dataset 目录下的所有图片重命名为标准格式：
vlm_img_0001.jpg, vlm_img_0002.jpg, ...
"""
import os
import glob

# 目标目录
TARGET_DIR = r"C:\Users\Administrator\Desktop\VLM_Base_Dataset"

# 支持的图片扩展名（小写即可，Windows 大小写不敏感）
EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")


def main():
    # 收集所有图片文件（用 set 去重，避免 Windows 大小写不敏感导致重复）
    files_set = set()
    for ext in EXTS:
        for pattern in (f"*{ext}", f"*{ext.upper()}"):
            for f in glob.glob(os.path.join(TARGET_DIR, pattern)):
                files_set.add(os.path.realpath(f))

    # 过滤掉已经重命名过的文件（vlm_img_*）
    # 注意：_temp_* 是上次失败的残留，也纳入重命名
    files = sorted(
        f for f in files_set
        if not os.path.basename(f).startswith("vlm_img_")
    )

    total = len(files)
    if total == 0:
        print("没有需要重命名的文件。")
        return

    print(f"找到 {total} 张图片，准备重命名...")

    # 确定零填充宽度（至少 4 位）
    pad_width = max(4, len(str(total)))

    # 以文件修改时间排序，保证稳定的顺序
    files.sort(key=lambda f: os.path.getmtime(f))

    # 直接重命名（因为源文件名是哈希，不会和 vlm_img_ 冲突）
    renamed = []
    for i, old_path in enumerate(files):
        ext = os.path.splitext(old_path)[1].lower()
        new_name = f"vlm_img_{i + 1:0{pad_width}d}{ext}"
        new_path = os.path.join(TARGET_DIR, new_name)
        os.rename(old_path, new_path)
        renamed.append(new_path)

    print(f"完成！已将 {total} 张图片重命名为 vlm_img_0001{ext} ~ vlm_img_{total:0{pad_width}d}{ext}")

    # 打印前后各 5 个确认
    result = sorted(glob.glob(os.path.join(TARGET_DIR, "vlm_img_*")))
    print("\n前 5 个文件：")
    for f in result[:5]:
        print(f"  {os.path.basename(f)}")
    print("  ...")
    print(f"后 5 个文件：")
    for f in result[-5:]:
        print(f"  {os.path.basename(f)}")


if __name__ == "__main__":
    main()
