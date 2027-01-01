"""Public Crossref title search. Print JSON lines, without reading notebook files."""
import argparse
from datetime import date, timedelta
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

TERMS = """ферросплавы ферросплавов ферросилиций ферросилиция ферромарганец
силикомарганец феррохром феррованадий феррониобий силикокальций
ferroalloys ferroalloy ferrosilicon ferromanganese silicomanganese ferrochrome
ferrochromium ferrovanadium ferroniobium ferromolybdenum ferroboron""".split()

def fetch(params):
    url = 'https://api.crossref.org/works?' + urlencode(params)
    for attempt in range(3):
        time.sleep(1 if not attempt else 4 ** attempt)
        try:
            with urlopen(Request(url, headers={'User-Agent':'FerroNews/1.0'}), timeout=18) as r:
                return json.load(r)['message']
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            if exc.headers.get('Retry-After','').isdigit():
                delay = int(exc.headers['Retry-After'])
                if delay > 90:
                    raise
                time.sleep(delay)

def emit(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=date.fromisoformat)
    parser.add_argument('--end', type=date.fromisoformat, default=date.today())
    parser.add_argument('--term', action='append')
    args = parser.parse_args()
    start = args.start or args.end - timedelta(days=89)
    if start > args.end:
        parser.error('start > end')
    seen = set()
    for term in args.term or TERMS:
        params = {'query.title':term, 'rows':100, 'cursor':'*',
                  'filter':f'type:journal-article,from-pub-date:{start},until-pub-date:{args.end}'}
        count = 0
        try:
            while True:
                data = fetch(params)
                items = data['items']
                count += len(items)
                for item in items:
                    doi = item['DOI'].lower()
                    if doi in seen:
                        continue
                    seen.add(doi)
                    dates = {key:item[key]['date-parts'][0] for key in
                             ('published-online','published-print','published') if key in item}
                    emit(doi=doi, title=item.get('title'), journal=item.get('container-title'),
                         dates=dates, term=term, first_author=(item.get('author') or [{}])[0].get('family'))
                if len(items) < params['rows'] or count >= data['total-results']:
                    break
                if count >= 5000 or not data.get('next-cursor'):
                    raise ValueError('incomplete pagination; split date range')
                params['cursor'] = data['next-cursor']
            emit(term=term, retrieved=count, total=data['total-results'], status='ok')
        except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
            emit(term=term, status='incomplete', retrieved=count, error=str(exc))
            if isinstance(exc, HTTPError) and exc.code in (403,429):
                emit(status='stopped', reason='access or rate limit')
                return
    emit(unique=len(seen), start=str(start), end=str(args.end))

if __name__ == '__main__':
    main()
