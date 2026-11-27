# Restore and resume

Clone the tagged repository and list the optional downloads:

```sh
git clone --single-branch --branch research-2026-11-27-r1 https://github.com/1GeV/quoridor-research.git
cd quoridor-research
python restore-assets.py --list
```

The g4 replay, opening coverage audits and Lean theorem sources are in the
checkout. The [release](https://github.com/1GeV/quoridor-research/releases/tag/research-2026-11-27)
holds five large certificate streams and a ZIP of other historical evidence.
The manifest records the destination and SHA-256 of every file. Plan for
roughly 10 GB of temporary disk space for a full restoration.
`restore-assets.py` downloads and verifies the archives, then extracts and
checks the result. A `tar` implementation supporting Zstandard is required
for the five large streams. On systems where archives have already been
downloaded, pass their directory with `--asset-dir`.

```sh
python restore-assets.py
python restore-assets.py --only research-evidence.zip
```

If release downloads time out, use the [Git mirror](https://github.com/1GeV/quoridor-research/tree/proof-assets)
for the same six archives. From the source checkout:

```sh
git clone --depth 1 --single-branch --branch proof-assets https://github.com/1GeV/quoridor-research.git ../quoridor-research-data
python restore-assets.py --asset-dir ../quoridor-research-data
```

Use `--only` when working on one front. Names in the table below identify
the associated summaries. The small summaries and proof source are stored
under `research/ongoing`.

| Archive | Summary used by its checker |
| --- | --- |
| slice-c7-vb5-h4-family-certificate-proof.tar.zst | slice-c7-vb5-h4-family-certificate.json.proof-summary.json |
| slice-c4-early-vb5-root-certificate-proof.tar.zst | slice-c4-early-vb5-root-certificate.json.proof-summary.json |
| slice-c4-family-certificate-proof.tar.zst | slice-c4-family-certificate.json.proof-summary.json |
| slice-c4-bottom-up-4-certificate-proof.tar.zst | slice-c4-bottom-up-4-certificate.json.proof-summary.json |
| slice-c7-va6-va8-prep-Vc5-proof.tar.zst | slice-c7-va6-va8-prep-Vc5.json.proof-summary.json |
| research-evidence.zip | See its entry list in [proof-assets.json](proof-assets.json). |

For example, to replay the Va8, Va6, Vc5 certificate in the western
transposition study on Windows with the .NET Framework C# compiler:

```sh
cd research/ongoing
python -B slice-native-replay.py --summary slice-c7-va6-va8-prep-Vc5.json.proof-summary.json --certificate slice-c7-va6-va8-prep-Vc5.json.proof.jsonl
```

The [western transposition report](research/ongoing/frontier-roof-western-transpositions.md)
shows how this certificate contributes to the predecessor coverage.
Older study notes record exploratory measurements, unresolved searches and
dependencies between certificates. The curated snapshot omits private game
data, transient logs and browser state, third-party opponent software, and
obsolete training tensors. Some exploratory commands refer to local
experiment inputs. Start from the verified checkpoints and supplied fixtures.
