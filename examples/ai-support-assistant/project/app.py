POLICIES = [
    ("retail", "v1", False, 30),
    ("retail", "v2", True, 14),
    ("partner", "v3", True, 7),
]


def answer(segment, item):
    for group, version, active, days in POLICIES:
        if group == segment:
            return f"{days} days", version
    return "review", None


if __name__ == "__main__":
    for case in [("retail", "standard"), ("retail", "custom"),
                 ("partner", "standard"), ("unknown", "standard")]:
        print(*case, answer(*case))
