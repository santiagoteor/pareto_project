"""Sequential certified-result IO; one physical row in memory at a time."""
import json
import os
import tempfile
from pathlib import Path
import ijson


def iter_rows(path, prefix='front.item'):
    with Path(path).open('rb') as stream:
        yield from ijson.items(stream, prefix, use_float=True)


def write_array(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name+'.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as stream:
            stream.write('[')
            for i, row in enumerate(rows):
                if i: stream.write(',')
                json.dump(row, stream, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
            stream.write(']')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)


def job_metadata(path):
    """Read small root metadata, never materializing front or exploration arrays."""
    from ijson.common import ObjectBuilder
    skip = {'front', 'exploration_front', 'epsilon_best', 'history'}
    result = {}; builder = None; depth = 0; target = None
    with Path(path).open('rb') as stream:
        for prefix, event, value in ijson.parse(stream, use_float=True):
            if builder is None:
                if '.' in prefix or not prefix or prefix in skip:
                    continue
                if event in ('string', 'number', 'boolean', 'null'):
                    result[prefix] = value
                elif event in ('start_map', 'start_array'):
                    builder = ObjectBuilder(); target = prefix; depth = 0
                else:
                    continue
            if builder is not None:
                builder.event(event, value)
                if event in ('start_map', 'start_array'): depth += 1
                elif event in ('end_map', 'end_array'): depth -= 1
                if depth == 0:
                    result[target] = builder.value; builder = None
    return result


def consolidate_jobs(records, *, prefix='front.item'):
    """Keep compact source locators, exact vectors and original record order."""
    from .pareto_archive import ParetoArchive
    archive = ParetoArchive()
    for record in records:
        path = str(record['_job_file'])
        for position, row in enumerate(iter_rows(path, prefix)):
            archive.add(dict(id=row['id'], objectives=row['objectives'],
                             feasible=row['feasible'], source=path, position=position))
    return archive


def selected_rows(records, archive, *, prefix='front.item'):
    # Retained rows follow their last insertion order; a forward source scan
    # therefore reproduces list archive_add order, including replaced IDs.
    selected = {(r['source'], r['position']) for r in archive.values()}
    for record in records:
        path = str(record['_job_file'])
        for position, row in enumerate(iter_rows(path, prefix)):
            if (path, position) in selected:
                yield row
