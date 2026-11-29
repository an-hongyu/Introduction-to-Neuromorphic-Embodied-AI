"""Build the exercise section from the live chapters and an authored quiz bank.

Run before `jupyter book build`; run with --post-build afterward, then --check.
Existing chapter prose/exercise lists and the end-of-book solutions remain the
single source for written questions. Generated copies are never hand-edited.
"""
from __future__ import annotations
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import runpy
from html.parser import HTMLParser
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = '/' + os.environ.get('BASE_URL', 'Introduction-to-Neuromorphic-Embodied-AI').strip('/')
# Stable topic id, reader-facing title, lesson stem, solution file, solution heading prefix.
TOPICS = [
 ('ch1', 'Chapter 1 - Neurons and Synapses', '01-neuroscience-background', 'solutions-foundations', 'Chapter 1 '),
 ('ch2', 'Chapter 2 - Computational Models of Neurons', '03-computational-neuron-models', 'solutions-foundations', 'Chapter 2 '),
 ('ch3', 'Chapter 3 - Hebbian Learning and Synaptic Plasticity', '04-hebbian-learning', 'solutions-foundations', 'Chapter 3 '),
 ('ch4', 'Chapter 4 - Spatial Cells and Their Models', '02-spatial-cells', 'solutions-foundations', 'Chapter 4 '),
 ('ch6', 'Chapter 5 - Visual Perception', '06-visual-perception', 'solutions-embodied', 'Chapter 5 '),
 ('ch7', 'Chapter 6 - Inertial Sensing', '07-inertial-sensing', 'solutions-embodied', 'Chapter 6 '),
 ('ch8', 'Chapter 7 - Neural Encoding for LiDAR Sensing', '08-lidar-encoding', 'solutions-embodied', 'Chapter 7 '),
 ('ch9', 'Chapter 8 - Nengo, ROS 2, and Gazebo', '09-nengo-ros-gazebo', 'solutions-embodied', 'Chapter 8 '),
 ('ch10', 'Chapter 9 - Associative Learning Robot', '10-associative-learning-robot', 'solutions-embodied', 'Chapter 9 '),
 ('overview', 'Overview - Embodied AI', '01-introduction', 'solutions-foundations', 'Overview '),
 ('labs', 'Computational Laboratories', 'lif_neuron', 'solutions-laboratories', 'Lab 1 '),
]


def text(path: str | Path) -> str:
    return (ROOT / path).read_text(encoding='utf-8')


def write(path: str, content: str) -> None:
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding='utf-8')


def source_file(stem: str) -> Path:
    if stem in ('lif_neuron', 'place_cells'):
        return Path('notebooks') / f'{stem}.ipynb'
    return Path('chapters') / f'{stem}.md'


def source_markdown(stem: str) -> str:
    path = source_file(stem)
    document = text(path)
    if path.suffix == '.md':
        return document
    notebook = json.loads(document)
    return '\n\n'.join(''.join(cell['source']) for cell in notebook['cells']
                       if cell['cell_type'] == 'markdown')


def section_body(document: str, prefix: str | None = None) -> tuple[str, str]:
    heads = list(re.finditer(r'^## ([^\n]+)\n', document, re.M))
    for i, m in enumerate(heads):
        heading = m.group(1)
        if (prefix and heading.startswith(prefix)) or (prefix is None and re.search(r'\bExercises\b', heading, re.I)):
            end = heads[i+1].start() if i+1 < len(heads) else len(document)
            return heading, document[m.end():end]
    raise ValueError(f'Missing exercise/answer section: {prefix}')


def numbered_items(body: str) -> list[str]:
    matches = list(re.finditer(r'^(\d+)\. ', body, re.M))
    assert [int(m.group(1)) for m in matches] == list(range(1, len(matches)+1)), 'Nonconsecutive exercise numbers'
    result = []
    for i, m in enumerate(matches):
        end = matches[i+1].start() if i+1 < len(matches) else len(body)
        item = body[m.end():end]
        item = re.split(r'^\[Worked solutions\]', item, flags=re.M)[0]
        item = re.sub(r'^\([\w-]+\)=\s*$', '', item, flags=re.M).strip()
        assert item, 'Empty question or answer'
        result.append(item)
    assert result, 'Exercise list is empty'
    return result


