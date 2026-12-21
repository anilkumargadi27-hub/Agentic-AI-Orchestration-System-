import os
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROME"),
        args=["--enable-unsafe-swiftshader", "--no-sandbox"],
    )
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(os.getenv("APP", "http://127.0.0.1:8111/"), timeout=90000)

    def click(name):
        page.get_by_role("button", name=name, exact=True).first.click()

    def see(t):
        expect(page.get_by_text(t, exact=True).first).to_be_visible(timeout=25000)

    see("Run demo")
    for w, h in [
        (1920, 1080),
        (1440, 900),
        (1366, 768),
        (1024, 768),
        (768, 1024),
        (390, 844),
        (360, 800),
    ]:
        page.set_viewport_size({"width": w, "height": h})
        page.wait_for_timeout(450)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
        if os.getenv("CAPTURE"):
            page.screenshot(path=f"/tmp/check{w}.jpg")
    page.set_viewport_size({"width": 1440, "height": 920})
    for idx, action, status in [(0, "Approve", "Resolved"), (1, "Reject", "Escalated")]:
        page.locator("select").first.select_option(str(idx))
        click("Run demo")
        see("Approval required")
        assert not page.get_by_text("Work order").count()
        click("Review action")
        click(action)
        see(status)
        print(action, status, flush=True)
    page.reload()
    see("Run demo")
    click("Incidents")
    see("Escalated")
    see("Resolved")
    for name in [
        "AI agents",
        "Analytics",
        "Digital twin",
        "Knowledge",
        "Architecture",
        "Simulation",
    ]:
        click(name)
    assert not errors, errors
    print("Browser checks passed")
