#!/usr/bin/env python3
"""Render the standard-library status summary from the single data file.

Usage:
    python3 scripts/render_stdlib_benchmarks.py           # update README sections
    python3 scripts/render_stdlib_benchmarks.py --check   # verify they are in sync

The authoritative data lives in website/data/stdlib-benchmarks.json.  This
script validates it and updates the block between the STDLIB_BENCH markers in
README.md (English) and README.zh-CN.md (Chinese).  Python 3 standard library
only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "website" / "data" / "stdlib-benchmarks.json"
DOC_PATH = "docs/STDLIB_BENCHMARKS.md"
SITE_PROGRESS_URL = "https://antruly.github.io/AnLang/#progress"
START_MARKER = "<!-- STDLIB_BENCH_START -->"
END_MARKER = "<!-- STDLIB_BENCH_END -->"

EXPECTED_IDS = [
    "anjson",
    "anhttp1",
    "anhttp2",
    "anhttp3",
    "anquic",
    "anwebsocket",
    "angrpc",
    "anio",
]
EXPECTED_COLUMNS = ["anlang", "c", "cpp", "rust", "go", "python"]
STATES = {"pass", "partial", "fail"}
TONES = {"good", "partial", "muted", "bad"}

README_TARGETS = [
    (ROOT / "README.md", "en"),
    (ROOT / "README.zh-CN.md", "zh"),
]


class ValidationError(Exception):
    pass


def _require(obj, key, path, types=None):
    if not isinstance(obj, dict):
        raise ValidationError(f"{path}: expected object")
    if key not in obj:
        raise ValidationError(f"{path}: missing required field '{key}'")
    value = obj[key]
    if types is not None and not isinstance(value, types):
        raise ValidationError(
            f"{path}.{key}: expected {types.__name__ if isinstance(types, type) else types}, "
            f"got {type(value).__name__}"
        )
    if isinstance(value, str) and not value.strip():
        raise ValidationError(f"{path}.{key}: must be a non-empty string")
    return value


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_data(data):
    """Validate the fixed schema. Raises ValidationError with a clear path."""
    if not isinstance(data, dict):
        raise ValidationError("root: expected a JSON object")
    for key in [
        "schema_version",
        "updated_at",
        "source_note",
        "targets",
        "libraries",
        "language_comparison",
    ]:
        _require(data, key, "root")
    if not isinstance(data["schema_version"], int):
        raise ValidationError("root.schema_version: expected integer")
    if not isinstance(data["updated_at"], str) or not data["updated_at"].strip():
        raise ValidationError("root.updated_at: expected non-empty string (YYYY-MM-DD)")

    source_note = data["source_note"]
    if not isinstance(source_note, dict):
        raise ValidationError("root.source_note: expected object with zh/en")
    for lang in ("zh", "en"):
        _require(source_note, lang, "root.source_note", str)

    targets = data["targets"]
    for key in ("min_ratio", "stretch_ratio"):
        if not _is_number(_require(targets, key, "root.targets")):
            raise ValidationError(f"root.targets.{key}: expected number")
    for lang in ("zh", "en"):
        _require(targets, f"note_{lang}", "root.targets", str)

    if "stdlib_modules" in data:
        if not isinstance(data["stdlib_modules"], int) or data["stdlib_modules"] <= 0:
            raise ValidationError("root.stdlib_modules: expected positive integer")

    libraries = _require(data, "libraries", "root", list)
    if len(libraries) != 8:
        raise ValidationError(
            f"root.libraries: expected exactly 8 libraries, got {len(libraries)}"
        )
    seen = []
    for i, lib in enumerate(libraries):
        path = f"root.libraries[{i}]"
        if not isinstance(lib, dict):
            raise ValidationError(f"{path}: expected object")
        for key in [
            "id",
            "name",
            "repo",
            "stdlib",
            "reference",
            "summary_zh",
            "summary_en",
            "functional",
            "metrics",
            "progress",
            "in_progress",
            "stage_zh",
            "stage_en",
        ]:
            _require(lib, key, path)
        lib_id = lib["id"]
        seen.append(lib_id)
        if lib["stdlib"] not in ("vendored", "independent"):
            raise ValidationError(
                f"{path}.stdlib: expected 'vendored' or 'independent', got {lib['stdlib']!r}"
            )
        if not isinstance(lib["repo"], str) or not lib["repo"].startswith(
            "https://github.com/Antruly/"
        ):
            raise ValidationError(f"{path}.repo: expected an Antruly GitHub URL")
        if not isinstance(lib["in_progress"], bool):
            raise ValidationError(f"{path}.in_progress: expected boolean")
        for key in ("gaps_zh", "gaps_en"):
            if key in lib and (not isinstance(lib[key], str) or not lib[key].strip()):
                raise ValidationError(f"{path}.{key}: expected non-empty string")

        func = _require(lib, "functional", path, dict)
        fpath = f"{path}.functional"
        for key in [
            "label_zh",
            "label_en",
            "passed",
            "total",
            "unit",
            "evidence_zh",
            "evidence_en",
            "state",
        ]:
            _require(func, key, fpath)
        for key in ("passed", "total"):
            if not _is_number(func[key]):
                raise ValidationError(f"{fpath}.{key}: expected number")
        if func["total"] <= 0:
            raise ValidationError(f"{fpath}.total: expected positive number")
        if func["state"] not in STATES:
            raise ValidationError(
                f"{fpath}.state: expected one of {sorted(STATES)}, got {func['state']!r}"
            )

        metrics = _require(lib, "metrics", path, list)
        if not metrics:
            raise ValidationError(f"{path}.metrics: expected at least one metric")
        for j, metric in enumerate(metrics):
            mpath = f"{path}.metrics[{j}]"
            for key in [
                "label",
                "current",
                "reference",
                "unit",
                "ratio",
                "target",
                "stretch",
                "better",
                "note_zh",
                "note_en",
            ]:
                _require(metric, key, mpath)
            for key in ("ratio", "target", "stretch"):
                if not _is_number(metric[key]) or metric[key] <= 0:
                    raise ValidationError(f"{mpath}.{key}: expected positive number")
            if metric["better"] not in ("higher", "lower"):
                raise ValidationError(
                    f"{mpath}.better: expected 'higher' or 'lower', got {metric['better']!r}"
                )

        progress = _require(lib, "progress", path, list)
        if not progress:
            raise ValidationError(f"{path}.progress: expected at least one item")
        p_ids = set()
        for j, item in enumerate(progress):
            ppath = f"{path}.progress[{j}]"
            for key in [
                "id",
                "label_zh",
                "label_en",
                "current",
                "target",
                "unit",
                "direction",
                "state",
                "over_target",
                "note_zh",
                "note_en",
            ]:
                _require(item, key, ppath)
            if item["id"] in p_ids:
                raise ValidationError(f"{ppath}.id: duplicate progress id {item['id']!r}")
            p_ids.add(item["id"])
            for key in ("current", "target"):
                if not _is_number(item[key]):
                    raise ValidationError(f"{ppath}.{key}: expected number")
            if item["direction"] not in ("higher", "lower"):
                raise ValidationError(f"{ppath}.direction: expected 'higher' or 'lower'")
            if item["state"] not in STATES:
                raise ValidationError(f"{ppath}.state: expected pass/partial/fail")
            if not isinstance(item["over_target"], bool):
                raise ValidationError(f"{ppath}.over_target: expected boolean")

    if seen != EXPECTED_IDS:
        raise ValidationError(
            "root.libraries: expected ids in order "
            f"{EXPECTED_IDS}, got {seen}"
        )
    vendored = [lib["id"] for lib in libraries if lib["stdlib"] == "vendored"]
    independent = [lib["id"] for lib in libraries if lib["stdlib"] == "independent"]
    if len(vendored) != 6 or len(independent) != 2:
        raise ValidationError(
            "root.libraries: expected 6 vendored + 2 independent, got "
            f"{len(vendored)} vendored ({vendored}) and {len(independent)} independent ({independent})"
        )
    if any(lib["id"] == "anjson" and not lib["in_progress"] for lib in libraries):
        raise ValidationError("root.libraries[anjson].in_progress: expected true")
    if any(lib["id"] == "anio" and not lib["in_progress"] for lib in libraries):
        raise ValidationError("root.libraries[anio].in_progress: expected true")
    for lib in libraries:
        if lib["id"] not in ("anjson", "anio") and lib["in_progress"]:
            raise ValidationError(
                f"root.libraries[{lib['id']}].in_progress: only anjson and anio are active"
            )

    comparison = _require(data, "language_comparison", "root", dict)
    cols = _require(comparison, "columns", "root.language_comparison", list)
    col_ids = [c.get("id") if isinstance(c, dict) else None for c in cols]
    if col_ids != EXPECTED_COLUMNS:
        raise ValidationError(
            "root.language_comparison.columns: expected ids "
            f"{EXPECTED_COLUMNS}, got {col_ids}"
        )
    for c in cols:
        _require(c, "label", "root.language_comparison.columns[]", str)
    for lang in ("zh", "en"):
        _require(comparison, f"disclaimer_{lang}", "root.language_comparison", str)
    rows = _require(comparison, "rows", "root.language_comparison", list)
    if not rows:
        raise ValidationError("root.language_comparison.rows: expected at least one row")
    for i, row in enumerate(rows):
        rpath = f"root.language_comparison.rows[{i}]"
        for key in ("id", "label_zh", "label_en", "note_zh", "note_en", "values"):
            _require(row, key, rpath)
        values = row["values"]
        if not isinstance(values, dict):
            raise ValidationError(f"{rpath}.values: expected object")
        for col in EXPECTED_COLUMNS:
            if col not in values:
                raise ValidationError(f"{rpath}.values: missing column '{col}'")
            v = values[col]
            vpath = f"{rpath}.values.{col}"
            for key in ("label_zh", "label_en", "tone"):
                _require(v, key, vpath, str)
            if v["tone"] not in TONES:
                raise ValidationError(
                    f"{vpath}.tone: expected one of {sorted(TONES)}, got {v['tone']!r}"
                )


def fmt_num(value):
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value)


def fmt_ratio(value):
    if not _is_number(value):
        return str(value)
    if abs(value) < 100:
        if abs(value - round(value, 2)) < 1e-9:
            return f"{value:.2f}"
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return f"{value:.1f}"


UNIT_ZH = {
    "cases": "项",
    "tests": "项",
    "checks": "项",
    "modules": "个模块",
    "lanes": "lane",
    "workloads": "workload",
    "corpora": "语料",
    "cells": "cell",
    "× latency ratio (anjson/yyjson)": "× 耗时比 (anjson/yyjson)",
    "× vs reference": "× 相对参考",
    "× vs best reference": "× 相对最佳参考",
    "× throughput range": "× 吞吐范围",
    "× wall ratio": "× wall 比值",
    "C++ reference": "C++ 参考",
    "best reference (per workload)": "最佳参考（按 workload）",
    "libuv (best)": "libuv（最佳）",
    "Asio (best)": "Asio（最佳）",
}


def unit_label(unit, lang):
    if lang == "zh":
        return UNIT_ZH.get(unit, unit)
    return unit


def value_text(value, lang):
    if _is_number(value):
        return fmt_num(value)
    return unit_label(str(value), lang)


def fmt_value_with_unit(value, unit, lang="en"):
    u = unit_label(unit, lang)
    if _is_number(value):
        return f"{fmt_num(value)} {u}".strip()
    # String values already carry their own meaning (e.g. "0.16–0.45").
    return f"{unit_label(str(value), lang)}" if str(value) in UNIT_ZH else str(value)


STATUS_SYMBOL = {"pass": "✓", "partial": "◐", "fail": "✗"}


def progress_state_symbol(item):
    if item["over_target"]:
        return "✓"
    return STATUS_SYMBOL.get(item["state"], "?")


def functional_state_label(state, lang):
    mapping = {
        "pass": ("通过", "Pass"),
        "partial": ("部分达标", "Partial"),
        "fail": ("未达", "Fail"),
    }
    zh, en = mapping[state]
    return zh if lang == "zh" else en


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def compact_unit(unit, lang):
    mapping = {
        "× latency ratio (anjson/yyjson)": ("× 耗时比", "× ratio"),
        "× vs reference": ("", ""),
        "× vs best reference": ("", ""),
        "× throughput range": ("× 吞吐", "× throughput"),
        "× wall ratio": ("× wall", "× wall"),
        "C++ reference": ("C++", "C++"),
    }
    if unit in mapping:
        return mapping[unit][0 if lang == "zh" else 1]
    return unit_label(unit, lang)


def format_metric_brief(metric, lang="en"):
    """One compact metric line: label: current vs reference → ratio×."""
    unit = metric["unit"]
    current = metric["current"]
    reference = metric["reference"]
    ratio = fmt_ratio(metric["ratio"])
    if unit.startswith("×"):
        cur = fmt_num(current) if _is_number(current) else value_text(current, lang)
        ref = fmt_num(reference) if _is_number(reference) else value_text(reference, lang)
        suffix = compact_unit(unit, lang)
        left = f"{cur} vs {ref}" + (f" {suffix}" if suffix else "")
        return f"{metric['label']}: {left} → {ratio}×"
    short_unit = compact_unit(unit, lang)
    cur = (
        f"{fmt_num(current)} {short_unit}".strip()
        if _is_number(current)
        else value_text(current, lang)
    )
    ref = (
        f"{fmt_num(reference)} {short_unit}".strip()
        if _is_number(reference)
        else value_text(reference, lang)
    )
    return f"{metric['label']}: {cur} vs {ref} → {ratio}×"


def featured_metrics(metrics, limit=2):
    """Show up to `limit` featured metrics, keeping the weakest featured item.

    Curated featured items come first in the data.  When there are more than
    `limit`, keep the first one plus the lowest-ratio item so a known gap
    (e.g. angrpc large-frame C ABI, anio DNS, anwebsocket pmd) stays visible
    in the compact README table.
    """
    featured = [m for m in metrics if m.get("featured")]
    if not featured:
        return metrics[:limit]
    if len(featured) <= limit:
        return featured
    head = featured[: limit - 1]
    rest = featured[limit - 1 :]
    weakest = min(rest, key=lambda m: m["ratio"])
    if weakest in head:
        return featured[:limit]
    return head + [weakest]


# Short labels for progress items whose full data label is too long for the
# README summary table.  Unknown ids fall back to the data label.
PROGRESS_SHORT_LABELS = {
    "read_query_corpus": ("读/查询", "read/query"),
    "insitu_corpus": ("INSITU", "INSITU"),
    "pool_corpus": ("pool", "pool"),
    "bench_cells": ("基准 cell", "bench cells"),
    "timer_cells": ("timer", "timer"),
    "tcp_cells": ("TCP", "TCP"),
    "file_cells": ("file ≥1.0×", "file ≥1.0×"),
    "dns_burst": ("DNS burst ≥1.0×", "DNS burst ≥1.0×"),
    "dns_warm": ("DNS warm-cache ≥1.0×", "DNS warm-cache ≥1.0×"),
    "io_uring": ("io_uring ≥1.0×", "io_uring ≥1.0×"),
}


def progress_brief(item, lang):
    short = PROGRESS_SHORT_LABELS.get(item["id"])
    if short is not None:
        label = short[0 if lang == "zh" else 1]
    else:
        label = item["label_zh"] if lang == "zh" else item["label_en"]
    return (
        f"{label} {fmt_num(item['current'])}/{fmt_num(item['target'])} "
        f"{progress_state_symbol(item)}"
    )


def render_markdown(data, lang):
    zh = lang == "zh"
    libs = data["libraries"]
    lines = []
    if zh:
        lines.append(
            f"数据来源：`website/data/stdlib-benchmarks.json`（更新于 {data['updated_at']}）。"
            f"{data['source_note']['zh']}"
        )
        lines.append("")
        lines.append(
            "口径：" + data["targets"]["note_zh"] +
            " 功能覆盖不等于生态成熟度/性能排名。"
        )
        lines.append("")
        lines.append(
            "`anio`/`anjson` 为开发中（官网 `#progress` 有动画展示）；其余 6 个库待合并验收。"
            "`anquic` 与 `anwebsocket` 目前是独立仓库，尚未由 `std.*` 导出。"
        )
        lines.append("")
        headers = [
            "库",
            "标准库接入",
            "功能测试",
            "代表性能（当前 vs 基准 → 倍数）",
            "目标线状态",
            "摘要",
            "开发中",
        ]
    else:
        lines.append(
            f"Data source: `website/data/stdlib-benchmarks.json` (updated {data['updated_at']}). "
            f"{data['source_note']['en']}"
        )
        lines.append("")
        lines.append(
            "Definitions: " + data["targets"]["note_en"] +
            " Feature coverage is not ecosystem maturity or a performance ranking."
        )
        lines.append("")
        lines.append(
            "`anio` and `anjson` are in development (animated on the website `#progress` section); "
            "the other 6 libraries await merge and acceptance. `anquic` and `anwebsocket` are "
            "independent repositories, not yet exported by `std.*`."
        )
        lines.append("")
        headers = [
            "Library",
            "Stdlib integration",
            "Functional tests",
            "Representative performance (current vs reference → ratio)",
            "Target status",
            "Summary",
            "In development",
        ]
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")

    for lib in libs:
        if lib["stdlib"] == "vendored":
            export = lib.get("stdlib_export") or ""
            if zh:
                stdlib_text = (
                    f"已接入 `{export}`（vendored）" if export else "已接入标准库（vendored）"
                )
            else:
                stdlib_text = (
                    f"Integrated `{export}` (vendored)" if export else "Integrated (vendored)"
                )
        else:
            stdlib_text = (
                "独立仓库（尚未由 `std.*` 导出）"
                if zh
                else "Independent repository (not exported by `std.*`)"
            )
        lib_cell = f"[{lib['name']}]({lib['repo']})"

        func = lib["functional"]
        func_unit = unit_label(func["unit"], lang)
        func_cell = (
            f"{fmt_num(func['passed'])}/{fmt_num(func['total'])} {func_unit}"
            f" · {functional_state_label(func['state'], lang)}"
            f" {STATUS_SYMBOL.get(func['state'], '?')}"
        )

        perf_items = featured_metrics(lib["metrics"])
        perf_cell = "<br>".join(cell(format_metric_brief(m, lang)) for m in perf_items)

        progress_lines = []
        for p in lib["progress"]:
            # The functional test line is already shown in the Functional tests
            # column; keep Target status focused on target lines.
            if (
                _is_number(p["current"])
                and p["current"] == func["passed"]
                and p["target"] == func["total"]
            ):
                continue
            progress_lines.append(progress_brief(p, lang))
        target_cell = ("；" if zh else "; ").join(
            cell(x) for x in progress_lines
        )

        summary = lib["summary_zh"] if zh else lib["summary_en"]
        if lib["in_progress"]:
            dev_cell = "是" if zh else "Yes"
        else:
            dev_cell = "否（待合并验收）" if zh else "No (pending merge & acceptance)"

        row = [
            cell(lib_cell),
            cell(stdlib_text),
            cell(func_cell),
            cell(perf_cell),
            cell(target_cell),
            cell(summary),
            cell(dev_cell),
        ]
        lines.append("| " + " | ".join(row) + " |")

    lines.append("")
    if zh:
        lines.append(
            f"状态符号：✓ 达标/过线 · ◐ 部分达标 · ✗ 未达。完整明细见 "
            f"[{DOC_PATH}]({DOC_PATH})；交互式进度看板与跨语言对比见官网 "
            f"[`#progress`]({SITE_PROGRESS_URL})。"
        )
    else:
        lines.append(
            f"Status symbols: ✓ met/over target · ◐ partial · ✗ below target. "
            f"Full details: [{DOC_PATH}]({DOC_PATH}); interactive progress board and "
            f"cross-language comparison: website [`#progress`]({SITE_PROGRESS_URL})."
        )
    return "\n".join(lines)


def update_readme(path, lang, data, check):
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(START_MARKER) + r"(.*?)" + re.escape(END_MARKER), re.S
    )
    matches = pattern.findall(text)
    if len(matches) != 1:
        raise ValidationError(
            f"{path.relative_to(ROOT)}: expected exactly one {START_MARKER} ... "
            f"{END_MARKER} block, found {len(matches)}"
        )
    rendered = render_markdown(data, lang)
    replacement = f"{START_MARKER}\n{rendered}\n{END_MARKER}"
    new_text = pattern.sub(lambda _m: replacement, text, count=1)
    if check:
        if new_text != text:
            return False
        return True
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        print(f"updated {path.relative_to(ROOT)}")
    else:
        print(f"unchanged {path.relative_to(ROOT)}")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="only check that README sections match the JSON data",
    )
    parser.add_argument(
        "--data",
        default=str(DATA_PATH),
        help=f"path to the data file (default: {DATA_PATH.relative_to(ROOT)})",
    )
    args = parser.parse_args()

    data_path = Path(args.data)
    try:
        raw = data_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {data_path}: {exc}", file=sys.stderr)
        return 1
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(
            f"error: {data_path} is not valid JSON: line {exc.lineno} column {exc.colno}: {exc.msg}",
            file=sys.stderr,
        )
        return 1

    try:
        validate_data(data)
    except ValidationError as exc:
        print(f"error: invalid benchmark data: {exc}", file=sys.stderr)
        return 1

    if args.check:
        stale = []
        for path, lang in README_TARGETS:
            try:
                synced = update_readme(path, lang, data, check=True)
            except (OSError, ValidationError) as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 1
            if not synced:
                stale.append(str(path.relative_to(ROOT)))
        if stale:
            print(
                "error: README section is out of date: "
                + ", ".join(stale)
                + f". Run: python3 scripts/render_stdlib_benchmarks.py",
                file=sys.stderr,
            )
            return 1
        print("README sections are in sync with website/data/stdlib-benchmarks.json")
        return 0

    for path, lang in README_TARGETS:
        try:
            update_readme(path, lang, data, check=False)
        except (OSError, ValidationError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