def source_group(stem: str, sol: str, prefix: str) -> dict:
    h, body = section_body(source_markdown(stem))
    sh, sb = section_body(text(f'chapters/{sol}.md'), prefix)
    qs, answers = numbered_items(body), numbered_items(sb)
    assert len(qs) == len(answers), (stem, len(qs), len(answers))
    return dict(stem=stem, solution=sol, heading=h, solution_heading=sh, questions=qs, answers=answers)


def groups_for(topic: tuple) -> list[dict]:
    _, _, stem, sol, prefix = topic
    groups = [source_group(stem, sol, prefix)]
    if topic[0] == 'labs':
        groups.append(source_group('place_cells', sol, 'Lab 6 '))
    return groups


def source_for(topic: tuple, section: str) -> str:
    if topic[0] == 'labs' and section.startswith('L6.'):
        return 'place_cells'
    return topic[2]


def source_url(stem: str) -> str:
    path = source_file(stem)
    slug = re.sub(r'^\d+-', '', path.stem.replace('_', '-'))
    return f'{BASE}/{path.parent.as_posix()}/{slug}/'


def relocate(content: str, stem: str) -> str:
    # Relocate only relative Markdown links. Keep formulas and question wording.
    path = source_file(stem)

    def move(match):
        label, url = match.group(1), match.group(2)
        if url.startswith('#'):
            url = f'../{path.as_posix()}{url}'
        elif not re.match(r'(?:[a-z]+:|/|\.\./)', url):
            url = f'../{path.parent.as_posix()}/{url}'
        return '[' + label + '](' + url + ')'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', move, content)


def iframe(topic_id: str, *, adaptive: bool = False) -> str:
    query = f'topic={topic_id}' + ('&mode=adaptive' if adaptive else '')
    label = 'Adaptive chapter practice' if adaptive else 'Interactive practice questions'
    player_id = f'adaptive-player-{topic_id}' if adaptive else f'practice-player-{topic_id}'
    return f'''```{{iframe}} {BASE}/exercise-practice.html?{query}
:label: {player_id}
:class: exercise-playground
:title: {label}
:width: 100%
```'''


def practice_links(topic_id: str) -> str:
    return (f'[Open practice in a full page](/exercise-practice.html?topic={topic_id})'
            ' | [Readable question bank](question-bank.md)')


def add_portal(stem: str, topic_id: str, *, adaptive: bool) -> None:
    path = f'chapters/{stem}.md'
    original = text(path)
    doc = original
    marker = f'<!-- exercise-center:{topic_id} -->'
    heading, body = section_body(doc)
    target = '## ' + heading + '\n'
    anchor = f'(adaptive-practice-{topic_id})='
    if adaptive and anchor not in doc:
        block = f'''{anchor}
## Adaptive chapter practice

Answer two different questions in a row correctly to master a concept. If you miss a question, review a short lesson and try a new one on the same concept.

{iframe(topic_id, adaptive=True)}

[Open adaptive practice in a full page](/exercise-practice.html?topic={topic_id}&mode=adaptive)
'''
        assert doc.count(target + body) == 1
        doc = doc.replace(target + body, (target + body).rstrip() + '\n\n' + block + '\n', 1)
    if marker not in doc:
        portal = f'\n{marker}\n[Interactive questions and expandable worked answers](../exercises/{topic_id}.md) are available in the dedicated exercise section.\n'
        assert doc.count(target) == 1
        doc = doc.replace(target, target + portal, 1)
    if doc != original:
        write(path, doc)


