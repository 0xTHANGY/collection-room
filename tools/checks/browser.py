"""Exercise the same modal entry points as the earlier Playwright verifier."""
from pathlib import Path
from urllib.parse import urlsplit

from .common import result

ITEM_OPEN = """id => {
    const dialog = document.querySelector('#item-dialog');
    const image = document.querySelector('#detail-image');
    return dialog.open && dialog.dataset.itemId === id &&
        !image.hidden && image.complete && image.naturalWidth > 0;
}"""


def modals(ctx):
    from playwright.sync_api import Error, sync_playwright

    catalog = ctx.catalog
    items = {i["id"]: i for i in catalog["items"]}
    problems = []
    attempted = set()
    loaded = 0
    with sync_playwright() as driver:
        launch = {}
        if not Path(driver.chromium.executable_path).is_file():
            launch["channel"] = "chrome"
        with driver.chromium.launch(**launch) as browser:
            page = browser.new_page(viewport={"width": 1440, "height": 900},
                                    reduced_motion="reduce")
            page.set_default_timeout(2500)
            page.on("console", lambda msg: problems.append(f"console: {msg.text}")
                    if msg.type == "error" else None)
            page.on("pageerror", lambda error: problems.append(f"page error: {error}"))
            page.on("requestfailed", lambda req: problems.append(f"{req.url}: {req.failure}"))
            page.on("response", lambda response: problems.append(
                f"{response.url}: HTTP {response.status}") if response.status >= 400 else None)
            page.goto(ctx.origin, wait_until="load")
            page.locator("#room-tiles .room-tile").first.wait_for()
            if page.locator("#item-dialog").evaluate("(d) => d.open"):
                problems.append("hub: a card opened before any interaction")
            for zone in catalog["zones"]:
                route = f"#/{zone['category']}/{zone['letter']}"
                page.goto(ctx.origin + route, wait_until="commit")
                try:
                    page.wait_for_function(
                        "id => document.querySelector('#zone-view').dataset.zoneId === id",
                        arg=zone["id"])
                except Error as exc:
                    problems.append(f"{zone['id']}: zone did not render ({str(exc).splitlines()[0]})")
                    continue
                for iid in zone["items"]:
                    if iid not in items:
                        problems.append(f"{zone['id']}/{iid}: item missing")
                        continue
                    attempted.add(iid)
                    # The list is the normal accessible modal entry point even where
                    # a painted hotspot is absent or has a clipped, irregular shape.
                    trigger = page.locator(f'#zone-view .zone-item-list button[data-item-id="{iid}"]')
                    try:
                        if loaded == 0:
                            trigger.focus()
                            page.keyboard.press("Enter")
                        else:
                            trigger.evaluate("(button) => { button.focus(); button.click(); }")
                        page.wait_for_function(ITEM_OPEN, arg=iid)
                        photo = page.locator("#detail-image").evaluate(
                            "(image) => [image.src, image.currentSrc]")
                        details = items[iid].get("detail_images")
                        if details:
                            paths = {urlsplit(e["src"]).path for e in details}
                            for source in photo:
                                if urlsplit(source).path.lstrip("/") not in paths:
                                    problems.append(f"{iid}: unexpected detail image {source}")
                        if loaded == 0:
                            page.keyboard.press("Escape")
                            if not trigger.evaluate("(el) => document.activeElement === el"):
                                problems.append(f"{iid}: Escape did not restore focus")
                        else:
                            page.locator("#close-dialog").evaluate("(button) => button.click()")
                        if page.locator("#item-dialog").evaluate("(d) => d.open"):
                            problems.append(f"{iid}: dialog did not close on input")
                        loaded += 1
                    except Error as exc:
                        problems.append(f"{iid}: {str(exc).splitlines()[0]}")
                        page.locator("#close-dialog").evaluate("(button) => button.click()")
                page.set_viewport_size({"width": 375, "height": 812})
                if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                    problems.append(f"{zone['id']}: horizontal overflow at 375px")
                page.set_viewport_size({"width": 1440, "height": 900})
            problems.extend(f"{iid}: no reachable zone list entry" for iid in sorted(items.keys() - attempted))
    return result(f"{loaded}/{len(items)} modal photos loaded across {len(catalog['zones'])} zones",
                  list(dict.fromkeys(problems)))
