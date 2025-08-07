import requests
from bs4 import BeautifulSoup

from .base_scraper import BaseScraper


class CountriesScraper(BaseScraper):
    """
    Scraper gathering data about countries.
    """
    def __init__(self):
        self.main_url = "https://developers.google.com/public-data/docs/canonical/countries_csv"

    def _get_headers(self, rows):
        headers = list()
        for row in rows:
            ths = row.find_all('th')
            if len(ths) > 0:
                for th in ths:
                    headers.append(th.contents[0])
                return headers
        return None
    
    def _get_row_data(self, row):
        row_data = list()
        tds = row.find_all('td')
        if len(tds) > 0:
            for td in tds:
                if td.contents:
                    row_data.append(td.contents[0])
        return row_data if len(row_data) > 0 else None

    def _scrape_countries(self):
        print("Gathering countries data...")
        print("=============================================================")
        response = requests.get(self.main_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        rows = soup.find('devsite-content').find('table').find_all('tr')

        data = list()

        try:
            headers = self._get_headers(rows)
            if headers:
                for row in rows:
                    row_data = self._get_row_data(row)
                    if row_data:
                        row_dict = dict()
                        if len(row_data) == 4:
                            for i in range(4):
                                row_dict[headers[i]] = row_data[i]
                            data.append(row_dict)
        except Exception as e:
            print(f"Error processing row - {e}")
        
        return data

    def run(self):
        """
        Main method to start scraping.
        """
        scraped_data = self._scrape_countries()
        self.save_to_csv(scraped_data, 'countries.csv')