def make_question(row: tuple, topic: tuple, question_id: str, offset: int, sections: dict) -> dict:
    section, kind, prompt, options, explanation = row
    assert len(options) == 4 and len(set(options)) == 4, question_id
    assert kind in ('Concept', 'Calculation', 'Application', 'Practice'), question_id
    assert all(part.strip() for part in (prompt, explanation, *options)), question_id
    stem = source_for(topic, section)
    if stem not in sections:
        source = source_markdown(stem)
        sections[stem] = set(re.findall(r'^#{2,4} (\S+)', source, re.M))
    assert section in sections[stem], (question_id, section)
    displayed = list(options[-offset:]) + list(options[:-offset]) if offset else list(options)
    topic_id = topic[0]
    label = question_id.upper()
    signature_row = row
    if topic_id.startswith('ch'):
        chapter, _, subsection = section.partition('.')
        label = f'CH{chapter}{question_id[len(topic_id):].upper()}'
        # Use the original chapter number in saved answer signatures.
        signature_row = (f'{topic_id[2:]}.{subsection}', *row[1:])
    elif stem == 'place_cells':
        # Keep saved answers for the former Lab 2 place-cell questions.
        signature_row = (section.replace('L6.', 'L2.', 1), *row[1:])
    sig = hashlib.sha256(json.dumps(signature_row, ensure_ascii=True).encode()).hexdigest()[:16]
    return dict(id=question_id, label=label, topic=topic_id, kind=kind, prompt=prompt, options=displayed,
                answer=offset, explanation=explanation, sourceStem=stem, sourceSection=section,
                sourceHref=source_url(stem), sourceLabel=f'Review section {section}', sig=sig)


def adaptive_objectives(topic: tuple, base_questions: list[dict], rows: list[tuple], sections: dict) -> list[dict]:
    tid = topic[0]
    objectives = []
    for key, title, original, lessons, variants in rows:
        assert re.fullmatch(r'[a-z]+(?:-[a-z]+)*', key), (tid, key)
        assert len(lessons) >= 2 and len(set(lessons)) == len(lessons), (tid, key)
        assert all(heading.strip() and body.strip() for heading, body in lessons), (tid, key)
        assert all(1 <= number <= len(base_questions) for number in original), (tid, key)
        questions = [base_questions[number - 1] for number in original]
        for index, (section, prompt, correct, distractors, explanation) in enumerate(variants, 1):
            row = (section, 'Practice', prompt, (correct, *distractors), explanation)
            questions.append(make_question(row, topic, f'{tid}-{key}-{index}', 0, sections))
        assert len(questions) >= 4 and len(variants) >= 2, (tid, key)
        assert len({q['prompt'].strip().casefold() for q in questions}) == len(questions), (tid, key)
        sig_material = [(q['id'], q['sig'], q['answer']) for q in questions]
        sig = hashlib.sha256(json.dumps(sig_material).encode()).hexdigest()[:16]
        objectives.append(dict(id=key, title=title, sig=sig, questions=questions,
                               lessons=[dict(title=heading, body=body) for heading, body in lessons]))
    assert len({objective['id'] for objective in objectives}) == len(objectives), tid
    return objectives


def data_and_groups() -> tuple[dict, dict]:
    rows = runpy.run_path(str(ROOT / 'exercises/question_bank.py'))['QUESTION_ROWS']
    adaptive_rows = runpy.run_path(str(ROOT / 'exercises/adaptive_bank.py'))['OBJECTIVES']
    assert set(rows) == {t[0] for t in TOPICS}
    assert set(adaptive_rows) == {t[0] for t in TOPICS if t[0].startswith('ch')}
    all_questions, metadata, all_groups = [], [], {}
    adaptive, sections = {}, {}
    for ti, t in enumerate(TOPICS):
        tid, title, _, _, _ = t
        groups = groups_for(t)
        all_groups[tid] = groups
        metadata.append(dict(id=tid, title=title, choiceCount=len(rows[tid]), writtenCount=sum(len(g['questions']) for g in groups)))
        topic_questions = [
            make_question(row, t, f'{tid}-{qi:03d}', (qi - 1 + ti) % 4, sections)
            for qi, row in enumerate(rows[tid], 1)
        ]
        all_questions.extend(topic_questions)
        if tid in adaptive_rows:
            adaptive[tid] = adaptive_objectives(t, topic_questions, adaptive_rows[tid], sections)
    assert len(all_questions) == 120
    assert len({q['id'] for q in all_questions}) == 120
    return dict(version=1, base=BASE, home=BASE+'/exercises/', topics=metadata,
                questions=all_questions, adaptive=adaptive), all_groups


