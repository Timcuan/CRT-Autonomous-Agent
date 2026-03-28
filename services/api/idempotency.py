_seen = set()


def accept_event(event_id: str) -> bool:
    if event_id in _seen:
        return False
    _seen.add(event_id)
    return True
