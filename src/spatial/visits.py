def episodes(tokens):
    """Tokens: outside, inside, unknown. Unknown never proves an exit/reentry."""
    out=[];start=None;seen_inside=False;unknown=False
    for i,t in enumerate([*tokens,'outside']):
        if t=='inside':
            if start is None:start=i
            seen_inside=True
        elif t=='unknown':
            if start is None:start=i
            unknown=True
        elif start is not None:
            if seen_inside:out.append(dict(start=start,end=i,unknown_gap=unknown))
            start=None;seen_inside=False;unknown=False
    return out


def classify_visit(origin,destination,entry,exit,eligible,unknown=False):
    if unknown or not eligible:return 'pending'
    if origin and destination:return 'origin_and_destination_inside'
    if origin:return 'origin_inside'
    if destination:return 'destination_inside'
    if entry is None or exit is None:return 'pending'
    return 'return_same_arm' if entry==exit else 'complete_through_or_turn'

