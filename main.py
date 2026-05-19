from pathlib import Path
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3
import re
"""
yt-dlp

Files were downloaded with the following naming format. Use this only for soundcloud rips.
Youtube music has better metadata

=> Number - Artist Name - Song Name.mp3

The code reads a dir with mp3 files and extracts:
    => Artist Name
    => Track Title

Saves the metadata using mutagen.easyid3 lib

Stores a report of success/failure in report.txt file in the same dir as the code base


"""

def get_files_in_dir(dir_name:Path, extension:str = "*") -> list[Path]:
    files = list(dir_name.glob(extension))

    return files

def add_artist_name_meta(file_list: list[Path], regex: re) -> None:

    result: list[str] = []

    for file in file_list:
        match = regex.match(file.stem)

        if not match:
            print(f"No matches found for {file}. ")
            result.append(f"Error: {file} \n")
        
        else:
            artist = match.group("artist").strip()
            title = match.group("title").strip()

            audio = MP3(file, ID3=EasyID3)
            
            audio["artist"] = artist
            audio["title"] = title

            audio.save()
            result.append(f"File updated. Artist Name: {artist}, Title: {title}\n")

    with open("report.txt", "w") as file:
        for line in result:
            file.write(line)



if __name__ == "__main__":
    MUSIC_ROOT_FOLDER = Path("~/Music/Likes/").expanduser();
    TRACK_ARTIST_TITLE_REGEX_GROUP = re.compile(r"^(?P<track>\d+)\s+-\s+(?P<artist>.+?)\s+-\s+(?P<title>.+)$")

    file_list: list[Path] = get_files_in_dir(MUSIC_ROOT_FOLDER, '*.mp3')
    add_artist_name_meta(file_list, TRACK_ARTIST_TITLE_REGEX_GROUP)