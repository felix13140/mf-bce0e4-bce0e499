import os


def solve(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1

    uniq = []
    seen = set()
    for mask in masks:
        if mask and mask not in seen:
            seen.add(mask)
            uniq.append(mask)
    kept = [mask for mask in uniq if not any(mask != other and mask & other == mask for other in uniq)]
    kept.sort(key=int.bit_count, reverse=True)
    count_sets = len(kept)
    max_size = kept[0].bit_count()
    bit_count = int.bit_count

    by_element = [0] * universe
    members = [[] for _ in range(universe)]
    cover_of = [0] * universe
    for index, mask in enumerate(kept):
        bits = mask
        while bits:
            bit = bits & -bits
            element = bit.bit_length() - 1
            by_element[element] |= 1 << index
            members[element].append(index)
            cover_of[element] |= mask
            bits ^= bit

    left = full
    greedy = 0
    while left:
        choice = 0
        gain = -1
        for index, mask in enumerate(kept):
            got = bit_count(mask & left)
            if got > gain:
                gain = got
                choice = index
        left &= ~kept[choice]
        greedy += 1

    best = greedy
    memo = {}

    def search(left, used, count):
        nonlocal best
        if left == 0:
            if count < best:
                best = count
            return
        if count + 1 >= best:
            return
        previous = memo.get(left)
        if previous is not None and previous <= count:
            return
        memo[left] = count
        if count + (bit_count(left) + max_size - 1) // max_size >= best:
            return
        bound = 0
        bits = left
        while bits:
            bit = bits & -bits
            bound += 1
            bits &= ~cover_of[bit.bit_length() - 1]
            if count + bound >= best:
                return
        unused = ((1 << count_sets) - 1) ^ used
        choice = 0
        rare = 65
        bits = left
        while bits:
            bit = bits & -bits
            element = bit.bit_length() - 1
            hits = by_element[element] & unused
            if hits == 0:
                return
            n = bit_count(hits)
            if n < rare:
                rare = n
                choice = element
                if n == 1:
                    break
            bits ^= bit
        for index in members[choice]:
            if unused & (1 << index):
                search(left & ~kept[index], used | (1 << index), count + 1)

    search(full, 0, 0)
    return best


def main():
    folder = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    names = os.listdir(folder)
    name = names[0]
    for item in names:
        if item.endswith(".in"):
            name = item
            break
    ident = name[:-3]
    lines = open(os.path.join(folder, name), encoding="utf-8").read().splitlines()
    total = int(lines[0])
    cursor = 1
    answers = []
    for _ in range(total):
        universe, count = map(int, lines[cursor].split())
        cursor += 1
        masks = []
        for _item in range(count):
            parts = list(map(int, lines[cursor].split()))
            cursor += 1
            mask = 0
            for element in parts[1:]:
                mask |= 1 << element
            masks.append(mask)
        answers.append(str(solve(universe, masks)))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, ident + ".out"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
