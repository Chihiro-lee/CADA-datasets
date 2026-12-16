#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Remote Attestation Verification Script
Supports two verification modes:
1. CF+TOCTOU mode: Control Flow + TOCTOU range verification
2. CF+DF mode: Control Flow + Data Flow verification
"""

import json
import re
import sys


CF_HEX_RE = re.compile(r"^[0-9A-Fa-f]+$")
CF_EVENT_RE = re.compile(r"^(?:[0-9A-Fa-f]{8}|[0-9A-Fa-f]{64})$")
DF_MARKER_RE = re.compile(r"^[0-9A-Fa-f]{2}$")


def read_file_lines(filepath):
    """Read all non-empty lines from a file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"[ERROR] File not found: {filepath}")
        sys.exit(1)
    except Exception as exc:
        print(f"[ERROR] Failed to read file {filepath}: {exc}")
        sys.exit(1)


def split_fields(line):
    """Split a line into fields and drop the trailing 'T' token if present."""
    parts = line.split()
    if parts and parts[-1].upper() == "T":
        parts = parts[:-1]
    return parts


def normalize_hex(token):
    """Normalize a hex token for comparison."""
    return token.lower()


def parse_int_auto(token):
    """Parse token as int; supports 0x-prefixed hex or decimal."""
    token = token.strip()
    if token.lower().startswith("0x"):
        return int(token, 16)
    return int(token, 10)


def parse_hex_value(token):
    """Parse a hex token without prefix as an integer."""
    return int(token, 16)


def parse_range_line(line):
    """Parse a range line like '0x0000--0x0002' or '0--0' (closed interval)."""
    if "--" not in line:
        return None
    left, right = [part.strip() for part in line.split("--", 1)]
    try:
        return (parse_int_auto(left), parse_int_auto(right))
    except ValueError:
        return None


def load_cf_data(cf_path):
    """Load CF data lines that contain a single hex field ending with T."""
    lines = read_file_lines(cf_path)
    cf_list = []
    for line_num, line in enumerate(lines, start=1):
        fields = split_fields(line)
        if len(fields) != 1 or not CF_HEX_RE.match(fields[0]):
            print(f"[ERROR] Invalid CF data line {line_num}: {line}")
            sys.exit(1)
        cf_list.append(normalize_hex(fields[0]))
    return cf_list


def load_toctou_ranges(toctou_path):
    """Load TOCTOU ranges as closed intervals."""
    lines = read_file_lines(toctou_path)
    ranges = []
    for line_num, line in enumerate(lines, start=1):
        rng = parse_range_line(line)
        if rng is None:
            print(f"[ERROR] Invalid TOCTOU range line {line_num}: {line}")
            sys.exit(1)
        ranges.append(rng)
    return ranges


def load_df_paths(df_path):
    """Load DF ranges grouped by 'call-ret Path x:' headers."""
    lines = read_file_lines(df_path)
    paths = []
    current_ranges = []
    for line_num, line in enumerate(lines, start=1):
        if line.lower().startswith("call-ret path"):
            if current_ranges:
                paths.append(current_ranges)
            current_ranges = []
            continue
        rng = parse_range_line(line)
        if rng is None:
            print(f"[ERROR] Invalid DF range line {line_num}: {line}")
            sys.exit(1)
        current_ranges.append(rng)
    if current_ranges:
        paths.append(current_ranges)
    print(f"[INFO] Loaded {len(paths)} call-ret Path(s) from {df_path}")
    return paths


