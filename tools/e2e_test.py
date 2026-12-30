import os, re, json, subprocess
from playwright.sync_api import sync_playwright

OUT = "/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dab-245a994b6000/e2e"
os.makedirs(OUT, exist_ok=True)
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(accept_downloads=True, viewport={"width": 420, "height": 900})
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
    page.on("console", lambda m: errors.append("CONSOLE " + m.type + ": " + m.text) if m.type == "error" else None)
    page.goto("http://127.0.0.1:8765/index.html", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(1800)
    print("TITLE:", page.title())
    print("DATA LEN:", page.evaluate("(window.JD_DATA||[]).length"))
    print("BODY TEXT HEAD:", page.locator("body").inner_text()[:300].replace("\n", " | "))

    # 打开第一条阅读页
    first = page.locator(".qa-body").first
    print("CANDIDATES:", page.locator(".qa-body").count())
    page.locator(".qa-body").first.click()
    page.wait_for_timeout(600)
    body = page.locator("#content").inner_text()
    print("READER HEAD:", body[:260].replace("\n", " | "))
    link = page.locator('#content a[href*="spp.gov.cn"], #content a[href*="jcrb.com"]')
    print("READER LINK COUNT:", link.count(), link.first.get_attribute("href") if link.count() else "")

    # 真实点击下载本条 PDF
    with page.expect_download(timeout=60000) as dl:
        page.locator('[data-dl-one="pdf"]').click()
    d = dl.value
    pdf_path = os.path.join(OUT, "single.pdf")
    d.save_as(pdf_path)
    print("PDF:", d.suggested_filename, os.path.getsize(pdf_path))

    page.locator('#doneStay').click()
    page.wait_for_timeout(300)
    # 真实点击下载本条 MD
    with page.expect_download(timeout=60000) as dl:
        page.locator('[data-dl-one="md"]').click()
    d = dl.value
    md_path = os.path.join(OUT, "single.md")
    d.save_as(md_path)
    md = open(md_path, encoding="utf-8").read()
    print("MD:", d.suggested_filename, os.path.getsize(md_path), "含官方原文链接:", "官方原文链接" in md)
    print("MD HEAD:", md[:400].replace("\n", " | "))
    b.close()

print("ERRORS:", errors[:10])
