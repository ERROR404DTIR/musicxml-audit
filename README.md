# musicxml-audit

<p align="center"><img src="assets/banner.svg" alt="musicxml-audit animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An offline structural checker for partwise MusicXML scores. It catches common export and hand-editing mistakes before a score is opened in notation software.

## Features
- Checks score-part declarations against actual parts.
- Finds duplicate measure numbers and undeclared part IDs.
- Checks note, backup and forward durations for invalid values.
- Emits a compact JSON report for batch workflows.

## Run
Requires Python 3.9 or newer. No package installation is needed.

```bash
python3 main.py score.musicxml
python3 main.py score.musicxml --json
python3 main.py --self-test
```

## Scope
This is a structural preflight, not a complete MusicXML schema validator or music engraving engine. It accepts partwise scores and preserves the source file unchanged.

## Project layout
```text
musicxml-audit/
├── main.py
├── assets/banner.svg
├── LICENSE
└── .github/workflows/test.yml
```

## Contributing
Run the self-test before opening a pull request. Keep unsupported syntax explicit and report malformed input with actionable errors.

More tools and notes: [error404dt.ir](https://error404dt.ir).
