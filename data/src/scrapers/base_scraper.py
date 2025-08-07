from abc import ABC, abstractmethod
import pandas as pd


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    Defines interface (run method) and provides save functionality.
    """

    @abstractmethod
    def run(self):
        """
        Main method to start scraper.
        Must be implemented in each child class.
        """
        pass

    def save_to_csv(self, data_list: list, filename: str):
        """
        Ready-to-use method to save list of dictionaries to CSV file.
        """
        if not data_list:
            print("Warning - no data to save")
            return
        
        print(f"Saving data to {filename}...")

        try:
            df = pd.DataFrame(data_list)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"Data saved successfully to {filename}!")
        except Exception as e:
            print(f"Error while saving data to CSV file - {e}")
        
        print("=============================================================")
