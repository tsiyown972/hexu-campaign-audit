"""营销活动审核复盘。复核原始记录，导出 CSV 和离线页面。"""

import csv
import json
import sys
from pathlib import Path

from review_promotions import load

root = Path(__file__).resolve().parent


def agg(rows, i):
    return sum(x[i] for x in rows)


def generate():
    a = load(sys.argv[1] if len(sys.argv) > 1 else root.parent)
    assert [agg(a, j) for j in range(2, 8)] == [36, 54, 54, 60, 29, 14]
    assert [sum(not s[j] for s in a if s[1] == "normal") for j in (2, 3)] == [7, 1]

    assert sum(not t[2] and t[3] for t in a) == 20
    assert sum(t[2] and not t[3] for t in a) == 2
    assert len(a) == 80

    panels = []

    def panel(
        tab,
        title,
        copy,
        stats,
        headers,
        rows,
        method,
        note,
        filter_name="筛选",
        default="全部",
    ):
        panels.append(
            {
                "tab": tab,
                "title": title,
                "copy": copy,
                "stats": stats,
                "heads": headers.split("|"),
                "rows": rows,
                "method": method,
                "note": note,
                "label": filter_name,
                "default": default,
            }
        )

    rows = []
    for k, layer, old, new, edit, extra, after, lost, fp, fn, loss in a:
        tag = (
            "改对"
            if new and not old
            else "退步"
            if old and not new
            else "均对"
            if old
            else "均错"
        )
        rows.append(
            [
                tag,
                k,
                {"normal": "正常", "single": "单一问题", "compound": "多种问题"}.get(
                    layer, layer
                ),
                tag,
                "正确" if edit else "需核查",
                extra,
                after,
                lost,
                fp or "—",
                fn or "—",
                loss or "—",
            ]
        )
    panel(
        "活动审核",
        "关闭重复提示，少报了哪些问题？",
        "80 条模拟活动中，新版改对 20 条，也有 2 条退步。24 条正常活动中，误报由 7 条降至 1 条。取消低优先级重复提示后，整条判断正确的活动仍为 54 条，具体问题却有漏检。",
        [
            ("完整判断正确", "36 → 54 条"),
            ("多余提示", "60 → 29 个"),
            ("新增漏检", "14 个"),
        ],
        "活动|类型|结果|关闭后整条判断|原误报|关闭后误报|新漏检|原误报位置|原漏检位置|新增漏检位置",
        rows,
        "一条活动的风险类型和位置都与参考答案相同且运行成功，才算整条正确。R 表示规则，@ 后为位置。原误报表示新版保留提示时的多余标记。关闭提示只在原输出上重算，没有重新调用服务。",
        "例如页面写两券叠加而商品券限定互斥，应核对活动文案和配置。相似内容另交人工复核，避免为了减少 31 个多余提示而漏掉 14 个原本正确的问题。",
        "两版结果",
    )

    files = ["promotions"]
    assert [len(p["rows"]) for p in panels] == [80]
    for name, p in zip(files, panels, strict=True):
        with (root / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(p["heads"])
            for row in p["rows"]:
                assert len(row) == len(p["heads"]) + 1
                writer.writerow(
                    [
                        v.replace(",", "")
                        if isinstance(v, str)
                        and v.replace(",", "").replace(".", "").lstrip("-").isdigit()
                        else v
                        for v in row[1:]
                    ]
                )
        print(p["tab"], len(p["rows"]))
    template = (root / "layout.html").read_text(encoding="utf-8")
    data = json.dumps(panels, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    (root / "comparison.html").write_text(
        template.replace("@@DATA@@", data), encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    generate()
