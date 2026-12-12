EVENTS = [("north", 42, 3), ("north", 42, 3), ("south", 42, 2)]


def sync(events, sink):
    for event in events:
        sink.append(event)


if __name__ == "__main__":
    rows = []
    sync(EVENTS, rows)
    print("first batch", rows)
    sync(EVENTS, rows)
    print("replay", rows)
