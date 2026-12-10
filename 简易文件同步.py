# encoding:utf-8
# by Andy
# v0.1

from pathlib import Path
import hashlib
import shutil
import sys
import os
import msvcrt


# 把可以更改的设置都放在这里
CONFIG = {
    # 每组把 fromLocation 指定的单个文件同步到 toLocation 指定的单个文件
    "syncFiles": [
        {
            "fromLocation": r'C:\Users\30204\Desktop\1.txt',
            "toLocation": r'C:\Users\30204\Desktop\2.txt',
        },
        # 可以继续添加同步组
        # {
        #     "fromLocation": r'D:\资料\另一文件.txt',
        #     "toLocation": r'E:\备份\另一文件.txt',
        # },
    ],
    "makeChoice": False,  # 是否在复制前让用户确认
}


def get_sha1(file_path):
    digest = hashlib.sha1()
    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def doSyncFile(source_location, target_location):
    source_file = Path(source_location).resolve()
    target_file = Path(target_location).resolve()

    if not source_file.is_file():
        raise ValueError(f"源文件不存在或不是文件: {source_file}")
    if target_file.exists() and not target_file.is_file():
        raise ValueError(f"目标路径不是文件: {target_file}")
    if source_file == target_file:
        raise ValueError("源文件和目标文件不能相同。")

    source_sha1 = get_sha1(source_file)
    if target_file.is_file():
        if get_sha1(target_file) == source_sha1:
            print("SHA1相同，跳过复制。")
            print(f"  源文件: {source_file}")
            print(f"  目标文件: {target_file}")
            return
        reason = "SHA1不同"
    else:
        reason = "目标文件不存在"

    print(f"\n以下文件需要复制: [{reason}]")
    print(f"  源文件: {source_file}")
    print(f"  目标文件: {target_file}")

    if CONFIG["makeChoice"]:
        answer = input("\n是否执行复制操作？(y/N): ").strip().lower()
        if answer != "y":
            print("已取消操作。")
            return

    if get_sha1(source_file) != source_sha1:
        raise RuntimeError("源文件在确认后发生变化，已停止复制。")

    target_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_file, target_file)
    if get_sha1(target_file) != source_sha1:
        raise OSError("复制后 SHA1 校验失败。")

    print(f"\n已复制: {source_file} -> {target_file}")


def main():
    try:
        sync_files = CONFIG["syncFiles"]
        if not sync_files:
            raise ValueError("请至少配置一组同步文件。")

        for index, file_pair in enumerate(sync_files, start=1):
            print(f"\n=== 同步组 {index}/{len(sync_files)} ===")
            doSyncFile(file_pair["fromLocation"], file_pair["toLocation"])

        print("\n所有同步组处理完成。")
        print("按任意键退出程序，按y键打开目标文件夹: ", end="", flush=True)
        if msvcrt.getch().decode().lower() == "y":
            if len(sync_files) == 1:
                os.startfile(str(Path(sync_files[0]["toLocation"]).resolve().parent))
            else:
                for index, file_pair in enumerate(sync_files, start=1):
                    target_file = Path(file_pair["toLocation"]).resolve()
                    print(f"{index}: {target_file}")
                selection = input("请输入要打开目标文件夹的编号: ").strip()
                if selection.isdigit() and 1 <= int(selection) <= len(sync_files):
                    target_file = Path(sync_files[int(selection) - 1]["toLocation"]).resolve()
                    os.startfile(str(target_file.parent))
                else:
                    print("未打开目标文件夹。")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"同步失败: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
