# yt-dlp Downloader

Script simples para baixar vídeos e áudio usando [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Requisitos

- Python 3.8+
- `yt-dlp` (`pip install yt-dlp`)
- `ffmpeg` (necessário para conversões de áudio e GIF)

## Como usar

```bash
python download.py
```

Basta colar o link e escolher o formato.

## Formatos suportados

| Opção | Formato | Tipo   |
|-------|---------|--------|
| 1     | MP4     | Vídeo  |
| 2     | MP3     | Áudio  |
| 3     | MKV     | Vídeo  |
| 4     | FLAC    | Áudio  |
| 5     | WAV     | Áudio  |
| 6     | WEBM    | Vídeo  |
| 7     | GIF     | GIF    |

Os downloads vão para a pasta `downloads/` na mesma pasta do script.
