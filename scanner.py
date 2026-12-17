from collections import deque


def parse_input(raw):
    lines = raw.split(b"\n")
    header_index = None
    for i, line in enumerate(lines):
        line = line[:-1] if line.endswith(b"\r") else line
        if line.strip(b" \t"):
            header_index = i
            if line.strip(b" \t") != b"SIGNATURES":
                return None, None, f"ERROR {i + 1} bad_header\n"
            break
    if header_index is None:
        return None, None, "ERROR 1 bad_header\n"

    signatures = []
    data_index = None
    for i in range(header_index + 1, len(lines)):
        line = lines[i]
        if line.endswith(b"\r"):
            line = line[:-1]
        if line == b"DATA":
            data_index = i
            break
        if line:
            signatures.append(line)

    if data_index is None:
        line_count = len(lines) - 1 if raw.endswith(b"\n") else len(lines)
        return None, None, f"ERROR {line_count + 1} bad_header\n"

    data = b"\n".join(lines[data_index + 1:])
    return signatures, data, None


def naive_search(data, signatures):
    results = []
    n = len(data)
    for pattern in signatures:
        m = len(pattern)
        count = 0
        first = -1
        if m <= n:
            last = n - m
            for start in range(last + 1):
                j = 0
                while j < m and data[start + j] == pattern[j]:
                    j += 1
                if j == m:
                    if first == -1:
                        first = start
                    count += 1
        results.append((count, first))
    return results


def build_automaton(signatures):
    transitions = [{}]
    failure = [0]
    terminal = [[]]
    output_link = [-1]

    for pattern_id, pattern in enumerate(signatures):
        state = 0
        for byte in pattern:
            nxt = transitions[state].get(byte)
            if nxt is None:
                nxt = len(transitions)
                transitions[state][byte] = nxt
                transitions.append({})
                failure.append(0)
                terminal.append([])
                output_link.append(-1)
            state = nxt
        terminal[state].append(pattern_id)

    queue = deque()
    for state in transitions[0].values():
        queue.append(state)
        failure[state] = 0
        output_link[state] = -1

    while queue:
        state = queue.popleft()
        for byte, child in transitions[state].items():
            queue.append(child)
            fallback = failure[state]
            while fallback and byte not in transitions[fallback]:
                fallback = failure[fallback]
            failure[child] = transitions[fallback].get(byte, 0)
            fail_state = failure[child]
            if terminal[fail_state]:
                output_link[child] = fail_state
            else:
                output_link[child] = output_link[fail_state]

    return transitions, failure, terminal, output_link


def ac_search(data, signatures, automaton=None):
    if automaton is None:
        automaton = build_automaton(signatures)
    transitions, failure, terminal, output_link = automaton
    counts = [0] * len(signatures)
    first = [-1] * len(signatures)
    state = 0

    for position, byte in enumerate(data):
        while state and byte not in transitions[state]:
            state = failure[state]
        state = transitions[state].get(byte, 0)

        output_state = state
        while output_state != -1:
            for pattern_id in terminal[output_state]:
                counts[pattern_id] += 1
                if first[pattern_id] == -1:
                    first[pattern_id] = position - len(signatures[pattern_id]) + 1
            output_state = output_link[output_state]

    return list(zip(counts, first))


def format_results(results):
    if not results:
        return b""
    return ("".join(f"{count} {first}\n" for count, first in results)).encode("ascii")
