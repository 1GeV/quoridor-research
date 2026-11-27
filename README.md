# Quoridor research data

This branch mirrors the six release archives for `research-2026-11-27`.
It provides a Git transport option for networks that cannot download the
release attachments directly. The source and checkers are on the main branch.

```sh
git clone --branch research-2026-11-27 https://github.com/1GeV/quoridor-research.git
git clone --depth 1 --branch proof-assets https://github.com/1GeV/quoridor-research.git quoridor-research-data
cd quoridor-research
python restore-assets.py --asset-dir ../quoridor-research-data
```

The manifest in the source checkout checks every archive and restored file.
