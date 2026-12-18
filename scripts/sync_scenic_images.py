#!/usr/bin/env python3
"""Sync scenic portfolio image files with pages/scenic.json.

Quick commands (from the repository root)::

    python3 scripts/sync_scenic_images.py --dry-run  # Report missing and unlisted images without editing JSON
    python3 scripts/sync_scenic_images.py            # Apply the reported additions and removals
    git diff -- pages/scenic.json                    # Review the resulting changes
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import quote, unquote


IMAGE_EXTENSIONS = {
    ".avif",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".svg",
    ".webp",
}


def sync(root: Path, dry_run: bool = False) -> int:
    json_path = root / "pages" / "scenic.json"
    image_root = root / "images" / "scenic_portfolio"

    with json_path.open(encoding="utf-8") as file:
        data = json.load(file)

    projects = data.get("scenic")
    if not isinstance(projects, list):
        raise ValueError(f"Expected a 'scenic' array in {json_path}")

    # Map each folder already represented in the JSON to its project entry.
    projects_by_folder: dict[str, dict] = {}
    for project in projects:
        for image in project.get("images", []):
            url = image.get("url", "")
            prefix = "../images/scenic_portfolio/"
            if url.startswith(prefix):
                relative_path = url[len(prefix):].split("?", 1)[0].split("#", 1)[0]
                folder = Path(unquote(relative_path)).parent.as_posix()
                projects_by_folder.setdefault(folder, project)

    if not image_root.is_dir():
        raise FileNotFoundError(f"Scenic image folder not found: {image_root}")

    added_count = 0
    removed_count = 0
    changed = False

    # Remove entries for scenic portfolio image files that have been deleted.
    prefix = "../images/scenic_portfolio/"
    for project in projects:
        kept_images = []
        for image in project.get("images", []):
            url = image.get("url", "")
            if not url.startswith(prefix):
                kept_images.append(image)
                continue

            relative_path = url[len(prefix):].split("?", 1)[0].split("#", 1)[0]
            file_path = image_root / unquote(relative_path)
            if file_path.is_file():
                kept_images.append(image)
                continue

            removed_count += 1
            changed = True
            print(f"Removed missing image {url} from {project.get('show title', project.get('slug', 'project'))}")

        project["images"] = kept_images

    for folder in sorted(path for path in image_root.rglob("*") if path.is_dir()):
        relative_folder = folder.relative_to(image_root).as_posix()
        project = projects_by_folder.get(relative_folder)
        if project is None:
            has_images = any(
                path.is_file()
                and not path.name.startswith(".")
                and path.suffix.lower() in IMAGE_EXTENSIONS
                for path in folder.iterdir()
            )
            if has_images:
                print(f"Folder needs to be added to pages/scenic.json: {folder.relative_to(root)}")
            continue

        known_urls = {image.get("url") for image in project.get("images", [])}
        for file_path in sorted(folder.iterdir()):
            if (
                not file_path.is_file()
                or file_path.name.startswith(".")
                or file_path.suffix.lower() not in IMAGE_EXTENSIONS
            ):
                continue

            relative_file = file_path.relative_to(root / "images").as_posix()
            url = "../images/" + quote(relative_file, safe="/.-_~")
            if url in known_urls:
                continue

            project.setdefault("images", []).append({"url": url})
            known_urls.add(url)
            added_count += 1
            changed = True
            print(f"Added {url} to {project.get('show title', project.get('slug', 'project'))}")

    if changed and not dry_run:
        with json_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

    if dry_run and changed:
        print(f"Dry run complete. {added_count} image(s) would be added and {removed_count} missing image(s) would be removed.")
    elif changed:
        print(f"Synced {json_path.relative_to(root)}. Added {added_count} image(s) and removed {removed_count} missing image(s).")
    else:
        print("No scenic image changes found.")
    return added_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report changes without writing to pages/scenic.json.",
    )
    args = parser.parse_args()
    sync(Path(__file__).resolve().parent.parent, args.dry_run)


if __name__ == "__main__":
    main()
