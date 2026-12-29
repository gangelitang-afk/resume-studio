"""Generate a 1-page Markdown Interview Defense Card grounded in a specific tailored resume."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from resume_data import strip_md


def rehearsal_questions(notes):
    return notes.get("questions") or [
        {"question": "What did you own?", "cue": "Separate your decisions from the work of the team."},
        {"question": "How was impact measured?", "cue": "State the baseline, cohort and observation window."},
        {"question": "Which trade-off mattered?", "cue": "Explain the alternative and the reason you declined it."},
        {"question": "What would you change?", "cue": "Give an example of a decision you revised."},
        {"question": "Where is the evidence thin?", "cue": "Name a gap and how you would investigate it."},
    ]


def render_card_html(payload, templates, destination):
    from jinja2 import Environment, FileSystemLoader
    env = Environment(loader=FileSystemLoader(str(templates)), autoescape=True)
    html = env.get_template("interview_card.html.j2").render(
        **payload, questions=rehearsal_questions(payload["interview_notes"])
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8")


def generate_interview_card(payload: dict[str, Any], out_path: Path) -> Path:
    person = payload["person"]
    company = payload.get("target_company") or "目标公司"
    role = payload["target_role"]
    notes = payload.get("interview_notes") or {}

    if payload["locale"] != "zh-CN":
        lines = [f"# Interview Defense Card | {role}", "", f"{person['name']} · {payload['variant_id']}", ""]
        for point in notes.get("jd_focus", []):
            lines.append(f"- {point}")
        lines.extend(["", "## Evidence"])
        for metric in notes.get("metric_audit", []):
            lines.append(f"- **{metric['metric']}** — {metric['source']}")
        for r in payload["roles"]:
            lines.append(f"- {r['period']} · {r['company']} · {r['title']} · {r['scope_tag']}")
        lines.extend(["", "## Rehearsal"])
        for item in rehearsal_questions(notes):
            lines.append(f"- **{item['question']}** {item['cue']}")
        for gap in notes.get("known_gaps", []):
            lines.append(f"- Evidence gap — {gap}")
        for term in payload["guardrails"].get("forbidden_terms", []):
            lines.append(f"- Avoid — {term}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return out_path

    lines: list[str] = [
        f"# 面试防坑卡｜{company} · {role}",
        "",
        f"> 候选人：**{person['name']}**　｜　对应简历：`{payload['output_basename']}`　｜　生成日期：{datetime.now().strftime('%Y-%m-%d')}",
        "",
        "## 1. 本版关键数字与口径核对（防面试说混）",
        "",
    ]

    if payload.get("kpis"):
        lines.append("| 指标 | 展示值 | 简历副标 / 统计口径提醒 |")
        lines.append("|---|---|---|")
        for k in payload["kpis"]:
            val = f"{k['value']}{k.get('unit', '')}"
            sub = k.get("sublabel") or "请核对原始年份与统计基准"
            lines.append(f"| {k['label']} | **{val}** | {sub} |")
        lines.append("")

    if notes.get("metric_audit"):
        lines.append("### 补充口径溯源（严守实绩与目标区分）")
        for m in notes["metric_audit"]:
            lines.append(f"- **{m['metric']}**：{m['source']}")
        lines.append("")

    lines.extend([
        "## 2. 职业时间轴与管理半径速查（背调一致基准）",
        "",
        "| 时间段 | 公司与标准职级 | 管理跨度 / 核心锚点 |",
        "|---|---|---|",
    ])
    for r in payload.get("roles", []):
        scope = r.get("scope_tag") or "见经历正文"
        lines.append(f"| {r['period']} | {r['company']} · {r['title']} | {scope} |")
    lines.append("")

    lines.extend([
        "## 3. 本版主推的核心卖点（与 JD 锚定）",
        "",
    ])
    for idx, item in enumerate(payload.get("summary", []), 1):
        lines.append(f"{idx}. **{item['head']}**：{strip_md(item['raw_body'])}")
    lines.append("")

    if notes.get("jd_focus"):
        lines.append("### JD 高频关注点")
        for f in notes["jd_focus"]:
            lines.append(f"- {f}")
        lines.append("")

    lines.extend([
        "## 4. HR / 业务总监必问的 5 个尖锐追问与防守思路",
        "",
        "1. **跨行业迁移质疑**：你过往平台偏垂直行业，如何快速接住我司核心业务场景？",
        "   - *防守锚点*：拆开「行业外壳 vs 通用方法论」，用简历中已落地的广谱间接/数字化/跨部门协同实例证明可迁移性。",
        "2. **管理半径与真实权责**：简历里写的直管人数、考核权变化，以及具体哪些事是你亲自操盘 vs 团队配合？",
        "   - *防守锚点*：严格按第 2 节时间轴口述组织变化过程，用具体攻坚摩擦（阻力从哪来、怎么拍板推动）证明实操深度。",
        "3. **量化数字的归属年份与统计基准**：每个百分比和金额分别是哪一年的基准？剔除大盘波动后净贡献是多少？",
        "   - *防守锚点*：严格区分实绩与目标、历史年份与近两年战果，绝不把早期战绩混到近期阶段。",
        "4. **业务阻力与权衡取舍**：推流程控点或降本举措时，业务部门反弹最激烈的一次你怎么处理的？",
        "   - *防守锚点*：准备 1 个完整 STAR 案例（冲突背景 → 给业务的交换价值/效率补偿 → 最终共赢结果）。",
    ])

    if notes.get("known_gaps"):
        lines.append("5. **针对本岗的显性缺口提前预案**：")
        for g in notes["known_gaps"]:
            lines.append(f"   - {g}")
    else:
        lines.append("5. **专题/工具实践真实性追问**：简历专题区提到的工具或项目，如果让你现场拆解细节，你会怎么讲？")
        lines.append("   - *防守锚点*：明确区分“公司级团队协同系统”与“个人自驱提效探索”，诚实讲清边界、ROI 与人工把关环节。")
    lines.append("")

    guard = payload.get("guardrails", {})
    if guard.get("forbidden_terms"):
        lines.extend([
            "## 5. 口径红线自检（严禁越界表达）",
            f"- 请逐项核对，**未声明/严禁夸大项**：`{'`、`'.join(guard['forbidden_terms'])}`",
            "",
        ])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