def generate() -> None:
    data, groups = data_and_groups()
    count = sum(t['writtenCount'] for t in data['topics'])
    template = text('assets/exercise-practice.template.html')
    assert template.count('__QUESTION_DATA__') == 1
    payload = json.dumps(data, ensure_ascii=True, separators=(',', ':')).replace('</', '<\\/')
    write('assets/exercise-practice.html', template.replace('__QUESTION_DATA__', payload))
    index = f'''---
title: "Exercises & Interactive Questions"
---

Practice the concepts, calculations, and experimental decisions in this book. This section brings together **120 interactive multiple-choice questions** and **{count} original written exercises**, organized by chapter and laboratory.

Select an option for immediate feedback and an explanation. Use **Try again**, **First-try misses / revealed**, or **Shuffle question order** for another pass. Progress is stored only in this browser; this is a self-study tool, not a secure or submitted examination.

## Choose a topic

| Topic | Interactive questions | Original written exercises |
|---|---:|---:|
'''
    for t in data['topics']:
        index += f"| [{t['title']}]({t['id']}.md) | {t['choiceCount']} | {t['writtenCount']} |\n"
    index += ('\n## Start practicing\n\n' + iframe('all') + '\n\n' + practice_links('all') + '\n')
    index += '\n## How the exercise section is organized\n\nThe original chapter-end questions remain available for reading in context. The topic pages here reproduce them directly from the current chapters, with answers drawn from the existing end-of-book solution pages. Open an answer only after trying the problem. Computational experiments still require running the relevant notebook; a reference protocol is not a claimed experimental result.\n\n[Read the complete multiple-choice bank and answer explanations](question-bank.md). The original [foundation solutions](../chapters/solutions-foundations.md), [sensor and robotics solutions](../chapters/solutions-embodied.md), and [laboratory solutions](../chapters/solutions-laboratories.md) remain available.\n'
    write('exercises/index.md', index)
    review = '''---
title: "Question Bank and Explanations"
---

This readable version contains the same 120 questions and answer explanations as the interactive player. Each answer is initially collapsed. These are new self-checks adapted from the book's stated concepts and model assumptions, not additional empirical findings.

[Return to the exercise center](index.md)
'''
    for t in data['topics']:
        tid = t['id']
        adaptive = tid in data['adaptive']
        chapter_link = ''
        if adaptive:
            stem = groups[tid][0]['stem']
            objective_count = len(data['adaptive'][tid])
            chapter_link = (f'[Start adaptive chapter practice](../chapters/{stem}.md#adaptive-practice-{tid})'
                            f' to work through {objective_count} concepts with short lessons and fresh questions.\n\n')
        doc = f'''---
title: "{t['title']} - Exercises"
---

[Exercise center](index.md) | [Readable choice questions](question-bank.md#practice-bank-{tid})

{chapter_link}## Interactive questions

This topic has **{t['choiceCount']} multiple-choice questions**. Choose one option to receive a correctness check, the correct answer, an explanation, and a link to the relevant chapter section.

'''+iframe(tid)+'\n\n'+practice_links(tid)+'\n\n## Original written exercises and worked answers\n\nThese questions and answers are drawn from the existing book. Calculations use the original model conventions. Open-ended experiment questions provide a suggested method rather than invented measurements.\n'
        for gi, group in enumerate(groups[tid], 1):
            stem, sol = group['stem'], group['solution']
            source = source_file(stem)
            doc += f"\n### {group['heading']}\n\n[Read the original context](../{source.as_posix()}) | [Book-end solutions](../chapters/{sol}.md)\n"
            for i, (question, answer) in enumerate(zip(group['questions'], group['answers']), 1):
                doc += f'\n(practice-{tid}-{gi}-written-{i})=\n#### Exercise {i}\n\n'+relocate(question,stem)+'\n\n:::{admonition} Show answer and reasoning\n:class: dropdown\n\n'+relocate(answer,sol)+'\n:::\n'
            if source.suffix == '.md':
                add_portal(stem, tid, adaptive=adaptive)
        write(f'exercises/{tid}.md',doc)
        review += f"\n(practice-bank-{tid})=\n## {t['title']}\n\n[Interactive practice]({tid}.md)\n"
        for q in (q for q in data['questions'] if q['topic']==tid):
            review += f"\n({q['id']}-{q['kind'].lower()})=\n### {q['label']} - {q['kind']}\n\n{q['prompt']}\n\n"
            for letter, option in zip('ABCD',q['options']):
                review += f'- **{letter}.** {option}\n'
            review += '\n:::{admonition} Show answer and explanation\n:class: dropdown\n\n'
            source = source_file(q['sourceStem']).as_posix()
            review += f"**Correct answer: {'ABCD'[q['answer']]}. {q['options'][q['answer']]}**\n\n{q['explanation']}\n\n[Review section {q['sourceSection']}](../{source})\n:::\n"
    write('exercises/question-bank.md', review)
    manifest = dict(interactive_count=120, original_count=count, topics=data['topics'])
    write('exercises/generated-manifest.json',json.dumps(manifest,indent=2)+'\n')
    config=yaml.safe_load(text('myst.yml'))
    static=config['project'].setdefault('static_files',[])
    for path in ['assets/exercise-practice.html', 'assets/exercise-resize.js', 'assets/exercise-adaptive.js']:
        if path not in static:static.append(path)
    toc=config['project']['toc']
    toc[:]=[x for x in toc if x.get('title')!='Exercises & Interactive Questions']
    group=dict(title='Exercises & Interactive Questions',children=[dict(file='exercises/index.md')]+[dict(file=f"exercises/{t['id']}.md") for t in data['topics']]+[dict(file='exercises/question-bank.md')])
    at=next((i for i,x in enumerate(toc) if x.get('title')=='Solutions to Exercises'),len(toc))
    toc.insert(at,group)
    write('myst.yml',yaml.safe_dump(config,sort_keys=False,allow_unicode=True))
    home=text('index.md')
    if '<!-- exercise-center-home -->' not in home:
        marker='## Citation'
        assert marker in home
        home=home.replace(marker,'<!-- exercise-center-home -->\n## Exercises and interactive questions\n\n[Open the exercise center](exercises/index.md) for 120 interactive multiple-choice questions, immediate feedback and explanations, and the original chapter and laboratory exercises with expandable worked answers.\n\n'+marker,1)
        write('index.md',home)
    print(f'Generated exercise center: 120 interactive questions, {count} original questions/answers, {len(data["topics"])} topic pages.')


