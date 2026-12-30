import os, subprocess, re
from playwright.sync_api import sync_playwright

OUT = "/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dab-245a994b6000/e2e"
os.makedirs(OUT, exist_ok=True)
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(accept_downloads=True, viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    page.goto("http://127.0.0.1:8765/index.html", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1500)
    page.locator("#selPageBtn").click()
    page.wait_for_timeout(300)
    print("已选条数:", page.locator(".qa.sel").count())
    page.locator("#sbPdf").click()
    page.wait_for_timeout(300)
    with page.expect_download(timeout=120000) as dl:
        page.locator("#fmtGo").click()
    d = dl.value
    pdf_path = os.path.join(OUT, "batch10.pdf")
    d.save_as(pdf_path)
    print("PDF:", d.suggested_filename, os.path.getsize(pdf_path))
    page.locator("#doneStay").click()
    page.wait_for_timeout(300)
    page.locator("#sbMd").click()
    page.wait_for_timeout(300)
    with page.expect_download(timeout=60000) as dl:
        page.locator("#fmtGo").click()
    d = dl.value
    md_path = os.path.join(OUT, "batch10.md")
    d.save_as(md_path)
    print("MD:", d.suggested_filename, os.path.getsize(md_path))
    b.close()

txt = subprocess.check_output(["pdftotext", pdf_path, "-"], text=True)
urls = re.findall(r"https?://[^\s]+", txt)
print("PDF URL 数:", len(urls), "去重:", len(set(urls)), "样例:", urls[:2])
print("PDF 标题:", txt.strip().splitlines()[0])
md = open(md_path, encoding="utf-8").read()
md_urls = re.findall(r"- 官方原文链接：(https?://[^\s]+)", md)
print("MD URL 数:", len(md_urls), "去重:", len(set(md_urls)))
print("ERRORS:", errors[:5])
