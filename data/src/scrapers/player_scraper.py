import requests
from bs4 import BeautifulSoup
import time
import re

from .base_scraper import BaseScraper


NATIONALITY = {
    'Canadian': 'CA',
    'French': 'FR',
    'Serbian': 'RS',
    'Slovenian': 'SI',
    'Brazilian': 'BR',
    'Egyptian': 'EG',
    'Italian': 'IT',
    'Polish': 'PL',
    'Argentine': 'AR',
    'German': 'DE',
    'Japanese': 'JP',
    'American': 'US'
}

class PlayerScraper(BaseScraper):
    """
    Scraper gathering data about volleyball players from Wikipedia.
    """
    def __init__(self):
        self.main_url = "https://en.wikipedia.org/wiki/Volleyball_at_the_2024_Summer_Olympics_%E2%80%93_Men%27s_team_rosters"
        self.base_wiki_url = "https://en.wikipedia.org"

    def _get_player_info(self, soup, texts):
        def get_nationality(full_text, first=True):
            if first:
                match = re.match(r"^Nationality(.*)", full_text)
                if match:
                    return NATIONALITY[match.group(1)] if match.group(1) in NATIONALITY else ""
                else:
                    return ""
            else:
                pattern = r'is (?:a|an)\s+([A-Z][a-z]+)'
                findings = re.findall(pattern, full_text, re.IGNORECASE)
                for finding in findings:
                    nation = finding.replace(' ', '')
                    return NATIONALITY[nation] if nation in NATIONALITY else ""
        def get_height_cm(full_text):
            match = re.search(r"Height([\d.]+)", full_text)
            return match.group(1).replace('.', '') if match else ""
        def get_weight_kg(full_text):
            match = re.search(r"Weight([\d.]+)", full_text)
            return match.group(1) if match else ""
        def get_reach_cm(full_text, reach_type):
            match = re.search(fr"{reach_type}([\d.]+)", full_text)
            return match.group(1) if match else ""
        def get_position(full_text):
            match = re.match(r"^Position(.*)", full_text)
            return match.group(1).lower() if match else ""
        
        data = dict()
        
        try:
            rows = soup.find_all('tr')
            data['nationality_code'] = ""
            for row in rows:
                row_text = row.text
                if row.find('th', class_='infobox-above fn'):
                    full_name = row_text.split(' ')
                    data['first_name'] = full_name[0]
                    data['last_name'] = full_name[-1]
                if 'Nationality' in row_text:
                    data['nationality_code'] = get_nationality(row_text)
                if row.find('span', class_='bday'):
                    data['date_of_birth'] = row.find('span', class_='bday').text
                if 'Height' in row_text:
                    data['height_cm'] = get_height_cm(row_text)
                if 'Weight' in row_text:
                    data['weight_kg'] = get_weight_kg(row_text)
                if 'Spike' in row_text:
                    data['spike_reach_cm'] = get_reach_cm(row_text, 'Spike')
                if 'Block' in row_text:
                    data['block_reach_cm'] = get_reach_cm(row_text, 'Block')
                if 'Position' in row_text:
                    data['playing_position'] = get_position(row_text)
            data['dominant_hand'] = "right"
            data['photo_url'] = ""
            data['bio'] = ""
            if data['nationality_code'] == "":
                for text in texts:
                    data['nationality_code'] = get_nationality(text.text, first=False)
                    if data['nationality_code']:
                        break
            return data
        except AttributeError:
            return data

    def _fetch_player_links(self):
        print("=============================================================")
        print("Gathering main Paris 2024 players page:")
        print(f"{self.main_url}")
        print("=============================================================")
        response = requests.get(self.main_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        team_lists = soup.find_all('div', class_='div-col')
        player_links = dict()
        for lst in team_lists:
            for row in lst.find_all('li'):
                link_tag = row.find('a')
                full_link = None
                if link_tag and link_tag.has_attr('href') and 'action=edit' not in link_tag['href']:
                    full_link = self.base_wiki_url + link_tag['href']
                    full_name = link_tag['title'] if link_tag.has_attr('title') else link_tag.contents
                else:
                    full_name = ' '.join(row.text.split(' ')[1:-1])
                if full_name not in player_links:
                    player_links[full_name] = full_link
        print(f"Gathered {len(player_links)} unique player links.")
        print("=============================================================")
        return player_links

    def _scrape_individual_players(self, player_links):
        print("Gathering detail data...")
        print("=============================================================")
        url_list = player_links.values()
        all_players_data = []
        for i, player_url in enumerate(url_list):
        #for i in range(7): # debuging
            player_url = list(url_list)[i]
            try:
                print(f"Processing {i+1}/{len(url_list)}: {player_url}")
                if player_url is None:
                    continue
                player_response = requests.get(player_url)
                player_response.raise_for_status()
                player_soup = BeautifulSoup(player_response.content, 'html.parser')
                infobox = player_soup.find('table', class_='infobox vcard')
                texts = player_soup.find_all('p')
                if infobox:
                    player_data = self._get_player_info(infobox, texts)
                    all_players_data.append(player_data)
                else:
                    print(f"Warning - no infobox on the page ({player_url})")

                time.sleep(0.5)
            except Exception as e:
                print(f"Error processing {player_url}: {e}")
        print("=============================================================")
        return all_players_data

    def run(self):
        """
        Main method to start scraping.
        """
        player_links = self._fetch_player_links()
        scraped_data = self._scrape_individual_players(player_links)
        self.save_to_csv(scraped_data, 'volleyball_players_paris_2024.csv')
