# -*- coding: utf-8 -*-
"""按《检答网集萃官方公开目录.xlsx》+ 千问交接方案采集 150 条官方正文。"""
import sys, re, json, time, openpyxl
from concurrent.futures import ThreadPoolExecutor, as_completed
from collect_official import fetch, strip, split_body

XLSX = "/root/uploads/1798604145855631075-检答网集萃官方公开目录(1).xlsx"


def load_tasks(xlsx=XLSX):
    ws = openpyxl.load_workbook(xlsx, data_only=True)["官方集萃目录"]
    hdr = [c.value for c in ws[1]]
    ui, ti = hdr.index("官方原文链接"), hdr.index("标题（问题）")
    di = hdr.index("原发日期")
    ci = hdr.index("咨询类别")
    pi = hdr.index("来源版面")
    bi = hdr.index("备用/专栏链接")
    ni = hdr.index("备注")
    tasks = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[ui]:
            continue
        d = r[di]
        dt = d.strftime("%Y-%m-%d") if hasattr(d, "strftime") else str(d or "").strip()
        tasks.append({
            "序号": r[0], "标题（问题）": (r[ti] or "").strip(),
            "官方原文链接": r[ui].strip(), "发布日期": dt,
            "咨询类别": (r[ci] or "").strip(),
            "来源版面": (r[pi] or "").strip(),
            "备用/专栏链接": (r[bi] or "").strip() if r[bi] else "",
            "备注": (r[ni] or "").strip() if r[ni] else "",
        })
    return tasks


ASKER_TAIL = re.compile(r"[（(]\s*咨询人[:：]\s*(.+?)\s*[）)]\s*$")


def clean_fields(d):
    """统一清理咨询人尾巴与电子版残留噪声。"""
    ask = d.get("咨询内容", "").strip()
    ans = d.get("答疑正文", "").strip()
    consult = (d.get("咨询人") or "").strip()
    # 咨询人若被非贪婪正则误截成 1-2 个字（如「山」「福」），视为无效
    if len(consult) <= 2:
        consult = ""
    # 从咨询内容末尾提取（咨询人：xxx）
    m = ASKER_TAIL.search(ask)
    if m:
        consult = m.group(1).strip() or consult
        ask = ask[:m.start()].strip()
    # 若咨询人出现在咨询内容的任意位置（如个人意见行）
    if not consult:
        m2 = re.search(r"[（(]\s*咨询人[:：]\s*(.+?)\s*[）)]", ask)
        if m2:
            consult = m2.group(1).strip()
            ask = ask.replace(m2.group(0), "").strip()
    # 去掉开头字段标签与电子版 markdown 符号
    ask = re.sub(r"^[>\s]*咨询内[容题][:：]\s*", "", ask).strip(" >\u3000")
    ask = re.sub(r"^[>\s]+", "", ask).strip()
    # 若答疑正文开头混入咨询人尾巴，剥掉
    ma = ASKER_TAIL.search(ans)
    if ma:
        consult = consult or ma.group(1).strip()
        ans = ans[:ma.start()].strip()
    d["咨询内容"] = ask
    d["答疑正文"] = ans
    d["咨询人"] = consult[:80]
    return d


def extract(rec):
    url = rec["官方原文链接"]
    h = fetch(url)
    m = re.search(r'id="fontzoom".*?>(.*?)</div>\s*', h, re.S) \
        or re.search(r'class="font6"(.*?)id="ozoom"', h, re.S)
    body = strip(m.group(1)) if m else ""
    # 过滤电子版换行噪声（单独的 > 或残缺标签行）
    body = "\n".join(x for x in body.split("\n") if x.strip() not in (">", "<div", "</div", "<p", "</p"))
    title = (re.search(r"<title>(.*?)</title>", h, re.S) or [None, ""])[1].strip()
    d = dict(rec)
    d["网页标题"] = title
    d["正文长度"] = len(body)
    d["原始正文"] = body
    d.update(split_body(body))
    clean_fields(d)
    # 目录里的咨询类别/日期优先于正文正则（口径更权威）
    if rec["咨询类别"]:
        d["咨询类别"] = rec["咨询类别"]
    if rec["发布日期"]:
        d["日期"] = rec["发布日期"]
    else:
        dm = re.search(r"(20\d\d[-年]\d\d?[-月]\d\d?)", h)
        d["日期"] = dm.group(1) if dm else ""
    return d


def extract_safe(rec):
    try:
        return extract(rec)
    except Exception:
        time.sleep(1)
        return extract(rec)


def run(out_json, workers=8):
    tasks = load_tasks()
    print("官方目录条目:", len(tasks))
    results, fails = [], []
    with ThreadPoolExecutor(workers) as ex:
        fut = {ex.submit(extract_safe, t): t for t in tasks}
        for f in as_completed(fut):
            t = fut[f]
            try:
                results.append(f.result())
            except Exception as e:
                fails.append({"目录标题": t["标题（问题）"], "URL": t["官方原文链接"],
                              "error": "%s: %s" % (type(e).__name__, e)})
    results.sort(key=lambda x: (x["日期"], x["序号"]), reverse=True)
    with open(out_json, "w", encoding="utf-8") as fp:
        json.dump({"ok": len(results), "fail": len(fails), "items": results, "failed": fails},
                  fp, ensure_ascii=False, indent=2)
    lens = sorted(x["正文长度"] for x in results)
    print("成功 %d / 失败 %d" % (len(results), len(fails)))
    if lens:
        print("正文长度 min/median/max:", lens[0], lens[len(lens) // 2], lens[-1])
    print("空咨询类别:", sum(1 for x in results if not x["咨询类别"]),
          "空答疑正文:", sum(1 for x in results if not x["答疑正文"]),
          "空咨询内容:", sum(1 for x in results if not x["咨询内容"]),
          "空日期:", sum(1 for x in results if not x["日期"]))
    for x in results:
        if not x["答疑正文"] or x["正文长度"] < 100:
            print("WARN", x["序号"], x["URL"], "len", x["正文长度"], x["标题（问题）"][:40])
    for x in fails[:20]:
        print("FAIL", x["URL"], x["error"])
    return results, fails


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
