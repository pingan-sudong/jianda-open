# -*- coding: utf-8 -*-
"""验证：无横幅/顶部通知、仅铃铛提醒、严格去重、手机多比例与平板适配。"""
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/index.html"
SIZES = [
    ("小米超窄屏", 320, 568),
    ("常见手机", 360, 640),
    ("主流手机", 390, 844),
    ("大屏手机", 412, 915),
    ("旗舰大屏", 430, 932),
    ("手机横屏", 844, 390),
    ("平板竖屏", 768, 1024),
    ("iPad 竖屏", 820, 1180),
    ("平板横屏", 1024, 768),
    ("iPad Pro 横屏", 1194, 834),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(3500)  # 覆盖 1.5s 后的官网直连检查

    # 1) 启动后绝无横幅、顶部提示条、铃铛红点
    assert pg.locator("#toast").count() == 0
    assert pg.locator("#updateTip").count() == 0
    assert pg.locator("#msgBadge:not(.hidden)").count() == 0, "无新答疑时铃铛不应有红点"
    assert pg.locator("#contentBadge:not(.hidden)").count() == 0
    print("1) 启动后无横幅/顶部条/红点 OK")

    # 2) 模拟官网已收录条目的链接格式差异 + 标题标点差异：不得误报
    pg.evaluate("""() => {
      var q=window.JD_DATA[0];
      window.dispatchEvent(new CustomEvent('jd:updated',{detail:[{
        id:'dup_1',batch:q.batch,date:q.date,topic:q.topic,question:q.question+'？',
        answer:'重复条目',url:q.url.replace(/^https:/,'http:')+'/'
      }]}));
    }""")
    pg.wait_for_timeout(400)
    assert pg.locator("#msgBadge:not(.hidden)").count() == 0, "相同条目不得误报新答疑"
    print("2) URL/标题归一化去重，无误报 OK")

    # 3) 真实新增答疑：仅铃铛角标，无横幅
    pg.evaluate("""() => {
      window.dispatchEvent(new CustomEvent('jd:updated',{detail:[{
        id:'20261230_9999',batch:2026,date:'2026-12-30',topic:'法律政策',
        category:'法律政策',question:'端到端测试新增答疑',askContent:'测试',
        answer:'测试答复正文',url:'https://www.spp.gov.cn/spp/zhuanlan/202612/t20261230_9999.shtml'
      }]}));
    }""")
    pg.wait_for_timeout(400)
    assert pg.locator("#msgBadge:not(.hidden)").count() == 1, "真实新增应亮铃铛角标"
    assert pg.locator("#toast").count() == 0, "绝不能出现底部横幅"
    assert pg.locator("#updateTip").count() == 0, "绝不能出现顶部提示条"
    print("3) 真实新增仅铃铛角标 OK")

    # 4) 点击铃铛 -> 消息中心 -> 点击条目直达正文
    pg.locator("#msgBtn").click()
    pg.wait_for_timeout(300)
    assert "端到端测试新增答疑" in pg.locator("#content").inner_text()
    pg.locator("[data-msg='n_20261230_9999']").click()
    pg.wait_for_timeout(400)
    assert "端到端测试新增答疑" in pg.locator("#content").inner_text()
    assert "测试答复正文" in pg.locator("#content").inner_text()
    print("4) 铃铛->消息中心->正文直达 OK")

    # 重置消息状态，测多屏布局
    pg.evaluate("() => {localStorage.removeItem('jd_msgs_v3');}")
    pg.reload(wait_until="domcontentloaded")
    pg.wait_for_timeout(2200)

    for name, w, h in SIZES:
        pg.set_viewport_size({"width": w, "height": h})
        pg.wait_for_timeout(180)
        d = pg.evaluate("""() => ({
          sw:document.documentElement.scrollWidth,
          cw:document.documentElement.clientWidth,
          app:Math.round(document.querySelector('.app').getBoundingClientRect().width),
          tab:Math.round(document.querySelector('.tabbar').getBoundingClientRect().width),
          bottom:Math.round(document.querySelector('.tabbar').getBoundingClientRect().bottom),
          msgBtn:Math.round(document.querySelector('#msgBtn').getBoundingClientRect().width),
          cols:getComputedStyle(document.querySelector('.list')).gridTemplateColumns
        })""")
        assert d["sw"] <= d["cw"] + 1, f"{name} 横向溢出: {d}"
        assert d["msgBtn"] >= 34, f"{name} 铃铛过小: {d}"
        assert abs(d["tab"] - d["app"]) <= 2 or w >= 768, f"{name} 底栏与容器错位: {d}"
        print(f"5) {name:<14} {w}x{h}  无横向溢出  底栏宽{d['tab']}  列:{d['cols']}")

    assert not errs, errs
    print("控制台零报错")
    b.close()
