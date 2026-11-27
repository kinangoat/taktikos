"""Pull season stats for the big five leagues from API-Football, a few pages a day.

The free plan allows 100 requests a day, so each run fetches at most BUDGET pages
and remembers where it got to in data/state.json. Once every page is in, pages are
refreshed when they are more than REFRESH_DAYS old.
"""
import json, os, re, sys, time, datetime, urllib.request, urllib.error

KEY = os.environ.get('API_FOOTBALL_KEY', '').strip()
BASE = 'https://v3.football.api-sports.io'
# The league list lives in data/leagues.json so adding one is a one-line change.
LEAGUES = {l['id']: l['name'] for l in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'leagues.json')))['leagues'] if l.get('on')}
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

    # The free plan only serves pages 1 to 3 of any query, so go club by club:
    # each club's squad fits in two or three pages.
    teams = state.setdefault('teams', {})
    for lid in LEAGUES:
        if str(lid) in teams or used >= budget:
            continue
        body = call('/teams', league=lid, season=season)
        err = errors(body)
        if err:
            log(LEAGUES[lid], 'teams error', err)
            continue
        teams[str(lid)] = [{'id': t['team']['id'], 'name': t['team']['name']} for t in body.get('response') or []]
        log(LEAGUES[lid], len(teams[str(lid)]), 'clubs')

    got = state.setdefault('got', {})
    for lid in LEAGUES:
        for t in teams.get(str(lid), []):
            page = 1
            while used < budget:
                k = f"{t['id']}_{page}"
                rec = got.get(k)
                if rec and rec.get('pages') and page > min(rec['pages'], 3):
                    break
                if rec and (now() - datetime.datetime.fromisoformat(rec['at'])).days < REFRESH_DAYS:
                    if page >= min(rec.get('pages') or 1, 3):
                        break
                    page += 1
                    continue
                body = call('/players', team=t['id'], season=season, page=page)
                err = errors(body)
                if err:
                    log(t['name'], 'page', page, 'error', err)
                    break
                pages = body['paging']['total']
                json.dump(body, open(os.path.join(RAW, f'{lid}_{season}_t{t["id"]}_{page}.json'), 'w'))
                got[k] = {'at': now().isoformat(), 'pages': pages}
                if page >= min(pages, 3):
                    break
                page += 1
    total_clubs = sum(len(v) for v in teams.values())
    done_clubs = sum(1 for v in teams.values() for t in v if f"{t['id']}_1" in got)
    log(f'clubs fetched {done_clubs}/{total_clubs}')
    state['progress'] = {'clubs': total_clubs, 'clubs_done': done_clubs}

    state['last_run'] = now().isoformat()
    state['requests_used_last_run'] = used
    json.dump(state, open(STATE, 'w'), indent=1)
    log('requests used', used)


if __name__ == '__main__':
    main()
