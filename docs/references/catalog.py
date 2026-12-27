#!/usr/bin/env python3
"""学院路校区证据索引的离线检索和一致性检查。Python 3.9 及以上版本，只读。"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

HERE = Path(__file__).resolve().parent
SHEETS = ('sources', 'images', 'groups', 'places', 'panoramas', 'timeline',
          'excluded', 'relations', 'modules', 'checks', 'commons', 'detail')
ROLES = 'ABDHQITE'
QUERY = {'mod', 'tid', 'id', 'uNewsCode', 'uNewsType', 'categoryId', 'placeId',
         'page', 'aid', 'showtype', 'a', 'c', 'catid', 'm', 'cid','fid','topicid'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def split(values):
    return values.split(',') if values else []


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load():
    summary = json.loads((HERE / 'summary.json').read_text(encoding='utf-8'))
    tables = {}
    for name in SHEETS:
        with (HERE / (name + '.tsv')).open(encoding='utf-8', newline='') as stream:
            tables[name] = list(csv.DictReader(stream, delimiter='\t'))
    return summary, tables


def keyed(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows) and '' not in result, f'{key} 空值或重复')
    return result


def safe_url(url, direct=False):
    if not url:
        return True
    p = urlsplit(url)
    if p.scheme not in ('http', 'https') or not p.hostname or p.hostname != p.netloc or p.fragment:
        return False
    if re.search(r'(?i)token|cookie|authorization|passwd|signature|credential|sessionid|'
                 r'access[_-]?key|share[_-]?key|auth[_-]?key|/login|/user/|[<>\r\n\t"\\]', unquote(url)):
        return False
    if direct:
        return (not p.query and p.hostname.endswith(('.edu.cn', '.gov.cn'))
                and bool(re.search(r'(?i)\.(jpe?g|png|gif|webp|jfif)$', p.path)))
    if p.hostname in ('mycugb.com', 'www.mycugb.com') and p.path == '/archiver/' and p.query:
        return bool(re.fullmatch(r'fid-\d{1,5}\.html(?:&page=\d{1,4})?', p.query))
    if p.hostname == 'app.bjtitle.com' and p.path == '/8816/newshow.php':
        return bool(re.fullmatch(r'newsid=\d{1,12}&typeid=\d{1,6}', p.query))
    if p.hostname == 'www.thspmc.com' and p.path == '/ProductShow.asp':
        return bool(re.fullmatch(r'ID=\d{1,7}', p.query))
    return all(k in QUERY and re.fullmatch(r'[-a-zA-Z0-9_.]{1,48}', v)
               for k, v in parse_qsl(p.query, keep_blank_values=True))


def timestamp(key):
    seconds = int(key[1:])
    return '%02d:%02d:%02d' % (seconds // 3600, seconds // 60 % 60, seconds % 60)


def valid_date(value):
    if value == '未知':
        return True
    if re.fullmatch(r'\d{4}[春夏秋冬]?', value):
        return True
    try:
        date.fromisoformat(value + ('-01' if len(value) == 7 else ''))
        return len(value) in (7, 10)
    except ValueError:
        return False


def verify(summary, tables, with_src=False):
    require(summary['schema'] == 3, '索引格式不匹配')
    for name in SHEETS:
        path = HERE / (name + '.tsv')
        require(sha256(path) == summary['table_sha256'][name], f'{name} 摘要不匹配')
        require(len(tables[name]) == summary['sheet_rows'][name], f'{name} 行数不匹配')
        for number, row in enumerate(tables[name], 2):
            require(None not in row and all(value is not None for value in row.values()),
                    f'{name} 第{number}行列数不匹配')
            for value in row.values():
                require(not re.search(r'[\x00-\x1f\x7f]', value)
                        and (value == '-' or not value.startswith(('=', '+', '-', '@'))),
                        f'{name} 第{number}行含控制符或公式前缀')
    sources = keyed(tables['sources'], 'source_id')
    images = keyed(tables['images'], 'image_id')
    excluded = keyed(tables['excluded'], 'image_id')
    require(not images.keys() & excluded.keys(), '保留与排除重复')
    all_rows = {**images, **excluded}
    groups = keyed(tables['groups'], 'group_id')
    stations = keyed(tables['panoramas'], 'station_id')
    timeline = keyed(tables['timeline'], 'image_id')
    commons = keyed(tables['commons'], 'source_id')
    detail = keyed(tables['detail'], 'detail_id')
    checks = keyed(tables['checks'], 'check_id')
    require(len(sources) == summary['source_ids'] and len(all_rows) == summary['records'], '来源或素材总数错误')
    require(len(groups) == summary['groups'] and len(images) == summary['retained']
            and len(excluded) == summary['excluded'], '分组统计错误')
    require(len({x['sha256'] for x in all_rows.values()}) == summary['unique_sha256'], '文件摘要统计错误')
    require(len({x['dct_id'] for x in all_rows.values()}) == summary['dct_candidates'], '初筛统计错误')
    require(Counter(x['role'] for x in groups.values()) == summary['group_role'], '组用途统计错误')
    require(Counter(x['year'] for x in groups.values()) == summary['group_year'], '组年份统计错误')
    require(Counter(x['date_basis'] for x in groups.values()) == summary['group_date_basis'], '年代依据统计错误')
    require(Counter(x['role'] for x in images.values()) == summary['retained_role'], '素材用途统计错误')
    require(Counter(x['medium'] for x in images.values()) == summary['retained_medium'], '媒介统计错误')
    require(Counter(x['scope'] for x in sources.values()) == summary['source_scope'], '来源类型统计错误')
    all_counts = Counter(x['source_id'] for x in all_rows.values())
    selected_counts = Counter(x['source_id'] for x in images.values())
    grouped_counts = Counter(src for row in groups.values() for src in split(row['sources']))
    dated = defaultdict(set)
    for sid, source in sources.items():
        page = source['page_url']
        require(valid_date(source['source_date']), f'{sid} 日期格式错误')
        require(safe_url(page) and (page or source['scope'] in ('U', 'F')), f'{sid} 页面地址未通过检查')
        if page:
            require(urlsplit(page).hostname == source['domain'], f'{sid} 域名不匹配')
        if source['alias_of']:
            require(sources[source['alias_of']]['page_url'] == page, f'{sid} 同址引用错误')
        if source['scope'] not in ('X', 'U', 'F', 'N') and page and source['places'] != '-':
            for place in source['places'].split('/'):
                dated[place, source['source_date'][:4]].add(sid)
        for name, tally in [('records', all_counts), ('retained', selected_counts), ('groups', grouped_counts)]:
            require(int(source[name]) == tally[sid], f'{sid} 计数错误 {name}')
    selected_urls = {sources[s]['page_url'] for s in selected_counts}
    selected_hosts = {sources[s]['domain'] for s in selected_counts}
    require(len(selected_urls) == summary['retained_source_urls'] and '' not in selected_urls, '保留来源网址统计错误')
    require(len(selected_hosts) == summary['retained_source_hosts'], '保留来源域名统计错误')
    require(len({x['page_url'] for x in sources.values() if x['page_url']}) == summary['source_urls'], '来源网址数不符')
    require(Counter(t['review'] for t in commons.values()) == summary['commons_review']
            and Counter(t['role'] for t in commons.values()) == summary['commons_role'], 'Commons 补充计数错误')
    require(commons.keys() == {s for s in sources if re.fullmatch(r'WMC\d{2}', s)}, 'Commons 编号不全')
    for sid, rec in commons.items():
        src = sources[sid]
        require(rec['page_url'] == src['page_url'] and rec['places'] == src['places']
                and rec['source_date'] == src['source_date'], f'{sid} 图页不匹配')
        require(src['domain'] == 'commons.wikimedia.org' and src['records'] == '0'
                and unquote(urlsplit(rec['page_url']).path).removeprefix('/wiki/File:').replace('_', ' ')
                == rec['file_title'], f'{sid} 文件页或标题不符')
        require(rec['author'] and rec['license'].startswith('CC BY-SA ')
                and re.fullmatch(r'https://creativecommons\.org/licenses/by-sa/[34]\.0/', rec['license_url'])
                and rec['license_url'].split('/')[-2] in rec['license'], f'{sid} 署名或许可有误')
        require((not rec['exif_day'] or rec['exif_day'] == rec['source_date'])
                and min(int(rec['width']), int(rec['height'])) > 0, f'{sid} 文件著录有误')
        if rec['review'] == '仅文件页':
            require(rec['role'] == 'N' and not any(rec[k] for k in ('local_width', 'local_height', 'local_sha256', 'compared')),
                    f'{sid} 仅有著录却记录了图像比较')
        else:
            require(rec['review'] in ('原图', '缩略图') and rec['role'] in 'ABHE'
                    and re.fullmatch('[a-f0-9]{64}', rec['local_sha256']), f'{sid} 图像审核记录无效')
            for dim in ('width', 'height'):
                require(0 < int(rec['local_' + dim]) <= int(rec[dim]) and
                        (rec['review'] == '缩略图' or rec['local_' + dim] == rec[dim]), f'{sid} 尺寸不匹配')
            require(all(k in images or k in sources for k in split(rec['compared'])), f'{sid} 对照项缺失')
    require(Counter(rec['role'] for rec in detail.values()) == summary['detail_role']
            and len({rec['group_id'] for rec in detail.values() if rec['group_id']}) == summary['detail_groups'],
            '简章复核统计错误')
    editions = {}
    pagination = defaultdict(set)
    for key, rec in detail.items():
        sid = rec['source_id']
        page = int(rec['page'])
        total = int(rec['pages'])
        source = sources[sid]
        require(key == f'{sid}_{page:02d}' and rec['raw_id'] == key[1:]
                and re.fullmatch(r'ED\d+', sid) and 1 <= page <= total, f'{key} 页号错误')
        require(source['records'] == '0' and rec['page_url'].endswith('.pdf')
                and all(rec[k] == source[k] for k in ('source_date', 'date_basis', 'page_url')),
                f'{key} 文档来源不匹配')
        require(min(int(rec[k]) for k in ('width', 'height')) > 0
                and all(re.fullmatch('[0-9a-f]{64}', rec[k]) for k in ('pdf_sha256', 'page_sha256')),
                f'{key} 摘要或尺寸不符')
        edition = total, rec['pdf_sha256']
        require(editions.setdefault(sid, edition) == edition, f'{sid} 文档不一致')
        pagination[sid].add(page)
        main = rec['main_image']
        if main:
            require(main in all_rows and all_rows[main]['medium'] == 'PDF页'
                    and all_rows[main]['locator'] == f'PDF第{page}页', f'{key} 与主表页面错位')
        if source['alias_of']:
            require(main and all_rows[main]['source_id'] == source['alias_of'], f'{key} 未关联同址版本')
        if rec['role'] == 'X':
            require(not rec['group_id'] and not rec['compared'] and (not main or main in excluded),
                    f'{key} 排除页留有图件组')
        else:
            require(main in images and all(images[main][k] == rec[k] for k in ('role', 'places', 'group_id'))
                    and all(ref in images for ref in split(rec['compared'])), f'{key} 复用关系错误')
    require(editions.keys() == {s for s in sources if re.fullmatch(r'ED\d+', s)}
            and all(len(pagination[sid]) == doc[0] for sid, doc in editions.items()), '简章页数或版本有缺漏')
    membership = defaultdict(set)
    exact = {}
    for key, row in all_rows.items():
        sid = row['source_id']
        require(sid in sources and row['dct_id'] in all_rows, f'{key} 失去来源或候选关联')
        require(re.fullmatch('[a-f0-9]{64}', row['sha256']), f'{key} 摘要格式错误')
        candidate = all_rows[row['dct_id']]
        match = '初选' if key == row['dct_id'] else (
            '同字节' if row['sha256'] == candidate['sha256'] else '同候选异字节')
        require(row['dct_status'] == match and candidate['dct_status'] == '初选', f'{key} 初筛关联错误')
        if key in excluded:
            require(row['role'] in ('X', 'U') and row['reason'], f'{key} 排除信息缺失')
            require(not row['retained_group'] or row['retained_group'] in groups, f'{key} 关联组不存在')
            continue
        require(row['role'] in ROLES and row['places'] and row['observation'], f'{key} 分类缺失')
        require(row['source_date'] == sources[sid]['source_date'], f'{key} 日期不一致')
        require(valid_date(row['date_hint']) and all(not row[k] or valid_date(row[k]) for k in ('path_date', 'exif_day')),
                f'{key} 年代格式错误')
        require(sources[sid]['scope'] not in ('U', 'X', 'F'), f'{key} 指向未采信来源')
        require(safe_url(row['public_image_url'], True), f'{key} 静态图地址未通过检查')
        require(min(int(row['width']), int(row['height'])) > 0, f'{key} 尺寸不合法')
        group = row['group_id']
        require(group in groups, f'{key} 缺组')
        membership[group].add(key)
        require(exact.setdefault(row['sha256'], group) == group, f'{key} 相同文件落在不同组')
    incidence = defaultdict(set)
    for gid, group in groups.items():
        ids = split(group['members'])
        require(len(ids) == int(group['members_n']) == len(set(ids))
                and set(ids) == membership[gid] and gid in ids, f'{gid} 组内成员不一致')
        require({images[k]['source_id'] for k in ids} == set(split(group['sources'])), f'{gid} 来源列表不一致')
        require(group['role'] == images[gid]['role'], f'{gid} 主分类不一致')
        require(group['year'] == group['date_hint'][:4], f'{gid} 年份不符')
        require((group['date_hint'], group['date_basis']) in
                {(images[k]['date_hint'], images[k]['date_basis']) for k in ids}, f'{gid} 年代未追溯到组员')
        locs = set(group['places'].split('/'))
        require(locs == {p for k in ids for p in images[k]['places'].split('/')}, f'{gid} 地点不全')
        for place in locs:
            incidence[(place, group['year'], group['role'])].add(gid)
    seen = set()
    group_locations = set()
    for row in tables['places']:
        bucket = row['place'], row['year']
        require(bucket not in seen, f'{bucket} 地点年份重复')
        seen.add(bucket)
        require(sum(len(split(row[t])) for t in ROLES) == int(row['count']), f'{bucket} 数量不符')
        if int(row['count']):
            group_locations.add(row['place'])
        assigned = split(row['dated_sources'])
        require(set(assigned) == dated.pop(bucket, set()) and len(assigned) == len(set(assigned)),
                f'{bucket} 来源日期索引不符')
        require(assigned or int(row['count']), f'{bucket} 空索引')
        for role in ROLES:
            ids = split(row[role])
            require(set(ids) == incidence.pop((*bucket, role), set()) and len(ids) == len(set(ids)),
                    f'{bucket} {role} 索引不符')
    require(not dated and not incidence and len({p for p, _ in seen if p != '-'}) == summary['locations']
            and len(group_locations) == summary['group_locations'], '地点年份索引有缺漏')
    faces = set()
    require(Counter(code[0] for code in stations) == summary['pano_stations'], '全景站数不符')
    for code, row in stations.items():
        pr = groups[code + 'f']
        require(row['places'] == pr['places'] and row['detail'] == pr['observation']
                and row['entry_date'] == pr['date_hint'], f'{code} 全景名称或日期不一致')
        for side in 'frblud':
            key = row[side]
            require(key == code + side and images[key]['source_id'] == row['source_id']
                    and images[key]['group_id'] == code + 'f', f'{key} 全景组不一致')
            require(images[key]['date_hint'] == row['entry_date'] and images[key]['observation'] != row['detail'],
                    f'{key} 全景逐面记录不完整')
            faces.add(key)
    require(faces == {k for k, r in images.items() if r['medium'] == '全景面'}, '全景面缺漏')
    require(set(timeline) == {k for k, r in all_rows.items() if r['medium'] == '视频秒帧'}, '样本帧缺漏')
    segments = defaultdict(list)
    for key, row in timeline.items():
        record = all_rows[key]
        src = sources[row['source_id']]
        require(row['source_id'] == record['source_id'] and row['page_url'] == src['page_url']
                and row['source_date'] == src['source_date'], f'{key} 视频来源不匹配')
        require(row['group_id'] == record.get('group_id', '') and row['role'] == record['role'],
                f'{key} 视频去向不符')
        require(row['sample'] == record['locator'] == timestamp(key), f'{key} 秒码错误')
        a, b = row['segment_id'], row['last_id']
        require(a[0] == b[0] == key[0] and a <= key <= b and timestamp(a) == row['first_sample']
                and timestamp(b) == row['last_sample'], f'{key} 内容段时间有误')
        segments[(a, b)].append(key)
    for (a, b), ids in segments.items():
        require(len(ids) == int(b[1:]) - int(a[1:]) + 1, f'{a} 内容段不连续')
    require(Counter(a[0] for a, b in segments) == summary['video_segments'], '内容段统计错误')
    for pr, n in summary['video_samples'].items():
        require({k for k in timeline if k.startswith(pr)} == {f'{pr}{i:04d}' for i in range(n)},
                f'{pr} 有跳秒或重复')
    for link in tables['relations']:
        for suffix in 'ab':
            key = link['id_' + suffix]
            require(all_rows[key].get('group_id', '') == link['group_' + suffix], f'{key} 人工关联错误')
        a, b = link['group_a'], link['group_b']
        require(('排除关联项' if not (a and b) else '同组' if a == b else '分别保留') == link['disposition'],
                f'{a} 与 {b} 处置不符')
    for key, row in checks.items():
        refs = split(row['refs'])
        pages = {ref if ref in sources else stations[ref]['source_id'] if ref in stations
                 else detail[ref]['source_id'] if ref in detail
                 else images[ref]['source_id'] for ref in refs}
        require(pages == set(split(row['sources'])), f'{key} 对照表来源不符')
    for row in tables['modules']:
        ref = row['ref_id']
        require(row['source_id'] in sources and row['level'] in ('全景站', '图件', '页面', '文档页'), f'{ref} 源码引用无效')
        if ref in sources:
            require(not row['group_id'] and row['source_id'] == ref and sources[ref]['scope'] not in ('X', 'F', 'U'),
                    f'{ref} 页面引用错误或引用了被排除的页面')
        elif ref in detail:
            require(row['level'] == '文档页' and detail[ref]['role'] != 'X'
                    and row['group_id'] == detail[ref]['group_id'] and row['source_id'] == detail[ref]['source_id'],
                    f'{ref} 简章引用错误')
        else:
            target = images[ref + 'f' if ref in stations else ref]
            require(target['group_id'] == row['group_id'] and target['source_id'] == row['source_id'],
                    f'{ref} 图件引用不匹配')
        require(re.fullmatch(r'[1-9]\d*(?:,[1-9]\d*)*', row['lines']), f'{ref} 源码行号格式错误')
    require({r['file'] for r in tables['modules']} == summary['linked_module_sha256'].keys()
            and len(summary['linked_module_sha256']) == summary['linked_python_files'], '脚本索引不一致')
    if with_src:
        root = HERE.parent.parent
        lengths = {}
        for relative, digest in summary['linked_module_sha256'].items():
            require(re.fullmatch(r'src/(?:[\w-]+/)*[\w-]+\.py', relative), '脚本路径不合法')
            path = root / relative
            require(path.is_file() and sha256(path) == digest, f'{relative} 已变更，建议重新生成行号索引')
            lengths[relative] = len(path.read_text(encoding='utf-8').splitlines())
        for row in tables['modules']:
            require(max(map(int, split(row['lines']))) <= lengths[row['file']], f"{row['file']} 行号越界")
    require(not summary['pending'] and not summary['source_scope'].get('U', 0), '尚有待核资料')
    print(f"通过  {len(sources)} 个来源编号，主表 {len(all_rows)} 项记录，{len(groups)} 组，"
          f"{len(stations)} 个全景站，{len(timeline)} 个视频样本，{len(checks)} 项对照，"
          f"另列 {len(commons)} 个 Commons 文件页、{len(detail)} 个简章复核页")


def candidates(args, tables):
    terms = set()
    hit = set()
    if args.id:
        hit = {x.upper() for x in split(args.id)}
        for data in ('images', 'excluded'):
            for row in tables[data]:
                key = row['image_id']
                if key.upper() in hit or (row['medium'] == '全景面' and key[:-1].upper() in hit):
                    if data == 'images':
                        terms.add(row['group_id'])
                    else:
                        print('排除', key, row['source_id'], row['reason'], sep='\t')
    source_ids = {x.upper() for x in split(args.source)}
    modrows = [r for r in tables['modules'] if args.module and args.module.lower() in r['file'].lower()]
    modgroups = {r['group_id'] for r in modrows}
    modpages = {r['source_id'] for r in modrows if not r['group_id']}
    related = {r['group_id'] for r in tables['images'] if args.text and
               args.text.casefold() in ' '.join((r['places'], r['observation'])).casefold()}
    for row in tables['groups']:
        if hit and row['group_id'] not in terms:
            continue
        if args.module and row['group_id'] not in modgroups and not set(split(row['sources'])) & modpages:
            continue
        if source_ids and not set(split(row['sources'])) & source_ids:
            continue
        if args.place and args.place not in row['places']:
            continue
        if args.year and row['year'] not in split(args.year):
            continue
        if args.role and row['role'] not in args.role.upper():
            continue
        if args.text and row['group_id'] not in related and args.text.casefold() not in ' '.join(row.values()).casefold():
            continue
        yield row


def matching_rows(args, tables):
    """Individual face, image, or source queries retain the original date basis."""
    ids = {s.upper() for s in split(args.id)}
    sources = {s.upper() for s in split(args.source)}
    modules = [m for m in tables['modules'] if args.module and args.module.lower() in m['file'].lower()]
    module_sources = {m['source_id'] for m in modules if m['level'] == '页面' or args.pages}
    module_groups = {m['group_id'] for m in modules if m['group_id']}
    if args.pages and ids:
        ids.update(row['source_id'] for row in tables['detail'] if row['detail_id'] in ids)
        ids.update(row['source_id'] for row in tables['images']
                   if row['image_id'].upper() in ids or
                   (row['medium'] == '全景面' and row['image_id'][:-1].upper() in ids))
    for row in tables['sources' if args.pages else 'images']:
        source = row['source_id']
        key = source if args.pages else row['image_id'].upper()
        if ids and key not in ids and not (row.get('medium') == '全景面' and key[:-1] in ids):
            continue
        if args.module and source not in module_sources and row.get('group_id') not in module_groups:
            continue
        if sources and source.upper() not in sources:
            continue
        if args.place and args.place not in row['places']:
            continue
        if args.year and row['source_date' if args.pages else 'date_hint'][:4] not in split(args.year):
            continue
        if args.role and row['role'] not in args.role.upper():
            continue
        if args.text and args.text.casefold() not in ' '.join(row.values()).casefold():
            continue
        yield row


def show_sources(tables, ids):
    for page in tables['sources']:
        if page['source_id'] in ids:
            print(page['source_id'], page['subject'], page['source_date'], page['page_url'], sep='\t')


def display(args, tables):
    if args.commons or args.detail:
        refs = {t.upper() for t in split(args.id)}
        sources = {t.upper() for t in split(args.source)}
        modules = [m for m in tables['modules'] if args.module.lower() in m['file'].lower()]
        linked = {m['ref_id'] for m in modules}
        if args.commons:
            name = 'commons'
            title = 'Commons 文件页'
            heading = '编号\t文件日期\t作者\t许可\t查阅方式\t用途\t地点\t观察\t限制\t文件页'
            cols = ('source_id', 'source_date', 'author', 'license', 'review', 'role', 'places',
                    'observation', 'limit', 'page_url')
        else:
            name = 'detail'
            title = '简章复核页'
            heading = '页号\t封面版期\t用途\t地点\t与主表关系\t对应图号\t组号\t判读\t文档地址'
            cols = ('detail_id', 'source_date', 'role', 'places', 'comparison', 'main_image',
                    'group_id', 'observation', 'page_url')

        def hits(row):
            ids = {row['source_id'], row.get('detail_id', ''), row.get('main_image', ''), row.get('group_id', '')}
            if args.commons:
                ids.update(ref.upper() for ref in split(row['compared']) if not ref.startswith('WMC'))
            else:
                ids.update(ref.upper() for ref in split(row['compared']))
            return ids

        rows = [r for r in tables[name]
                if (not args.place or args.place in r['places'])
                and (not refs or refs & hits(r))
                and (not sources or r['source_id'] in sources)
                and (not args.year or r['source_date'][:4] in split(args.year))
                and (not args.module or r['source_id'] in linked or r.get('detail_id') in linked)
                and (not args.role or r['role'] in args.role.upper())
                and (not args.text or args.text.casefold() in ' '.join(r.values()).casefold())]
        rows.sort(key=lambda row: row['source_date'], reverse=True)
        print(heading)
        for r in rows[:args.limit or None]:
            print('\t'.join(r[k] for k in cols))
        print('符合的', title, len(rows))
        return
    if args.images or args.pages:
        rows = list(matching_rows(args, tables))
        date = 'source_date' if args.pages else 'date_hint'
        rows.sort(key=lambda row: (row[date] != '未知', row[date]), reverse=True)
        if args.images:
            print('图号\t组号\t年代\t依据\t用途\t地点\t判读\t定位\t来源')
            cols = ('image_id', 'group_id', 'date_hint', 'date_basis', 'role', 'places',
                    'observation', 'locator', 'source_id')
        else:
            print('来源\t日期\t依据\t主题\t地点\t题旨\t查阅方式\t保留数\t公开入口')
            cols = ('source_id', 'source_date', 'date_basis', 'scope_name', 'places',
                    'subject', 'review', 'retained', 'page_url')
        chosen = rows[:args.limit or None]
        for r in chosen:
            print('\t'.join(r[k] for k in cols))
        print('符合的图件' if args.images else '符合的来源', len(rows))
        if args.images and args.links:
            show_sources(tables, {r['source_id'] for r in chosen})
        return
    if args.checks:
        ids = {s.upper() for s in split(args.id)}
        pages = {s.upper() for s in split(args.source)}
        rows = [r for r in tables['checks'] if (not args.place or args.place in r['places'])
                and (not args.text or args.text.casefold() in ' '.join(r.values()).casefold())
                and (not ids or ids & {r['check_id'], *[k.upper() for k in split(r['refs'])]})
                and (not pages or pages & set(split(r['sources'])))]
        for r in rows[:args.limit or None]:
            print('\t'.join(r.values()))
        print('符合的判读项', len(rows))
        if args.links:
            show_sources(tables, {k for r in rows[:args.limit or None] for k in split(r['sources'])})
        return
    rows = list(candidates(args, tables))
    rows.sort(key=lambda r: (r['year'] == '未知', -int(r['year']) if r['year'].isdigit() else 0,
                             ROLES.index(r['role']), r['group_id']))
    page_ids = {x.upper() for x in split(args.source)}
    print('代表图号\t年份\t依据\t用途\t地点\t判读\t组员\t来源')
    for r in rows[:args.limit or None]:
        page_ids.update(split(r['sources']))
        print('\t'.join(r[k] for k in ('group_id', 'year', 'date_basis', 'role', 'places',
                                      'observation', 'members', 'sources')))
    print('符合的组数', len(rows))
    if args.links or args.source:
        show_sources(tables, page_ids)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='检查摘要、计数、分组、地点、全景与时间码')
    parser.add_argument('--verify-src', action='store_true', help='另核发布包内已引用的 Python 文件摘要')
    parser.add_argument('--id', default='', help='图号或站号，多个用半角逗号分隔')
    parser.add_argument('--place', default='', help='地点子串，例如教5楼')
    parser.add_argument('--year', default='', help='索引年或未知，多个用半角逗号分隔')
    parser.add_argument('--role', default='', help='筛选 A、B、D、H、Q、I、T、E，可连写')
    parser.add_argument('--source', default='', help='来源编号，多个用半角逗号分隔')
    parser.add_argument('--module', default='', help='在建模脚本索引中匹配文件名')
    parser.add_argument('--text', default='', help='在判读字段中查找')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--checks', action='store_true', help='查比对表，可结合地点、图号、来源或文字')
    modes.add_argument('--images', action='store_true', help='按图件逐条显示，含全景各面、文档页与秒码')
    modes.add_argument('--pages', action='store_true', help='按来源显示，含未收录配图的文字材料')
    modes.add_argument('--commons', action='store_true', help='查 Commons 补充表，含作者、许可、著录日期和对照')
    modes.add_argument('--detail', action='store_true', help='查英文简章补充表，按阅读器页码从 1 开始')
    parser.add_argument('--links', action='store_true', help='列出显示组的公开网页入口')
    parser.add_argument('--limit', type=int, default=15, help='默认显示15行，0为全部')
    args = parser.parse_args()
    if not (args.checks or args.images or args.pages or args.commons or args.detail):
        selected = split(args.id) + split(args.source)
        if selected and all(k.upper().startswith('WMC') for k in selected):
            args.commons = True
        elif selected and all(k.upper().startswith('ED') for k in selected):
            args.detail = True
    if args.limit < 0:
        parser.error('行数应大于或等于0')
    if args.checks and (args.module or args.year or args.role):
        parser.error('比对表可用地点、图号、来源、文字筛选')
    if args.pages and args.role:
        parser.error('来源按主题检索，图件用途请配合 --images 或分组检索')
    allowed = 'ABHEN' if args.commons else ROLES + 'X' if args.detail else ROLES
    if args.role and any(t not in allowed for t in args.role.upper()):
        parser.error('用途应由 ' + allowed + ' 中的字母组成')
    querying = any((args.checks, args.images, args.pages, args.commons, args.detail, args.place, args.year, args.role,
                    args.source, args.module, args.text, args.id, args.links))
    if not (args.verify or args.verify_src or querying):
        parser.print_help()
        return
    summary, tables = load()
    if args.verify or args.verify_src:
        verify(summary, tables, args.verify_src)
    if querying:
        display(args, tables)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, csv.Error, TypeError) as exc:
        sys.exit(f'检索或校验未通过  {exc}')
