import json, glob

for p in sorted(glob.glob('projects/er-and-extended-er-features/build/align/[0-9]*.json')):
    sec = p.replace('\\', '/').split('/')[-1].split('.')[0]
    data = json.load(open(p, encoding='utf-8'))
    print(f"=== SEC {sec} (dur={data['audio_dur']:.2f}s) ===")
    for s in data['sentences']:
        print(f"  [{s['i']}] {s['start']:5.2f}s -> {s['end']:5.2f}s: {s['text'][:80]}")
