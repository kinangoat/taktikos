"""Pull season stats for the big five leagues from API-Football, a few pages a day.

The free plan allows 100 requests a day, so each run fetches at most BUDGET pages
and remembers where it got to in data/state.json. Once every page is in, pages are
refreshed when they are more than REFRESH_DAYS old.
"""
import json, os, re, sys, time, datetime, urllib.request, urllib.error

KEY = os.environ.get('API_FOOTBALL_KEY', '').strip()
BASE = 'https://v3.football.api-sports.io'
LEAGUES = {39: 'Premier League', 140: 'La Liga', 135: 'Serie A', 78: 'Bundesliga', 61: 'Ligue 1'}
BUDGET = int(os.environ.get('BUDGET', '90'))
REFRESH_DAYS = 6
GAP = 6.5  # seconds between calls, to stay under the free plan's per-minute limit
ROOT = os.path.join(os.path.dirname(__file__), '..', 'data')
RAW = os.path.join(ROOT, 'raw')
STATE = os.path.join(ROOT, 'state.json')
LOG = []
used = 0


def log(*a):
    line = ' '.join(str(x) for x in a)
    print(line, flush=True)
    LOG.append(line)


def call(path, **params):
    global used
    q = '&'.join(f'{k}={v}' for k, v in params.items())
    req = urllib.request.Request(f'{BASE}{path}?{q}', headers={'x-apisports-key': KEY})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                body = json.load(r)
            break
        except urllib.error.HTTPError as e:
            log('HTTP', e.code, path, q)
            if e.code == 429:
                time.sleep(65)
                continue
            raise
    used += 1
    time.sleep(GAP)
    return body


def errors(body):
    e = body.get('errors')
    if not e:
        return ''
    return json.dumps(e) if not isinstance(e, str) else e


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def main():
    if not KEY:
        sys.exit('API_FOOTBALL_KEY is not set')
    os.makedirs(RAW, exist_ok=True)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}

    st = call('/status')
    acct = st.get('response') or {}
    if isinstance(acct, dict) and acct.get('requests'):
        rq = acct['requests']
        left = rq.get('limit_day', 100) - rq.get('current', 0)
        log('plan', (acct.get('subscription') or {}).get('plan'), 'requests left today', left)
        budget = max(0, min(BUDGET, left - 3))
    else:
        log('status', errors(st))
        budget = BUDGET

    # Work out the season: the one running now, or the newest the plan allows.
    season = state.get('season')
    if not season:
        t = now()
        season = t.year if t.month >= 7 else t.year - 1
        probe = call('/players', league=39, season=season, page=1)
        err = errors(probe)
        if err:
            log('season', season, 'refused:', err)
            years = [int(y) for y in re.findall(r'(20\d\d)', err)]
            if not years:
                sys.exit('Could not work out an allowed season: ' + err)
            state['season_wanted'] = season
            season = max(years)
            state['plan_note'] = err
        else:
            json.dump(probe, open(os.path.join(RAW, f'39_{season}_1.json'), 'w'))
            state.setdefault('leagues', {}).setdefault('39', {'pages': probe['paging']['total'], 'got': {}})['got']['1'] = now().isoformat()
        state['season'] = season
        log('using season', season)

    leagues = state.setdefault('leagues', {})
    for lid in LEAGUES:
        L = leagues.setdefault(str(lid), {'pages': None, 'got': {}})
        page = 1
        while True:
            if used >= budget:
                break
            total = L['pages']
            if total and page > total:
                break
            got = L['got'].get(str(page))
            if got and (now() - datetime.datetime.fromisoformat(got)).days < REFRESH_DAYS:
                page += 1
                continue
            body = call('/players', league=lid, season=season, page=page)
            err = errors(body)
            if err:
                log(LEAGUES[lid], 'page', page, 'error', err)
                break
            L['pages'] = body['paging']['total']
            json.dump(body, open(os.path.join(RAW, f'{lid}_{season}_{page}.json'), 'w'))
            L['got'][str(page)] = now().isoformat()
            page += 1
        done = sum(1 for p in range(1, (L['pages'] or 0) + 1) if str(p) in L['got'])
        log(LEAGUES[lid], f'{done}/{L["pages"]} pages')

    state['last_run'] = now().isoformat()
    state['requests_used_last_run'] = used
    json.dump(state, open(STATE, 'w'), indent=1)
    log('requests used', used)


if __name__ == '__main__':
    main()
