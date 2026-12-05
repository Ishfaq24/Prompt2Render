import json, glob

for fn in sorted(glob.glob('projects/cantilever-beam-3d/build/align/[0-9][0-9].json')):
    d = json.load(open(fn))
    print(f"=== {fn} (total {d['audio_dur']:.2f}s) ===")
    for s in d['sentences']:
        print(f"  [{s['i']}] {s['start']:6.2f}s -> {s['end']:6.2f}s (dur {s['end']-s['start']:5.2f}s): {s['text']}")
