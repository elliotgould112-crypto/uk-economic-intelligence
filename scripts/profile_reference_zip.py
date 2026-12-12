import argparse
from pathlib import Path
from zipfile import ZipFile


def profile_archive(path):
    print("\n" + "=" * 100)
    print("ARCHIVE:", path.name)

    with ZipFile(path) as archive:
        members = [member for member in archive.infolist() if not member.is_dir()]

        print("Files:", len(members))

        print(
            "Compressed size (MiB):",
            round(path.stat().st_size / 1024**2, 2),
        )

        print(
            "Uncompressed size (MiB):",
            round(
                sum(member.file_size for member in members) / 1024**2,
                2,
            ),
        )

        print("\n--- FILE INVENTORY ---")

        for member in members:
            print(f"{member.file_size / 1024**2:10.3f} MiB | {member.filename}")

        print("\n--- CSV HEADER PREVIEWS ---")

        for member in members:
            if not member.filename.lower().endswith(".csv"):
                continue

            print("\nFILE:", member.filename)

            with archive.open(member) as file:
                for _ in range(4):
                    line = file.readline()

                    if not line:
                        break

                    print(
                        line.decode(
                            "utf-8-sig",
                            errors="replace",
                        ).rstrip()[:2000]
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "archives",
        nargs="+",
        type=Path,
    )

    args = parser.parse_args()

    for path in args.archives:
        profile_archive(path)
