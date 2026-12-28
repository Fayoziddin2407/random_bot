import random


def parse_names(message: str) -> list[str]:
    normalized = message.replace(",", "\n").replace(";", "\n")
    return [
        item.strip()
        for item in normalized.splitlines()
        if item.strip()
    ]


def split_names(names: list[str], group_count: int) -> list[list[str]]:
    shuffled = names.copy()
    random.shuffle(shuffled)
    groups = [[] for _ in range(group_count)]

    for index, name in enumerate(shuffled):
        groups[index % group_count].append(name)

    return groups