class Headings(HTMLParser):
    def __init__(self):
        super().__init__(); self.heads=[]; self.active=None; self.parts=[]; self.ids=set(); self.details=0; self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag in ('h1','h2','h3','h4'):
            self.active=(tag,a.get('id'));self.parts=[]
        if tag=='details':self.details+=1
        if tag=='a' and a.get('href'):self.links.append(a['href'])
    def handle_data(self,s):
        if self.active:self.parts.append(s)
    def handle_endtag(self,tag):
        if self.active and tag==self.active[0]:
            self.heads.append((self.active[1],''.join(self.parts).strip()));self.active=None


def get_built_data() -> tuple[Path,str,dict]:
    p=ROOT/'_build/html/exercise-practice.html'
    s=p.read_text()
    m=re.search(r'<script id="question-data" type="application/json">(.*?)</script>',s,re.S)
    assert m
    return p,s,json.loads(m.group(1))


def adaptive_questions(data: dict):
    for objectives in data['adaptive'].values():
        for objective in objectives:
            yield from objective['questions']


def post_build() -> None:
    root=ROOT/'_build/html'
    p,s,data=get_built_data()
    cache={}
    for q in [*data['questions'], *adaptive_questions(data)]:
        stem = q['sourceStem']
        url = source_url(stem)
        if stem not in cache:
            route = url.removeprefix(BASE).lstrip('/')
            parser = Headings()
            parser.feed((root / route / 'index.html').read_text())
            cache[stem] = parser
        match=[hid for hid,label in cache[stem].heads if re.match(re.escape(q['sourceSection'])+r'\s',label)]
        assert len(match)==1 and match[0], (q['id'],q['sourceSection'],match)
        q['sourceHref'] = url + '#' + match[0]
    payload=json.dumps(data,ensure_ascii=True,separators=(',',':')).replace('</','<\\/')
    s=re.sub(r'(<script id="question-data" type="application/json">).*?(</script>)',lambda m:m.group(1)+payload+m.group(2),s,flags=re.S)
    p.write_text(s)
    # A filename in MyST's serialized static-file list is not a loaded script.
    script=f'<script defer src="{BASE}/exercise-resize.js"></script>'
    for page in root.rglob('*.html'):
        if page.name=='exercise-practice.html':continue
        h=page.read_text()
        if script not in h and '</body>' in h:
            page.write_text(h.replace('</body>',script+'</body>'))
    print('Resolved practice source-section anchors and installed same-origin iframe resizing.')


