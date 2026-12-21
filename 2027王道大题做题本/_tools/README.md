# 做题本重排脚本（以《简约竖版》为底，按题重排成「均衡竖版」）

输入：`<科目>/【简约竖版】27王道复习指导<科目>应用题.pdf`（文字层完整的那一版）
输出：`<科目>/【均衡竖版】…pdf`

## 流程

1. `extract.py`：`pdftotext -bbox-layout` 抓段落行框 + 150dpi 渲染找墨迹带，
   以每题开头的 `[Pxx]` 标号定位「题目块」包围盒，丢掉纯空白页，
   结果写 `/tmp/blocks.json`（含每块的 page/ytop/ybot/章节标题）。
2. `mkblocks.py`：用 pypdf 把每块裁成单独一页（只改 MediaBox），拼成
   `/tmp/build/blocks.pdf`。裁切后文字层干净、渲染仍是矢量。
3. `gen2.py`：按块高做分页模拟（题不跨页），页内剩余空白按题长比例分配为作答区；
   再生成 `/tmp/build/main.tex`：A4、封面用 pdfpages 原页、自动目录、页眉章节 + 页码。
4. `xelatex /tmp/build/main.tex` 两遍（目录页码要第二遍才准）。

## 依赖

```bash
pdftoppm / pdftotext / pdftoppm（poppler）
uv pip install --target /tmp/pylibs pypdf
```

## 调参

`gen2.py` 顶部：

- `SEP`：每题作答区下限（bp）。200 → 约 51 页；140 → 45 页；240 → 57 页。
- `CH_H` / `SEC_H`：章、节标题预留高度（分页模拟用，宁大勿小）。
- `SLACK`：每页预留余量，防止 LaTeX 比模拟多占一点而把题挤到下一页。

## 换科目

改 `extract.py` / `mkblocks.py` / `gen2.py` 里的 `SRC` 路径与 `BOOK` 书名即可。
