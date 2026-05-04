from pathlib import Path
import argparse
import textwrap


def write_file(path: Path, content: str, overwrite: bool = False) -> None:
    if path.exists() and not overwrite:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding="utf-8")


def create_month_structure(base: Path, year: int, month: int) -> None:
    ym = f"{month:02d}"

    folders = [
        base / "data" / "raw" / str(year) / ym,
        base / "data" / "processed" / str(year) / ym,
        base / "data" / "curated" / str(year) / ym,
        base / "output" / str(year) / ym,
        base / "logs" / str(year) / ym,
    ]

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)

    write_file(
        base / "data" / "raw" / str(year) / ym / "_meta.json",
        f"""
        {{
          "year": {year},
          "month": "{ym}",
          "status": "created",
          "source": "QAD"
        }}
        """,
    )


def create_project_structure(base_path: str, year: int, month: int) -> None:
    base = Path(base_path).resolve()
    base.mkdir(parents=True, exist_ok=True)

    folders = [
        base / "config",
        base / "scripts",
        base / "mappings",
        base / "templates",
        base / "temp",
        base / "data" / "warehouse",
    ]

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)

    create_month_structure(base, year, month)

    write_file(
        base / ".env",
        """
        BASE_PATH=.
        CURRENT_YEAR=2026
        CURRENT_MONTH=01

        QAD_URL=https://hsio.qad.com/clouderp/#/view/webshell/home
        DOWNLOAD_DIR=data/raw
        OUTPUT_DIR=output

        HEADLESS=false
        """,
    )

    write_file(
        base / "requirements.txt",
        """
        python-dotenv
        pydantic
        polars
        duckdb
        pyarrow
        openpyxl
        xlwings
        playwright
        """,
    )

    write_file(
        base / "README.md",
        """
        # Monthly Financial Automation

        Pipeline:

        1. Download QAD reports
        2. Store untouched files in `data/raw/YYYY/MM`
        3. Transform into Parquet under `data/processed/YYYY/MM`
        4. Build curated reporting datasets
        5. Generate Excel reports from templates
        6. Save final reports under `output/YYYY/MM`

        Run:

        ```bash
        python main.py --year 2026 --month 1
        ```
        """,
    )

    write_file(
        base / "config" / "settings.py",
        """
        from pathlib import Path
        from pydantic import BaseModel, Field
        from dotenv import load_dotenv
        import os


        class Settings(BaseModel):
            base_path: Path = Field(default=Path("."))
            data_dir: Path = Field(default=Path("data"))
            raw_dir: Path = Field(default=Path("data/raw"))
            processed_dir: Path = Field(default=Path("data/processed"))
            curated_dir: Path = Field(default=Path("data/curated"))
            mappings_dir: Path = Field(default=Path("mappings"))
            templates_dir: Path = Field(default=Path("templates"))
            output_dir: Path = Field(default=Path("output"))
            logs_dir: Path = Field(default=Path("logs"))
            warehouse_path: Path = Field(default=Path("data/warehouse/finance.duckdb"))


        def load_settings() -> Settings:
            load_dotenv()

            base_path = Path(os.getenv("BASE_PATH", ".")).resolve()

            return Settings(
                base_path=base_path,
                data_dir=base_path / "data",
                raw_dir=base_path / "data" / "raw",
                processed_dir=base_path / "data" / "processed",
                curated_dir=base_path / "data" / "curated",
                mappings_dir=base_path / "mappings",
                templates_dir=base_path / "templates",
                output_dir=base_path / "output",
                logs_dir=base_path / "logs",
                warehouse_path=base_path / "data" / "warehouse" / "finance.duckdb",
            )
        """,
    )

    write_file(
        base / "main.py",
        """
        import argparse
        from scripts.pipeline import run_monthly_pipeline


        def main():
            parser = argparse.ArgumentParser()
            parser.add_argument("--year", type=int, required=True)
            parser.add_argument("--month", type=int, required=True)
            args = parser.parse_args()

            run_monthly_pipeline(args.year, args.month)


        if __name__ == "__main__":
            main()
        """,
    )

    write_file(
        base / "scripts" / "pipeline.py",
        """
        from config.settings import load_settings
        from scripts.download_qad import download_qad_reports
        from scripts.transform_data import transform_month_data
        from scripts.generate_reports import generate_monthly_reports


        def run_monthly_pipeline(year: int, month: int) -> None:
            settings = load_settings()
            month_str = f"{month:02d}"

            raw_month_dir = settings.raw_dir / str(year) / month_str
            processed_month_dir = settings.processed_dir / str(year) / month_str
            curated_month_dir = settings.curated_dir / str(year) / month_str
            output_month_dir = settings.output_dir / str(year) / month_str
            log_month_dir = settings.logs_dir / str(year) / month_str

            for folder in [
                raw_month_dir,
                processed_month_dir,
                curated_month_dir,
                output_month_dir,
                log_month_dir,
            ]:
                folder.mkdir(parents=True, exist_ok=True)

            print(f"Running monthly pipeline for {year}-{month_str}")

            download_qad_reports(settings, year, month)
            transform_month_data(settings, year, month)
            generate_monthly_reports(settings, year, month)

            print("Pipeline completed.")
        """,
    )

    write_file(
        base / "scripts" / "download_qad.py",
        """
        def download_qad_reports(settings, year: int, month: int) -> None:
            month_str = f"{month:02d}"
            raw_dir = settings.raw_dir / str(year) / month_str

            print(f"Download step: saving QAD files to {raw_dir}")

            # TODO:
            # 1. Open QAD using Playwright
            # 2. Download revenue report
            # 3. Download backlog report
            # 4. Download GL transaction report
            # 5. Save files like:
            #    revenue_YYYY_MM.xlsx
            #    backlog_YYYY_MM.xlsx
            #    gl_transaction_YYYY_MM.xlsx

            # Placeholder files
            for name in ["revenue", "backlog", "gl_transaction"]:
                placeholder = raw_dir / f"{name}_{year}_{month_str}.placeholder"
                placeholder.write_text("Replace this with real QAD download.\\n", encoding="utf-8")
        """,
    )

    write_file(
        base / "scripts" / "transform_data.py",
        """
        import duckdb


        def transform_month_data(settings, year: int, month: int) -> None:
            month_str = f"{month:02d}"

            raw_dir = settings.raw_dir / str(year) / month_str
            processed_dir = settings.processed_dir / str(year) / month_str
            curated_dir = settings.curated_dir / str(year) / month_str

            print(f"Transform step: reading from {raw_dir}")
            print(f"Writing processed data to {processed_dir}")

            con = duckdb.connect(str(settings.warehouse_path))

            # TODO:
            # Replace placeholders with real CSV/XLSX ingestion.
            #
            # Example once files are CSV:
            #
            # con.execute(\"\"\"
            #     CREATE OR REPLACE TABLE revenue AS
            #     SELECT *
            #     FROM read_csv_auto(?)
            # \"\"\", [str(raw_dir / f"revenue_{year}_{month_str}.csv")])
            #
            # con.execute(\"\"\"
            #     COPY revenue TO ? (FORMAT PARQUET)
            # \"\"\", [str(processed_dir / f"revenue_{year}_{month_str}.parquet")])

            (processed_dir / f"revenue_{year}_{month_str}.parquet").touch()
            (processed_dir / f"backlog_{year}_{month_str}.parquet").touch()
            (processed_dir / f"gl_transaction_{year}_{month_str}.parquet").touch()
            (curated_dir / f"financial_summary_{year}_{month_str}.parquet").touch()

            con.close()
        """,
    )

    write_file(
        base / "scripts" / "generate_reports.py",
        """
        import shutil


        def generate_monthly_reports(settings, year: int, month: int) -> None:
            month_str = f"{month:02d}"

            template = settings.templates_dir / "financial_report_template.xlsx"
            output = settings.output_dir / str(year) / month_str / f"financial_report_{year}_{month_str}.xlsx"

            print(f"Report step: generating {output}")

            if template.exists():
                shutil.copy(template, output)
            else:
                output.write_text(
                    "Placeholder report. Add financial_report_template.xlsx to templates/.\\n",
                    encoding="utf-8",
                )

            # TODO:
            # Use xlwings here:
            # 1. Open copied template
            # 2. Paste processed data
            # 3. Refresh pivots
            # 4. Set latest month filter
            # 5. Save workbook
        """,
    )

    write_file(
        base / "mappings" / "README.md",
        """
        # Mapping Tables

        Keep stable business mappings here.

        Recommended files:

        - customer_mapping.xlsx
        - product_mapping.xlsx
        - account_mapping.xlsx
        - region_mapping.xlsx
        - site_mapping.xlsx

        Do not store monthly transaction data here.
        """,
    )

    write_file(
        base / "templates" / "README.md",
        """
        # Excel Templates

        Store report templates here.

        Rules:

        - Never overwrite templates directly.
        - Copy templates to `output/YYYY/MM/`.
        - Update copied files only.
        """,
    )

    print(f"Created starter repo at: {base}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base_path", help="Base folder where repo structure should be created",required=False)
    parser.add_argument("--year", type=int, required=False)
    parser.add_argument("--month", type=int, required=False)

    args = parser.parse_args()
    args.base_path = r"C:\Users\snehac\OneDrive - Amphenol HSIO\Documents\python"
    args.year = 2026
    args.month = 5


    create_project_structure(args.base_path, 2026, 5)