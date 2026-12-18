"""Turns an animated case from a browser batch result file into a precomputed animation
for the cross-section: animations/anim_<id>.json and .js, and an entry in animations/anim_list.json.
Usage: python batch_to_anim.py <batch.json> <case_id> <anim_id> "<button label>" "<hover text>" """
import json, os, sys
src, case_id, aid, label, title = sys.argv[1:6]
c = next(c for c in json.load(open(src))['cases'] if c['id'] == case_id)
r = c['run']; r['label'] = c.get('label', label)  # edit the label in the json for the status line
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, 'animations')
json.dump(r, open(os.path.join(A, f'anim_{aid}.json'), 'w'), separators=(',', ':'))
lst = [e for e in json.load(open(os.path.join(A, 'anim_list.json'))) if e['id'] != aid] + [{'id': aid, 'label': label, 'title': title}]
json.dump(lst, open(os.path.join(A, 'anim_list.json'), 'w'), indent=1, ensure_ascii=False)
print(f'anim_{aid}.json', len(r['snapshots']), 'frames. Run make_datajs.py and build_pages.py next.')
