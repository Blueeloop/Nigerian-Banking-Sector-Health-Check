from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

SOURCES = {
    "cbn_2025_financial_statistics.xlsx": "https://www.cbn.gov.ng/Out/2026/STD/2025%20Statistical%20Bulletin_Financial%20%20SectorF.xlsx",
    "cbn_2025_explanatory_notes.pdf": "https://www.cbn.gov.ng/Out/2026/STD/2025%20Statistical%20Bulletin_Explanatory%20Notes_Final%20(002).pdf",
    "cbn_2026_q2_economic_report.pdf": "https://www.cbn.gov.ng/Out/2026/RSD/Second%20Quarter%202026%20Economic%20Report.pdf",
}


def download(filename: str, url: str) -> None:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=90) as response:
        payload = response.read()
    (RAW / filename).write_bytes(payload)
    print(f"Wrote data/raw/{filename} ({len(payload):,} bytes)")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for filename, url in SOURCES.items():
        download(filename, url)


if __name__ == "__main__":
    main()
