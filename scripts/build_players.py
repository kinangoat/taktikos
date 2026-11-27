"""Turn the raw API-Football pages into the player file the site reads.

Keeps attackers and midfielders with at least 900 league minutes, works out per-90
rates, then ranks each rate within the player's own league (0 to 100).
Writes data/players.json and lib/players-real.js (window.TKR).
"""
import glob, json, os, datetime

ROOT = os.path.join(os.path.dirname(__file__), '..')
RAW = os.path.join(ROOT, 'data', 'raw')
LEAGUES = {39: 'Premier League', 140: 'La Liga', 135: 'Serie A', 78: 'Bundesliga', 61: 'Ligue 1'}
MIN_MINUTES = 900

# The ten stats the site uses, in the site's order.
METRICS = ['Goals', 'Shots', 'Key passes', 'Assists', 'Dribbles', 'Fouls drawn',
           'Pass acc.', 'Duels won', 'Duel win %', 'Tackles']


def n(x):
    try:
        return float(x or 0)
    except (TypeError, ValueError):
        return 0.0


def rates(s):
    m = n(s['games']['minutes'])
    p90 = lambda v: n(v) * 90 / m
    duels_t, duels_w = n(s['duels']['total']), n(s['duels']['won'])
    return [
        p90(s['goals']['total']),
        p90(s['shots']['total']),
        p90(s['passes']['key']),
        p90(s['goals']['assists']),
        p90(s['dribbles']['success']),
        p90(s['fouls']['drawn']),
        n(s['passes']['accuracy']),
        p90(duels_w),
        (duels_w / duels_t * 100) if duels_t >= 30 else None,
        p90(n(s['tackles']['total']) + n(s['tackles']['interceptions'])),
    ]


def age(pl):
    if pl.get('age'):
        return int(pl['age'])
    b = (pl.get('birth') or {}).get('date')
    if not b:
        return None
    d = datetime.date.fromisoformat(b)
    t = datetime.date.today()
    return t.year - d.year - ((t.month, t.day) < (d.month, d.day))


def main():
    players = {}
    for f in sorted(glob.glob(os.path.join(RAW, '*.json'))):
        lid = int(os.path.basename(f).split('_')[0])
        body = json.load(open(f))
        for row in body.get('response') or []:
            pl = row['player']
            for s in row.get('statistics') or []:
                if (s.get('league') or {}).get('id') != lid:
                    continue
                pos = s['games'].get('position')
                mins = n(s['games']['minutes'])
                if pos not in ('Attacker', 'Midfielder') or mins < MIN_MINUTES:
                    continue
                key = (pl['id'], lid)
                old = players.get(key)
                if old and old['min'] >= mins:
                    continue
                players[key] = {
                    'id': pl['id'], 'n': pl.get('name') or f"{pl.get('firstname','')} {pl.get('lastname','')}".strip(),
                    'club': s['team']['name'], 'lg': LEAGUES[lid], 'pos': pos, 'a': age(pl),
                    'nat': pl.get('nationality'), 'min': int(mins), 'apps': int(n(s['games'].get('appearences'))),
                    'g': int(n(s['goals']['total'])), 'as': int(n(s['goals']['assists'])),
                    'rating': round(n(s['games'].get('rating')), 2) or None,
                    'raw': rates(s),
                }
    rows = list(players.values())
    # percentile of each rate within the player's league
    for lg in set(r['lg'] for r in rows):
        group = [r for r in rows if r['lg'] == lg]
        for k in range(len(METRICS)):
            vals = sorted(r['raw'][k] for r in group if r['raw'][k] is not None)
            for r in group:
                v = r['raw'][k]
                if v is None or not vals:
                    r.setdefault('p', [None] * len(METRICS))[k] = 50
                    continue
                below = sum(1 for x in vals if x < v)
                equal = sum(1 for x in vals if x == v)
                r.setdefault('p', [None] * len(METRICS))[k] = max(1, min(99, round((below + equal / 2) / len(vals) * 100)))
    for r in rows:
        r['raw'] = [round(x, 3) if x is not None else None for x in r['raw']]
    rows.sort(key=lambda r: (r['lg'], r['n']))
    out = {
        'built': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes'),
        'season': (json.load(open(os.path.join(ROOT, 'data', 'state.json'))).get('season')
                   if os.path.exists(os.path.join(ROOT, 'data', 'state.json')) else None),
        'metrics': METRICS, 'min_minutes': MIN_MINUTES,
        'count': len(rows), 'by_league': {lg: sum(1 for r in rows if r['lg'] == lg) for lg in LEAGUES.values()},
        'players': rows,
    }
    os.makedirs(os.path.join(ROOT, 'lib'), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, 'data', 'players.json'), 'w'), separators=(',', ':'))
    open(os.path.join(ROOT, 'lib', 'players-real.js'), 'w').write('window.TKR=' + json.dumps(out, separators=(',', ':')) + ';\n')
    print('players', len(rows), out['by_league'])


if __name__ == '__main__':
    main()
