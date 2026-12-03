# -*- coding: utf-8 -*-
"""准备要上传到 GitHub 的 agent-sop 资料包。
- Wiki 链接 -> 相对 Markdown 链接（指向未上传文件则降级为纯文本）
- 本地图片引用 -> 文字占位（GitHub MCP 无二进制上传通道）
- 生成仓库导航 README.md
输入/输出都在 .workbuddy/staging/agent-sop/ 内，不碰原库文件。
"""
import os
import re

OUT = os.path.dirname(os.path.abspath(__file__))
VAULT = r"F:/0_己维/个人智能操作系统"

# 映射：源相对路径 -> 仓库内文件名
SOURCES = {
    "智能体开发实战手册.md": "20_商业赚钱/03_领域知识/AI编程/智能体开发实战手册.md",
    "Agent七步改造模板_从自举教练提炼_2026-11-27.md": "20_商业赚钱/03_领域知识/AI编程/Agent七步改造模板_从自举教练提炼_2026-11-27.md",
    "Agent学习路径_理论导览_2026-11-27.md": "20_商业赚钱/03_领域知识/AI编程/Agent学习路径_理论导览_2026-11-27.md",
    "智能体开发_宝玉博客资料索引.md": "20_商业赚钱/03_领域知识/AI编程/智能体开发_宝玉博客资料索引.md",
    "自举实战复盘_从一份SOP到一个能跑的智能体_2026-11-28.md": "20_商业赚钱/03_领域知识/AI编程/自举实战复盘_从一份SOP到一个能跑的智能体_2026-11-28.md",
    "自举教练README.md": "20_商业赚钱/02_项目/Agent实验室/agent-coach-自举/README.md",
}

# Wiki 目标 -> 仓库内文件名（已上传的）
WIKI_MAP = {
    "智能体开发实战手册": "智能体开发实战手册.md",
    "Agent七步改造模板_从自举教练提炼_2026-11-27": "Agent七步改造模板_从自举教练提炼_2026-11-27.md",
    "Agent学习路径_理论导览_2026-11-27": "Agent学习路径_理论导览_2026-11-27.md",
    "智能体开发_宝玉博客资料索引": "智能体开发_宝玉博客资料索引.md",
    "自举实战复盘_从一份SOP到一个能跑的智能体_2026-11-28": "自举实战复盘_从一份SOP到一个能跑的智能体_2026-11-28.md",
    "自举教练README": "自举教练README.md",
    "../../../02_项目/Agent实验室/agent-coach-自举/README": "自举教练README.md",
    "../../02_项目/Agent实验室/agent-coach-自举/README": "自举教练README.md",
}

WIKI_RE = re.compile(r"\[\[([^\]]+)\]\]")
IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def convert_wiki(text, current_file):
    def repl(m):
        raw = m.group(1)
        target, _, alias = raw.partition("|")
        label = alias or target.split("/")[-1]
        # 去掉可能的前导 ../
        key = target.strip()
        dest = WIKI_MAP.get(key)
        if not dest:
            # 尝试 basename 匹配
            dest = WIKI_MAP.get(key.split("/")[-1])
        if dest:
            return "[%s](%s)" % (label, dest)
        # 未上传目标：降级纯文本，保留信息
        return label
    return WIKI_RE.sub(repl, text)


def convert_images(text):
    def repl(m):
        alt, src = m.group(1), m.group(2)
        if src.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
            return "> 🖼 %s（原图见本地知识库，GitHub 版省略）" % (alt or "截图")
        return m.group(0)
    return IMG_RE.sub(repl, text)


def main():
    os.makedirs(OUT, exist_ok=True)
    report = []
    for name, rel in SOURCES.items():
        src = os.path.join(VAULT, rel)
        text = open(src, encoding="utf-8").read()
        wiki_n = len(WIKI_RE.findall(text))
        img_n = len(IMG_RE.findall(text))
        text = convert_wiki(text, name)
        text = convert_images(text)
        dst = os.path.join(OUT, name)
        open(dst, "w", encoding="utf-8").write(text)
        report.append((name, len(text), wiki_n, img_n))

    readme = """# Agent SOP · 智能体开发实战资料

> 有人问我要「智能体开发的 SOP 在哪儿」，我把散在知识库里的资料整理到这个仓库。
> 全部为个人实战沉淀与公开资料整理，供交流学习。

## 三件套（按阅读顺序）

| 文档 | 定位 | 回答什么 |
|---|---|---|
| [智能体开发实战手册](智能体开发实战手册.md) | 主 SOP | 七步**做什么、按什么标准验收** |
| [Agent 七步改造模板](Agent七步改造模板_从自举教练提炼_2026-11-27.md) | 落地模板 | 每步交付物、判据、真实踩坑、验证方式 |
| [Agent 学习路径 · 理论导览](Agent学习路径_理论导览_2026-11-27.md) | 讲解版 | 为什么这么设计（心智模型、三段图） |

## 实战与出处

| 文档 | 定位 |
|---|---|
| [自举实战复盘](自举实战复盘_从一份SOP到一个能跑的智能体_2026-11-28.md) | 第一人称复盘：从一份 SOP 到能跑的智能体（已发公众号） |
| [自举教练项目 README](自举教练README.md) | 七步全程实战日志，每次踩坑与实测 |
| [宝玉博客资料索引](智能体开发_宝玉博客资料索引.md) | 上游一手资料，40+ 篇 Agent 开发文章 + 三条阅读路线 |

## 一句话记法

想照着做 → 实战手册 + 七步模板；想知道为什么 → 理论导览；想追溯出处 → 宝玉索引；想看我当时怎么一步步走 → 自举教练 README。

---

宝玉博客资料索引为公开资料整理，版权归原作者所有。
"""
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write(readme)

    print("准备完成：%d 份文档 + 1 份导航 README" % len(report))
    for name, size, w, i in report:
        print("  %-60s %7d B  Wiki链接 %2d -> 转换  图片 %d -> 占位" % (name, size, w, i))


if __name__ == "__main__":
    main()