def check() -> None:
    expected,groups=data_and_groups()
    _,s,data=get_built_data()
    assert len(data['questions'])==120
    assert [q['id'] for q in data['questions']]==[q['id'] for q in expected['questions']]
    assert sum(t['writtenCount'] for t in data['topics'])==96
    root=ROOT/'_build/html'
    assert (root/'exercise-resize.js').is_file()
    assert (root/'exercise-adaptive.js').is_file()
    assert '__QUESTION_DATA__' not in s
    assert 'fetch(' not in s and 'XMLHttpRequest' not in s, 'Practice should not send responses to a server'
    assert 'localStorage' in s and 'aria-live="polite"' in s
    answers=[q['answer'] for q in data['questions']]
    assert all(answers.count(i)>=20 for i in range(4))
    assert data['adaptive'].keys() == expected['adaptive'].keys()
    for q,e in zip([*data['questions'], *adaptive_questions(data)],
                   [*expected['questions'], *adaptive_questions(expected)], strict=True):
        assert q['id'] == e['id']
        assert q['options']==e['options'] and q['answer']==e['answer']
        assert q['explanation']==e['explanation']
        url,anchor=q['sourceHref'].split('#')
        rel=url.removeprefix(BASE).lstrip('/')
        h=Headings();h.feed((root/rel/'index.html').read_text());assert anchor in h.ids,(q['id'],anchor)
    for topic in data['topics']:
        tid=topic['id'];page=root/'exercises'/tid/'index.html'
        assert page.is_file(),str(page)
        page_html=page.read_text()
        assert f'<script defer src="{BASE}/exercise-resize.js"></script>' in page_html
        parser=Headings();parser.feed(page_html)
        assert parser.details==topic['writtenCount'],(tid,parser.details,topic['writtenCount'])
        for gi,g in enumerate(groups[tid],1):
            for i in range(1,len(g['questions'])+1):
                assert f'practice-{tid}-{gi}-written-{i}' in parser.ids
        assert 'exercise-practice.html?topic='+tid in page_html
        if tid in data['adaptive']:
            stem = groups[tid][0]['stem']
            slug = re.sub(r'^\d+-', '', stem)
            chapter = (root/'chapters'/slug/'index.html').read_text()
            assert f'id="adaptive-practice-{tid}"' in chapter, tid
            assert f'src="{BASE}/exercise-practice.html?topic={tid}&amp;mode=adaptive"' in chapter, tid
    review=Headings();review.feed((root/'exercises/question-bank/index.html').read_text())
    assert review.details==120,review.details
    assert not (ROOT/'chapters/05-neural-encoding.md').exists()
    # Independent arithmetic checks for the specified teaching examples.
    import math
    assert math.isclose(6*math.exp(-1),2.207276647)
    assert 200/10==20 and -65+100/10==-55 and 10*(-50+65)==150
    assert math.isclose(1-math.exp(-50*.002),.095162581964)
    assert math.isclose(5+45*(1-1.5/5),36.5)
    assert math.isclose(3e8*100e-9/2,15) and math.isclose(42.8*.5,21.4)
    assert 800*600*3==1440000
    objectives = sum(map(len, data['adaptive'].values()))
    print(f'Exercise checks passed: 120 bank questions, 96 written exercises, and {objectives} adaptive concepts across all chapter pages.')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--post-build',action='store_true');ap.add_argument('--check',action='store_true');args=ap.parse_args()
    if args.post_build:post_build()
    elif args.check:check()
    else:generate()
