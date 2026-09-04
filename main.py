from pathlib import Path
import re

from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3NoHeaderError


"""
SoundCloud MP3 metadata fixer.

Files are expected to have been downloaded using this naming format:

    Number - Artist Name - Song Name.mp3

Example:

    005 - Back To The Phuture - Recoil - Want (Architect Steppa).mp3

The script:

1. Reads MP3 files from MUSIC_ROOT_FOLDER.
2. Extracts the artist and title from the filename.
3. Writes Artist and Title to the MP3 ID3 metadata.
4. Writes success/failure information to report.txt.

This is mainly intended for SoundCloud rips.
YouTube Music usually provides better metadata directly through yt-dlp.


Dependencies
------------

Python:

    uv add mutagen

For downloading/converting music:

    winget install ffmpeg

yt-dlp:

    https://github.com/yt-dlp/yt-dlp#installation


Example yt-dlp command
----------------------

.\yt-dlp.exe -x --audio-format mp3 --audio-quality 0 `
  --embed-thumbnail `
  --convert-thumbnails jpg `
  --add-metadata `
  --parse-metadata "%(artist)s:%(meta_artist)s" `
  --parse-metadata "%(title)s:%(meta_title)s" `
  --parse-metadata "%(album)s:%(meta_album)s" `
  --sleep-interval 3 `
  --max-sleep-interval 8 `
  --retries 10 `
  --retry-sleep 5 `
  -o "youtubeMusicSoundCloud2/%(playlist_index)s - %(uploader)s - %(title)s.%(ext)s" `
  "PLAYLIST_URL"
"""


TRACK_ARTIST_TITLE_PATTERN = re.compile(
    r"^(?P<track>\d+)\s+-\s+(?P<artist>.+?)\s+-\s+(?P<title>.+)$"
)


def get_files_in_dir(
    dir_name: Path,
    pattern: str = "*.mp3",
) -> list[Path]:
    return sorted(dir_name.glob(pattern))


def update_metadata(
    file: Path,
    artist: str,
    title: str,
) -> None:
    try:
        tags = EasyID3(file)

    except ID3NoHeaderError:
        # File has no ID3 metadata at all yet.
        tags = EasyID3()
        tags.save(file)

        tags = EasyID3(file)

    tags["artist"] = artist
    tags["title"] = title
    tags.save()


def add_artist_name_meta(
    file_list: list[Path],
    pattern: re.Pattern[str],
) -> None:

    results: list[str] = []

    for file in file_list:
        match = pattern.match(file.stem)

        if not match:
            message = f"ERROR | Filename does not match expected format | {file.name}"

            print(message)
            results.append(message)
            continue

        artist = match.group("artist").strip()
        title = match.group("title").strip()

        try:
            update_metadata(
                file=file,
                artist=artist,
                title=title,
            )

            message = (
                f"OK | Artist: {artist} | "
                f"Title: {title} | "
                f"File: {file.name}"
            )

        except Exception as error:
            message = f"ERROR | {file.name} | {error}"

        print(message)
        results.append(message)

    report_path = Path(__file__).with_name("report.txt")

    report_path.write_text(
        "\n".join(results) + "\n",
        encoding="utf-8",
    )

    print()
    print(f"Report written to: {report_path}")


if __name__ == "__main__":
    MUSIC_ROOT_FOLDER = Path("~/Music/Likes").expanduser()

    if not MUSIC_ROOT_FOLDER.is_dir():
        raise FileNotFoundError(
            f"Music directory does not exist: {MUSIC_ROOT_FOLDER}"
        )

    file_list = get_files_in_dir(
        MUSIC_ROOT_FOLDER,
        "*.mp3",
    )

    print(f"Found {len(file_list)} MP3 files.")
    print()

    add_artist_name_meta(
        file_list,
        TRACK_ARTIST_TITLE_PATTERN,
    )
