from datetime import datetime
import re


def consume(job, response, state, config):
    for item in response['data']['items']:
        if not item.get('id'):
            raise ValueError('Missing record ID')
        row = project(item, config)
        if row is not None:
            state['rows'].setdefault(str(item['id']), row)
    page = response['page']
    if page['has_more'] is False:
        return True
    cursor = page['next_cursor']
    if not cursor or cursor in state['seen']:
        raise ValueError('Missing or repeated cursor')
    state['cursor'] = cursor
    state['seen'].append(cursor)
    if page.get('cursor_expires_at'):
        state['expires'] = datetime.fromisoformat(page['cursor_expires_at'].replace('Z', '+00:00')).timestamp()
    return False



NAME = 'douyin-creator-library'
COLUMNS = 'source_id id caption published_at views likes comments'.split()

def plan(c):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',c['id']):
        raise ValueError('Use the public ID as text')
    return [('douyin/users/videos/list', {'id':c['id']}, '0.002')]

def project(item, c):
    row = {'source_id':c['id']}
    for key in COLUMNS[1:]:
        row[key] = item.get(key, (item.get('metrics') or {}).get(key))
    return row

def files(folder, state, save):
    pass
