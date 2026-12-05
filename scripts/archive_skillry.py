"""Archive public Skillry Opus showcase entries supplied on the command line."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit


class Entry(HTMLParser):
    def __init__(self):
        super().__init__()
        self.prompt = []
        self.in_prompt = False
        self.finished_prompt = False
        self.videos = []
        self.posts = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "pre" and not self.finished_prompt:
            self.in_prompt = True
        elif tag == "video":
            self.videos.append(attr.get("src", ""))
        elif tag == "a" and re.fullmatch(r"https://x\.com/[\w]+/status/\d+", attr.get("href") or ""):
            self.posts.append(attr["href"])
        elif tag == "br" and self.in_prompt:
            self.prompt.append("\n")

    def handle_endtag(self, tag):
        if tag == "pre" and self.in_prompt:
            self.in_prompt = False
            self.finished_prompt = True

    def handle_data(self, data):
        if self.in_prompt:
            self.prompt.append(data)


def checksum(path):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def archive(url, destination):
    parsed = urlsplit(url)
    match = re.fullmatch(r"/ai-videos/opus-5-5/([a-z0-9-]+)/?", parsed.path)
    if parsed.scheme != "https" or parsed.netloc != "skillry.dev" or not match:
        raise ValueError("Expected a public Skillry Opus 5.5 case URL.")
    slug = match.group(1)
    source = f"https://skillry.dev/ai-videos/opus-5-5/{slug}"
    output = destination / slug
    if output.exists():
        record = json.loads((output / "source.json").read_text(encoding="utf-8"))
        if (record["source"] == source and record["sha256"] == checksum(output / "original.mp4")
                and record["prompt_sha256"] == checksum(output / "prompt.txt")):
            print("Verified existing:", output)
            return
        raise ValueError(f"Existing archive differs: {output}")

    curl = ["curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
            "--proto-redir", "=https", "--max-time", "180", "--retry", "2"]
    entry = Entry()
    entry.feed(subprocess.check_output(curl + [source]).decode("utf-8"))
    entry.close()
    media = f"https://media.skillry.dev/opus-5-5/{slug}/original.mp4"
    prompt = "".join(entry.prompt).strip()
    if media not in entry.videos or not prompt:
        raise ValueError("The original video or the visible prompt could not be identified.")
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        video = stage / "original.mp4"
        subprocess.run(curl + ["--output", str(video), media], check=True)
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                         "format=duration:stream=codec_type,width,height", "-of", "json", str(video)]))
        if not any(s["codec_type"] == "video" for s in info.get("streams", [])):
            raise ValueError("The downloaded file has no video stream.")
        prompt_file = stage / "prompt.txt"
        prompt_file.write_text(prompt + "\n", encoding="utf-8")
        record = {"source": source, "original": media, "linkedCreatorPost": next(iter(entry.posts), None),
                  "sha256": checksum(video), "prompt_sha256": checksum(prompt_file), "probe": info}
        output.mkdir(parents=True, exist_ok=False)
        # Some archive directories permit new files but deny rename or delete.
        shutil.copyfile(video, output / "original.mp4")
        shutil.copyfile(prompt_file, output / "prompt.txt")
        if checksum(output / "original.mp4") != record["sha256"]:
            raise OSError("Destination checksum mismatch.")
        (output / "source.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print("Archived:", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("urls", nargs="+")
    args = parser.parse_args()
    failed = False
    for url in args.urls:
        try:
            archive(url, args.directory)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            print(f"{url}: {exc}")
            failed = True
    raise SystemExit(int(failed))
