# The 100-card pool for the Branch B table (job 1, Dec 4 check-in).
# Reads data/cards-branch-b.json (made by branchb_pool.py) and writes branch-b/js/pool-b.js, a plain module the table
# loads behind its "Card pool" switch, so the table needs no fetch and the claude.ai copy works too.
# Usage: python3 tools/cards/branchb_table_pool.py
#
# When Cam's own cards replace the placeholder forces, change data/cards-branch-b.json (or the script that makes it)
# and run this again: the table reads each card's name, pips, rarity, back name, back pips, back text and flip-back.
# A back text the engine doesn't know yet still flips the card (its pips change) and says so in the log.
import json

ROOT = __file__.rsplit('/', 3)[0]
SRC = json.load(open(ROOT + '/data/cards-branch-b.json'))

rows = []
for c in SRC['cards']:
    if c.get('meta'):
        rows.append({'no': c['no'], 'n': c['name'], 'r': c['rarity'], 'meta': True, 't': c.get('text', '')})
        continue
    b = c['back']
    rows.append({
        'no': c['no'], 'n': c['name'], 'r': c['rarity'], 'p': c['front']['pips'],
        'b': b['name'], 'bp': b['pips'], 't': b['text'], 'd': b.get('duration') or '',
        'fb': bool(b.get('flipsBack')), 'away': bool(c.get('blocker')), 'ft': c['front'].get('text', ''),
    })

out = ['// Made by tools/cards/branchb_table_pool.py from data/cards-branch-b.json. Don\'t edit by hand: change the pool and',
       '// run the script again. The forces are placeholders until Cam designs his own (Nov 25).',
       f'// {SRC["pass"]}',
       'export const POOL = [']
out += ['  ' + json.dumps(r, ensure_ascii=False) + ',' for r in rows]
out.append('];')
open(ROOT + '/branch-b/js/pool-b.js', 'w').write('\n'.join(out) + '\n')
print(f'{len(rows)} cards -> branch-b/js/pool-b.js')
