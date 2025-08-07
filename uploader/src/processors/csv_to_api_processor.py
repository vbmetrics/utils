import csv
import requests
import time
import pandas as pd


class CsvToApiProcessor:
    """
    Process CSV file, convert rows to JSON and send to API.
    """
    def __init__(self, csv_path: str, api_url: str, is_xlsx: bool = False):
        self.file_path = csv_path
        self.api_url = api_url
        self.is_xlsx = is_xlsx

    def _read_data(self):
        try:
            if self.is_xlsx:
                df = pd.read_excel(self.file_path)
                return df.to_dict('records')
            else:
                with open(self.file_path, mode='r', encoding='utf-8') as csvfile:
                    reader = csv.DictReader(csvfile)
                    return list(reader)
        except FileNotFoundError:
            print(f"Error - no file in path - {self.file_path}")
            return None
        except Exception as e:
            print(f"Unexpected error reading file - {e}")
            return None

    def _sanitize_row(self, row: dict) -> dict:
        """
        Converts types from JSON (Timestamp, nan) to (string, None).
        """
        clean_row = {}
        for key, value in row.items():
            if isinstance(value, pd.Timestamp):
                clean_row[key] = value.strftime('%Y-%m-%d')
            elif pd.isna(value):
                clean_row[key] = None
            else:
                clean_row[key] = value
        return clean_row

    def run(self):
        """
        Main method to run data load and send.
        """
        print(f"Starting to work on file - {self.file_path}...")

        records = self._read_data()

        if records is None:
            return
        
        print(f"{len(records)} rows found to send.")
        print(f"Target API - {self.api_url}")

        for i, row in enumerate(records):
            clean_row = self._sanitize_row(row)
            print(f"Sending row {i+1}/{len(records)} - {clean_row}")
            try:
                response = requests.post(self.api_url, json=clean_row)
                if response.status_code in [200, 201]:
                    print(f"Success! Status - {response.status_code}, response - {response.text}")
                else:
                    print(f"Error! Status - {response.status_code}, response - {response.text}")
            except requests.exceptions.RequestException as e:
                print(f"Error - failed to connect to API - {e}")
                break
            time.sleep(0.2)
