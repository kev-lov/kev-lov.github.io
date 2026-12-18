# Kevin Loving's website

A small static site for research interests, writing samples, technical projects, and scenic art/fabrication work. The layout keeps a restrained early-web influence through its bordered panels, compact navigation table, and slowly rotating headshot.

## Content

- `about.json` contains profile, research interest, contact, and link information.
- `pages/writings.json` lists writing samples and their PDF paths.
- `pages/projects.json` lists research and technical projects.
- `pages/scenic-art.html` is the scenic art and fabrication portfolio page.

## Updating scenic portfolio images

After adding images to an existing folder under `images/scenic_portfolio`, run
`python3 scripts/sync_scenic_images.py` from the repository root. The script
adds image paths to the matching project in `pages/scenic.json`. It skips files
already listed and reports folders that contain files but do not yet appear in
the JSON. Add a project entry for those folders before syncing their images.
Use `python3 scripts/sync_scenic_images.py --dry-run` to preview the changes.

Open `index.html` through a local static web server so the JSON fetches work correctly.
