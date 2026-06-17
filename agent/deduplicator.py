def deduplicate(items):

    seen = set()

    result = []

    for item in items:

        key = (
            item["title"]
            .lower()
            .strip()
        )

        if key in seen:
            continue

        seen.add(key)

        result.append(item)

    return result