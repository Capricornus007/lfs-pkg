"""Publish verified MLFS packages before switching the public indexes."""

from pathlib import Path
from runpy import run_path
import sys


def publish(feed, publisher):
    helper = run_path(publisher)
    digest = helper["digest"]
    packages = sorted(feed.glob("*.pkg.tar.zst"))
    if not packages:
        raise ValueError("No feed packages")

    indexes = [feed / name for name in (
        "mlfs-core.files.tar.zst", "mlfs-core.files", "SHA256SUMS",
        "mlfs-core.db.tar.zst", "mlfs-core.db",
    )]
    expected = {path: (path.stat().st_size, digest(path)) for path in packages + indexes}
    release = helper["Release"]()
    for group in (packages, indexes):
        for path in group:
            release.upload(path)
        release.refresh()
        for path in group:
            if not release.matches(path.name, *expected[path]):
                raise ValueError(f"Release asset did not match the feed: {path.name}")

    print(f"Verified {len(packages)} packages and {len(indexes)} feed files", flush=True)


if __name__ == "__main__":
    publish(Path(sys.argv[1]), sys.argv[2])