def verify_cf_toctou_mode(runtime_path, cf_path, toctou_path):
    """Verify runtime data against CF data and TOCTOU ranges."""
    print("\n" + "=" * 60)
    print("Starting CF+TOCTOU Mode Verification")
    print("=" * 60)

    runtime_lines = read_file_lines(runtime_path)
    cf_list = load_cf_data(cf_path)
    toctou_ranges = load_toctou_ranges(toctou_path)

    if len(runtime_lines) != len(cf_list) or len(runtime_lines) != len(toctou_ranges):
        print("[FAILED] Line count mismatch among runtime, CF, and TOCTOU data")
        print(f"  Runtime lines: {len(runtime_lines)}")
        print(f"  CF lines: {len(cf_list)}")
        print(f"  TOCTOU lines: {len(toctou_ranges)}")
        return False

    failures = []
    for idx, line in enumerate(runtime_lines, start=1):
        fields = split_fields(line)
        if len(fields) != 2 or not CF_HEX_RE.match(fields[0]) or not CF_HEX_RE.match(fields[1]):
            failures.append((idx, "invalid_runtime", line))
            continue

        cf_token = normalize_hex(fields[0])
        toctou_value = parse_hex_value(fields[1])
        expected_cf = cf_list[idx - 1]
        min_r, max_r = toctou_ranges[idx - 1]

        if cf_token != expected_cf:
            failures.append((idx, "cf_mismatch", line, expected_cf))
            continue

        if not (min_r <= toctou_value <= max_r):
            failures.append((idx, "toctou_out", line, (min_r, max_r)))

    if failures:
        print(f"\n[FAILED] CF+TOCTOU verification failed! {len(failures)} issue(s):\n")
        for entry in failures[:20]:
            if entry[1] == "invalid_runtime":
                _, _, line = entry
                print(f"  Line {entry[0]} invalid runtime format: {line}")
            elif entry[1] == "cf_mismatch":
                _, _, line, expected_cf = entry
                print(f"  Line {entry[0]} CF mismatch: {line}")
                print(f"    Expected CF: {expected_cf}")
            else:
                _, _, line, expected = entry
                min_r, max_r = expected
                print(f"  Line {entry[0]} TOCTOU out of range: {line}")
                print(f"    Expected range: {min_r}--{max_r}")
        if len(failures) > 20:
            print(f"  ... and {len(failures) - 20} more issue(s)")
        return False

    print("\n[SUCCESS] CF+TOCTOU verification passed!")
    return True


def verify_df_mode(runtime_path, cf_path, df_path, toctou_path=None):
    """Verify runtime data against CF data, DF path ranges, and optional TOCTOU write counts."""
    print("\n" + "=" * 60)
    print("Starting CF+DF Mode Verification")
    print("=" * 60)

    runtime_lines = read_file_lines(runtime_path)
    cf_list = load_cf_data(cf_path)
    df_paths = load_df_paths(df_path)
    toctou_ranges = load_toctou_ranges(toctou_path) if toctou_path else None

    failures = []
    pending_markers = []
    cf_index = 0

    for line_num, line in enumerate(runtime_lines, start=1):
        fields = split_fields(line)
        if not fields or len(fields) > 2 or not all(CF_HEX_RE.match(f) for f in fields):
            failures.append((line_num, "invalid_runtime", line))
            continue

        token = normalize_hex(fields[0])

        if len(fields) == 1 and DF_MARKER_RE.match(token):
            pending_markers.append((line_num, token))
            continue

        if CF_EVENT_RE.match(token):
            if cf_index >= len(cf_list):
                failures.append((line_num, "extra_cf", line))
                pending_markers = []
                continue

            expected_cf = cf_list[cf_index]
            if token != expected_cf:
                failures.append((line_num, "cf_mismatch", line, expected_cf))
                pending_markers = []
                continue

            if toctou_ranges is not None:
                if len(fields) != 2:
                    failures.append((line_num, "missing_toctou", line))
                elif cf_index >= len(toctou_ranges):
                    failures.append((line_num, "extra_toctou", line))
                else:
                    toctou_val = parse_hex_value(fields[1])
                    min_c, max_c = toctou_ranges[cf_index]
                    if not (min_c <= toctou_val <= max_c):
                        failures.append((line_num, "toctou_out", line, (min_c, max_c), toctou_val))

            path_index = cf_index
            if path_index >= len(df_paths):
                failures.append((line_num, "missing_path", line, path_index + 1))
                pending_markers = []
                cf_index += 1
                continue

            ranges = df_paths[path_index]
            marker_count = len(pending_markers)
            range_count = len(ranges)

            for idx, (marker_line, marker_token) in enumerate(pending_markers):
                if idx < range_count:
                    min_r, max_r = ranges[idx]
                    value = parse_hex_value(marker_token)
                    if not (min_r <= value <= max_r):
                        failures.append((
                            marker_line,
                            "df_out",
                            marker_token,
                            (min_r, max_r),
                            path_index + 1,
                            line_num,
                            line,
                        ))

            if marker_count > range_count:
                failures.append((
                    line_num,
                    "df_marker_count_mismatch",
                    path_index + 1,
                    marker_count,
                    range_count,
                    line,
                ))

            if range_count > marker_count:
                failures.append((
                    line_num,
                    "df_missing_marker",
                    path_index + 1,
                    marker_count,
                    range_count,
                    line,
                ))

            pending_markers = []
            cf_index += 1
            continue

        failures.append((line_num, "unknown_token", line))

    if pending_markers:
        failures.append((pending_markers[0][0], "dangling_markers", len(pending_markers)))

    if cf_index != len(cf_list):
        failures.append((0, "missing_cf", cf_index, len(cf_list)))

    if failures:
        print(f"\n[FAILED] CF+DF verification failed! {len(failures)} issue(s):\n")
        for entry in failures[:30]:
            kind = entry[1]
            if kind == "invalid_runtime":
                print(f"  Line {entry[0]} invalid runtime format: {entry[2]}")
            elif kind == "extra_cf":
                print(f"  Line {entry[0]} extra CF event not in CF data: {entry[2]}")
            elif kind == "cf_mismatch":
                print(f"  Line {entry[0]} CF mismatch: {entry[2]}")
                print(f"    Expected CF: {entry[3]}")
            elif kind == "toctou_out":
                min_c, max_c = entry[3]
                print(f"  Line {entry[0]} TOCTOU write count {entry[4]} out of range {min_c}--{max_c}: {entry[2]}")
            elif kind in {"missing_toctou", "extra_toctou"}:
                print(f"  Line {entry[0]} TOCTOU field error ({kind}): {entry[2]}")
            elif kind == "missing_path":
                print(f"  Line {entry[0]} missing DF path for CF index {entry[3]}: {entry[2]}")
            elif kind == "df_out":
                min_r, max_r = entry[3]
                print(
                    f"  Line {entry[0]} DF marker {entry[2]} not in range {min_r}--{max_r}"
                    f" for Path {entry[4]}"
                )
                print(f"    Associated with CF line {entry[5]}: {entry[6]}")
            elif kind == "df_no_range":
                print(
                    f"  Line {entry[0]} DF marker {entry[2]} has no corresponding range for Path {entry[3]}"
                )
                print(f"    Associated with CF line {entry[4]}: {entry[5]}")
            elif kind == "df_missing_marker":
                print(
                    f"  Line {entry[0]} missing DF markers for Path {entry[2]}"
                    f" (markers={entry[3]}, ranges={entry[4]})"
                )
                print(f"    Associated with CF line {entry[5]}")
            elif kind == "df_marker_count_mismatch":
                print(
                    f"  Line {entry[0]} DF marker count exceeds ranges for Path {entry[2]}"
                    f" (markers={entry[3]}, ranges={entry[4]})"
                )
                print(f"    Associated with CF line {entry[5]}")
            elif kind == "dangling_markers":
                print(f"  Line {entry[0]} has {entry[2]} DF markers with no following CF event")
            elif kind == "missing_cf":
                print(f"  Missing CF events in runtime (matched={entry[2]}, expected={entry[3]})")
            else:
                print(f"  Line {entry[0]} unknown runtime token: {entry[2]}")

        if len(failures) > 30:
            print(f"  ... and {len(failures) - 30} more issue(s)")
        return False

    print("\n[SUCCESS] CF+DF verification passed!")
    return True


