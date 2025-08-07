import argparse
from src.scrapers.player_scraper import PlayerScraper
from src.scrapers.countries_scraper import CountriesScraper


def main():
    parser = argparse.ArgumentParser(
        description="Main data scraper for vbmetrics."
    )

    parser.add_argument(
        '--players',
        action='store_true',
        help="Starts scraper for Paris 2024 volleyball players data from Wikipedia."
    )

    parser.add_argument(
        '--countries',
        action='store_true',
        help="Start scraper to get countries data."
    )

    args = parser.parse_args()

    if args.players:
        print("Player scraper starts working...")
        scraper = PlayerScraper()
        scraper.run()
    if args.countries:
        print("Countries scraper starts working...")
        scraper = CountriesScraper()
        scraper.run()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
