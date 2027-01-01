"""和文の体裁を整える: 段落内の改行が空白として表示されるのを防ぎ、本文の丸かっこを全角にする。
script / style / svg の中、数式の中、出典の一覧(ul.refs)の中は変更しない。(a) や (1) のような項目ラベルは半角のまま残す。"""
import re, sys
CJK = r'\u3000-\u303f\u3040-\u30ff\u3400-\u9fff\uff00-\uffef'
MATH = re.compile(r'(\$\$.*?\$\$|\$[^$]*\$)', re.S)
LABEL = re.compile(r'\((?:[a-e]|\d)\)')

def parens(text):
    out = []
    for i, part in enumerate(MATH.split(text)):
        if i % 2:            # 数式
            out.append(part); continue
        keep = {}
        def stash(m):
            k = '\x00%d\x00' % len(keep); keep[k] = m.group(0); return k
        part = LABEL.sub(stash, part)
        part = re.sub(r' ?\(', '\uff08', part)
        part = re.sub(r'\) ?', '\uff09', part)
        for k, v in keep.items():
            part = part.replace(k, v)
        out.append(part)
    return ''.join(out)

def prose(seg):
    seg = re.sub(r'(?<=[。、])\n[ \t]*(?=\S)', '', seg)
    seg = re.sub(r'(?<=[%s])\n[ \t]*(?=[%s])' % (CJK, CJK), '', seg)
    return re.sub(r'(?<=>)([^<]+)(?=<)', lambda m: parens(m.group(1)), seg)

for path in sys.argv[1:]:
    src = open(path, encoding='utf-8').read()
    parts = re.split(r'(<script[\s\S]*?</script>|<style[\s\S]*?</style>|<svg[\s\S]*?</svg>|<ul class="refs">[\s\S]*?</ul>)', src)
    new = ''.join(p if i % 2 else prose(p) for i, p in enumerate(parts))
    open(path, 'w', encoding='utf-8').write(new)
    print(path, 'ascii parens left in prose:', len(re.findall(r'[()]', ''.join(MATH.sub('', p) for i, p in enumerate(re.split(r'(<script[\s\S]*?</script>|<style[\s\S]*?</style>|<svg[\s\S]*?</svg>|<ul class="refs">[\s\S]*?</ul>|<[^>]+>)', new)) if i % 2 == 0))))