def verify_unified_trace(trace: dict, db: dict) -> dict:
    violations = []

    r5_db = db.get("r5_ranges", {})
    for ev in trace.get("r5_reads", []):
        pc_key = f"0x{int(ev['pc'], 0) if isinstance(ev['pc'], str) else int(ev['pc']):04x}"
        val = ev["value"]
        entry = r5_db.get(pc_key)
        if entry is None:
            violations.append({"kind": "df_unknown_pc", "pc": pc_key, "value": val})
            continue
        intervals = entry.get("intervals", [])
        if intervals and not any(iv["min"] <= val <= iv["max"] for iv in intervals):
            violations.append({
                "kind": "df_out_of_range",
                "pc": pc_key,
                "value": val,
                "allowed": [[iv["min"], iv["max"]] for iv in intervals],
            })

    wc_db = db.get("write_counts", {})
    for ev in trace.get("transfer_write_counts", []):
        pc_key = f"0x{int(ev['pc'], 0) if isinstance(ev['pc'], str) else int(ev['pc']):04x}"
        cnt = int(ev["write_count"])
        intervals = wc_db.get(pc_key)
        if intervals is None:
            violations.append({"kind": "toctou_unknown_transfer_pc", "pc": pc_key, "write_count": cnt})
            continue
        if not any(low <= cnt <= high for low, high in intervals):
            violations.append({
                "kind": "toctou_count_out_of_range",
                "pc": pc_key,
                "write_count": cnt,
                "allowed": intervals,
            })

    wa_db = db.get("write_addr_ranges", {})
    site_ranges = wa_db.get("site_ranges", {})
    global_ranges = wa_db.get("global_ranges", [])
    for ev in trace.get("write_addrs", []):
        site_pc = int(ev["site_ret_pc"], 0) if isinstance(ev["site_ret_pc"], str) else int(ev["site_ret_pc"])
        addr = int(ev["target_addr"], 0) if isinstance(ev["target_addr"], str) else int(ev["target_addr"])
        site_key = f"0x{site_pc:04x}"
        if addr >= 0x4400 or (0x1000 <= addr <= 0x2BFF) or (0x0500 <= addr <= 0x054F) or (0x0140 <= addr <= 0x0147):
            violations.append({"kind": "toctou_write_addr_forbidden", "site_ret_pc": site_key, "target_addr": hex(addr)})
            continue
        if site_key in site_ranges:
            allowed = site_ranges[site_key].get("ranges", [])
            if not any(low <= addr <= high for low, high in allowed):
                violations.append({
                    "kind": "toctou_write_addr_violation",
                    "site_ret_pc": site_key,
                    "target_addr": hex(addr),
                    "allowed": [[hex(lo), hex(hi)] for lo, hi in allowed],
                })
        elif global_ranges:
            if not any(low <= addr <= high for low, high in global_ranges):
                violations.append({
                    "kind": "toctou_write_addr_global_violation",
                    "site_ret_pc": site_key,
                    "target_addr": hex(addr),
                })

    return {
        "accepted": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


STREAM_VARIANT = 'full_CADA'


def parse_snapshots(data, algorithm):
    if algorithm not in ('xor', 'sha256'):
        raise ValueError('Unknown evidence algorithm')
    width = 8 if algorithm == 'xor' else 64
    end = b'T\n\r'
    header = re.compile(rb'([0-9A-Fa-f]{%d}) ([0-9A-Fa-f]{4}) T\n\r' % width)
    marker = re.compile(rb'([0-9A-Fa-f]{2}) T\n\r')
    snapshots = []
    pos = 0
    while pos < len(data):
        match = header.match(data, pos)
        if not match:
            raise ValueError(f'Expected a measurement and count at byte {pos}')
        pos = match.end()
        raw = bytearray()
        while not data.startswith(end, pos):
            item = marker.match(data, pos)
            if not item or len(raw) >= 16384:
                raise ValueError(f'Invalid or incomplete log at byte {pos}')
            raw.append(int(item[1], 16))
            pos = item.end()
        pos += len(end)
        if len(raw) % 2:
            raise ValueError('Incomplete 16-bit read value')
        reads = [raw[i] * 256 + raw[i+1] for i in range(0, len(raw), 2)]
        snapshots.append((match[1].decode('ascii').lower(), int(match[2], 16), reads))
    if not snapshots:
        raise ValueError('No snapshots')
    return snapshots


def checked_ranges(ranges):
    if not isinstance(ranges, list) or not ranges:
        raise ValueError('Expected a nonempty interval set')
    if type(ranges[0]) is int:
        ranges = [ranges]
    for pair in ranges:
        if not (isinstance(pair, list) and len(pair) == 2 and all(type(x) is int for x in pair)
                and 0 <= pair[0] <= pair[1] <= 65535):
            raise ValueError('Expected closed intervals in the unsigned 16-bit domain')
    return ranges


def reference_paths(db, pool):
    if db.get('schema') != 'cada-evidence-v1' or db.get('variant') != STREAM_VARIANT:
        raise ValueError('Expected a matching cada-evidence-v1 reference')
    if pool not in ('T', 'U', 'R') or db.get('algorithm') not in ('xor', 'sha256'):
        raise ValueError('Invalid pool or algorithm')
    width = 8 if db['algorithm'] == 'xor' else 64
    paths = []
    for path in db['paths']:
        if path['pool'] not in ('T', 'U') or not isinstance(path['events'], list) or not path['events']:
            raise ValueError('Expected a key pool and an ordered event list')
        if pool != 'R' and path['pool'] != pool:
            continue
        events = []
        for item in path['events']:
            token = item['cfm'].lower()
            if len(token) != width or not CF_HEX_RE.fullmatch(token):
                raise ValueError('Invalid reference measurement')
            writes = checked_ranges(item['writes']) if STREAM_VARIANT != 'TOCTOU-off_CADA' else [[0, 0]]
            values = item.get('reads', []) if STREAM_VARIANT == 'DFA-off_CADA' else item['reads']
            if not isinstance(values, list) or (STREAM_VARIANT == 'DFA-off_CADA' and values):
                raise ValueError('Invalid read profile for this variant')
            events.append((token, writes, [checked_ranges(v) for v in values]))
        paths.append(events)
    if not paths:
        raise ValueError('No reference paths for the selected pool')
    return paths


def in_ranges(value, ranges):
    return any(lo <= value <= hi for lo, hi in ranges)


class SnapshotVerifier:
    def __init__(self, db, pool):
        self.paths = reference_paths(db, pool)
        self.states = {(i, -1) for i in range(len(self.paths))}

    def observe(self, sample):
        token, writes, reads = sample
        candidates = set()
        for i, previous in self.states:
            pos = 0
            for j in range(max(0, previous), len(self.paths[i])):
                expected, counts, profile = self.paths[i][j]
                if j > previous:
                    if pos + len(profile) > len(reads):
                        break
                    if any(not in_ranges(reads[pos+k], ranges) for k, ranges in enumerate(profile)):
                        break
                    pos += len(profile)
                if pos == len(reads) and token == expected and in_ranges(writes, counts):
                    candidates.add((i, j))
        self.states = candidates
        return bool(candidates)


def verify_snapshots(data, db, pool):
    verifier = SnapshotVerifier(db, pool)
    samples = parse_snapshots(data, db['algorithm'])
    for number, sample in enumerate(samples, 1):
        if not verifier.observe(sample):
            return {'accepted': False, 'failed_snapshot': number, 'remaining_paths': 0}
    return {'accepted': True, 'snapshots': len(samples), 'remaining_paths': len({i for i, _ in verifier.states})}


def run_stream(args):
    if len(args) != 3:
        print('Usage: database_verify.py stream <capture.bin> <reference.json> <T|U|R>')
        return 1
    try:
        with open(args[0], 'rb') as f:
            data = f.read()
        with open(args[1], encoding='utf-8') as f:
            db = json.load(f)
        result = verify_snapshots(data, db, args[2])
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        result = {'accepted': False, 'error': str(exc)}
    print(json.dumps(result, indent=2))
    return 0 if result['accepted'] else 1


def main():
    """Main function."""
    if len(sys.argv) == 1 or sys.argv[1] in {"-h", "--help"}:
        print("Usage:")
        print("  Session mode: python database_verify.py stream <capture.bin> <reference.json> <T|U|R>")
        print("  CF+TOCTOU mode: python database_verify.py cf <runtime_data> <CF_data> <TOCTOU_data>")
        print("  CF+DF mode:     python database_verify.py df <runtime> <CF> <DF> [TOCTOU_data]")
        print("  Unified mode:   python database_verify.py unified <trace.json> <verifier_db.json>")
        sys.exit(0 if len(sys.argv) > 1 else 1)

    mode = sys.argv[1].lower()
    if mode == "stream":
        sys.exit(run_stream(sys.argv[2:]))
    if mode == "unified":
        if len(sys.argv) != 4:
            print("[ERROR] Unified mode requires 3 arguments: python database_verify.py unified <trace.json> <verifier_db.json>")
            sys.exit(1)
        with open(sys.argv[2], "r", encoding="utf-8") as f:
            trace = json.load(f)
        with open(sys.argv[3], "r", encoding="utf-8") as f:
            db = json.load(f)
        result = verify_unified_trace(trace, db)
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["accepted"] else 1)
    if mode == "cf":
        if len(sys.argv) != 5:
            print("[ERROR] CF+TOCTOU mode requires 4 arguments: python database_verify.py cf <runtime_data> <CF_data> <TOCTOU_data>")
            sys.exit(1)
        runtime_path = sys.argv[2]
        cf_path = sys.argv[3]
        toctou_path = sys.argv[4]
        success = verify_cf_toctou_mode(runtime_path, cf_path, toctou_path)
        sys.exit(0 if success else 1)

    if mode == "df":
        if len(sys.argv) not in (5, 6):
            print("[ERROR] CF+DF mode requires 4 or 5 arguments: python database_verify.py df <runtime> <CF> <DF> [TOCTOU_data]")
            sys.exit(1)
        runtime_path = sys.argv[2]
        cf_path = sys.argv[3]
        df_path = sys.argv[4]
        toctou_path = sys.argv[5] if len(sys.argv) == 6 else None
        success = verify_df_mode(runtime_path, cf_path, df_path, toctou_path)
        sys.exit(0 if success else 1)

    print("[ERROR] Unknown mode. See --help for available modes.")
    sys.exit(1)


if __name__ == "__main__":
    main()

