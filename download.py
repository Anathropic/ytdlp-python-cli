#!/usr/bin/env python3
import os
import subprocess
import sys
from pathlib import Path

import yt_dlp

OUTPUT_DIR = Path(__file__).parent / "downloads"
OUTPUT_DIR.mkdir(exist_ok=True)

FORMATS = {
    "1": ("mp4", "video"),
    "2": ("mp3", "audio"),
    "3": ("mkv", "video"),
    "4": ("flac", "audio"),
    "5": ("wav", "audio"),
    "6": ("webm", "video"),
    "7": ("gif", "gif"),
}

BROWSERS = {
    "1": "brave",
    "2": "chrome",
    "3": "chromium",
    "4": "edge",
    "5": "firefox",
    "6": "opera",
    "7": "safari",
    "8": "vivaldi",
}


def get_ffmpeg_opts_for_format(fmt: str) -> dict:
    if fmt == "mp3":
        return {"preferredcodec": "mp3", "preferredquality": "192"}
    if fmt == "flac":
        return {"preferredcodec": "flac"}
    if fmt == "wav":
        return {"preferredcodec": "wav"}
    return {}


def merge_to_format(opts: dict, fmt: str):
    if fmt == "mp4":
        opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        opts["merge_output_format"] = "mp4"
    elif fmt == "webm":
        opts["format"] = "bestvideo[ext=webm]+bestaudio[ext=webm]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best"
        opts["merge_output_format"] = "webm"
    elif fmt == "mkv":
        opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        opts["merge_output_format"] = "mp4"
        opts["postprocessors"] = [
            {"key": "FFmpegVideoRemuxer", "preferedformat": "mkv"}
        ]
    elif fmt in ("mp3", "flac", "wav"):
        opts["format"] = "bestaudio/best"
        ffmpeg = get_ffmpeg_opts_for_format(fmt)
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", **ffmpeg},
            {"key": "FFmpegMetadata"},
        ]

def download_video(url: str, fmt: str, cookies_browser: str | None = None):
    out_template = str(OUTPUT_DIR / "%(title)s.%(ext)s")

    if fmt == "gif":
        _download_as_gif(url, out_template, cookies_browser)
        return

    ydl_opts = {
        "outtmpl": out_template,
        "quiet": False,
        "no_warnings": False,
        "ignoreerrors": True,
    }
    if cookies_browser:
        ydl_opts["cookiesfrombrowser"] = (cookies_browser,)
    merge_to_format(ydl_opts, fmt)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if info is None:
            print("\n[ERRO] Falha ao processar o link.")
            return

        title = info.get("title", "desconhecido")
        ext = fmt
        filename = OUTPUT_DIR / f"{title}.{ext}"
        if filename.exists():
            print(f"\n[OK] Download concluído: {filename}")
        else:
            possible = list(OUTPUT_DIR.glob(f"{title}*"))
            if possible:
                print(f"\n[OK] Download concluído: {possible[0]}")
            else:
                print("\n[OK] Download concluído.")


def _download_as_gif(url: str, out_template: str, cookies_browser: str | None = None):
    mp4_template = str(OUTPUT_DIR / "%(title)s_temp.mp4")

    ydl_opts = {
        "outtmpl": mp4_template,
        "format": "best[height<=480]",
        "merge_output_format": "mp4",
        "quiet": False,
    }
    if cookies_browser:
        ydl_opts["cookiesfrombrowser"] = (cookies_browser,)

    print("\n[1/2] Baixando vídeo para converter em GIF...")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if info is None:
            print("\n[ERRO] Falha ao processar o link.")
            return

    mp4_files = sorted(OUTPUT_DIR.glob("*_temp.mp4"), key=os.path.getmtime, reverse=True)
    if not mp4_files:
        print("[ERRO] Arquivo temporário não encontrado.")
        return

    mp4_path = mp4_files[0]
    gif_path = mp4_path.with_suffix(".gif").name.replace("_temp", "")
    gif_full = OUTPUT_DIR / gif_path

    print(f"\n[2/2] Convertendo para GIF: {gif_path}")
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(mp4_path),
            "-vf", "fps=10,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=256[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5",
            str(gif_full),
        ],
        capture_output=True,
        text=True,
    )

    mp4_path.unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"[ERRO] Falha na conversão para GIF:\n{result.stderr}")
        return

    print(f"\n[OK] GIF salvo em: {gif_full}")


def show_menu():
    print("\n" + "=" * 45)
    print("         YT-DLP DOWNLOADER")
    print("=" * 45)
    print()
    url = input("Cole o link do vídeo/música: ").strip()
    if not url:
        print("Link vazio. Encerrando.")
        sys.exit(0)

    print("\nFormatos disponíveis:")
    for num, (name, tipo) in FORMATS.items():
        print(f"  {num}. {name.upper():5s} ({tipo})")

    choice = input("\nEscolha o formato (1-7): ").strip()
    if choice not in FORMATS:
        print("Opção inválida. Encerrando.")
        sys.exit(1)

    fmt, _ = FORMATS[choice]

    cookies_browser = None
    usar_cookies = input("\nUsar cookies de algum navegador? (s/N): ").strip().lower()
    if usar_cookies in ("s", "sim", "y", "yes"):
        print("\nNavegadores disponíveis:")
        for num, name in BROWSERS.items():
            print(f"  {num}. {name}")
        browser_choice = input("\nEscolha o navegador (1-8, Enter = pular): ").strip()
        if browser_choice in BROWSERS:
            cookies_browser = BROWSERS[browser_choice]
            print(f"Usando cookies do {cookies_browser}...")
        elif browser_choice:
            print("Opção inválida. Prosseguindo sem cookies.")

    print(f"\nBaixando como {fmt}...")
    download_video(url, fmt, cookies_browser)


def main():
    try:
        show_menu()
    except KeyboardInterrupt:
        print("\n\nCancelado.")
        sys.exit(0)


if __name__ == "__main__":
    main()
