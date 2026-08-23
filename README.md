# pdf-merge

Merge, split, and extract pages from PDF files. Powered by [pypdf](https://pypdf.readthedocs.io/).

## Install

```bash
pip install pypdf
```

## Usage

```bash
# merge several PDFs
python pdf_tools.py merge report.pdf appendix.pdf -o full-report.pdf

# split every 5 pages into separate files
python pdf_tools.py split big-book.pdf --every 5 --out-dir parts/

# split specific ranges only
python pdf_tools.py split big-book.pdf --pages "1-10,15,20-"

# extract chapters 4-6 into their own file
python pdf_tools.py extract book.pdf --pages "45-78" -o ch4-6.pdf
```

## Page-range syntax

| spec | meaning |
|------|---------|
| `5` | page 5 |
| `1-10` | pages 1 through 10 |
| `20-` | page 20 to the end |
| `-5` | start through page 5 |
| `1-3,7,10-` | combined |

## Requirements

Python 3.10+, pypdf.

## License

MIT
