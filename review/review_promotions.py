"""从两版审核日志复核活动、规则与位置。仅输出编号及差异。"""

import csv
import json
from pathlib import Path


def load(folder):
    root = Path(folder)
    rules = json.loads((root / "data/rules.json").read_text(encoding="utf8"))
    hidden = {
        r["rule_id"]
        for r in rules
        if r["dimension"] == "diversity" and r["priority"] in ("P2", "P3")
    }

    def tags(text):
        return set(text.split(",")) - {"", "—"}

    with (root / "reports/holdout_review.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        raw = list(csv.DictReader(f))
    lines = {(r["活动"], r["版本"]): r for r in raw}
    cases = sorted({i for i, v in lines})
    assert len(cases) * 2 == len(lines) == len(raw)
    result = []
    for i in cases:
        a, b = lines[i, "v1"], lines[i, "v2"]
        assert a["标准"] == b["标准"]
        expected = tags(a["标准"])

        def correct(r, pred, expected=expected):
            return r["技术失败"] == "False" and pred == expected

        old, new = tags(a["输出"]), tags(b["输出"])
        edit = {x for x in new if x.split("@")[0] not in hidden}
        result.append(
            [
                i,
                b["分层"],
                correct(a, old),
                correct(b, new),
                correct(b, edit),
                len(new - expected),
                len(edit - expected),
                len((expected & new) - edit),
                ", ".join(sorted(new - expected)),
                ", ".join(sorted(expected - new)),
                ", ".join(sorted((expected & new) - edit)),
            ]
        )
    return result
