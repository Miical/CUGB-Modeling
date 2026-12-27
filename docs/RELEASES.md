# Distributing CUGB-Modeling

**Miical** · version 1.0.0 · [Project metadata](../PROJECT.json) · [Terms and credits](../THIRD_PARTY_NOTICES.md)

## Repository and downloads

The repository contains everything needed to rebuild the Blender campus. Production media live outside Git. No Git LFS setup, access token, package service or network connection is needed to use a supplied checkout and asset set.

The [asset inventory](assets.json) binds the five public downloads to the internal `SHA256SUMS` file. The four large files can also be used individually. The ZIP contains the remaining offline kit, including the edit, audio sources, stems, documentation and verification scripts. Keep the separate licenses alongside the materials they cover.

1. With a verified local `release/` and a fresh destination, run `python3 -B tools/release.py pack --output dist`. Packing checks the full file list, then reads the completed ZIP back and verifies its contents.
2. Compare `dist/assets.json` with `docs/assets.json`. For a new edition, review and commit its own generated inventory alongside the matching source. ZIP compressor versions may change archive bytes.
3. Run `python3 -B tools/test_release.py`, `python3 -B tools/check_repository.py --release release` and `python3 -B tools/release.py verify --assets dist`. Run `python3 -B release/src/survey/delivery.py --decode` for the complete media check.
4. In a fresh checkout, test `python3 -B tools/release.py restore --assets dist --output release`. The program checks the assets against the checkout before extraction and refuses to overwrite an existing destination.
5. A publisher can attach the five files in `dist/`, plus `SHA256SUMS` and `assets.json`, to the matching version tag. Each file fits the [individual release asset limit](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases). Keep downloaded files in their original byte form.

The five large downloads are sufficient with a matching checkout. The verifier also checks `assets.json` and `SHA256SUMS` when present. Keep the outer checksums in the download directory. The ZIP includes a separate manifest for the reconstructed project.

For a low-space local verification, `--link-large` shares the four large files by hard link on one filesystem. Treat linked copies as read-only. Use the default copy mode when editing or transferring work.

## Before publishing

- Review `git status --short` and `git ls-files`. The root allowlist omits production directories, local logs, caches and configuration. Git contains the scene inputs, including the prepared cloud field and original font licenses.
- Stage intended files and run `python3 -B tools/check_repository.py`. The source archive without Git data accepts `--archive`. The checks include relative documentation links, the evidence index, syntax, source size and a limited offline detector for private configuration.
- For an additional scan, run `gitleaks git --redact=100 --no-banner .` locally and review findings before publishing. Automated scans can miss secrets. Keep access credentials outside this project.
- Use `git archive` to distribute source only. Upload release assets separately. The tools do not create repositories, push commits or publish a release.

Checksums detect changes relative to the selected checkout. Verify the origin of that checkout before relying on its inventory.
