import argparse
from src.processors.csv_to_api_processor import CsvToApiProcessor


def main():
    parser = argparse.ArgumentParser(
        description="Tool to send data from CSV file to API."
    )

    parser.add_argument(
        '--file',
        required=True,
        help="Path to CSV file with players data."
    )

    parser.add_argument(
        '--api-url',
        default='http://localhost:8000/api/v1/players',
        help="URL address to target API (default - http://localhost:8000/api/v1/players)"
    )

    parser.add_argument(
        '--xlsx',
        action='store_true',
        help="Use to input file in xlsx format."
    )

    args = parser.parse_args()

    processor = CsvToApiProcessor(
        csv_path=args.file, 
        api_url=args.api_url,
        is_xlsx=args.xlsx
    )

    processor.run()


if __name__ == "__main__":
    main()
