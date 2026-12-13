"""Exercise modal entry points and the Records shelf in Chromium."""
from pathlib import Path
from urllib.parse import urlsplit

from .catalog import MAIN_ROOM_ITEMS, STORY_PLACEHOLDER
from .common import result

ITEM_OPEN = """([id, expectsPhoto]) => {
    const dialog = document.querySelector('#item-dialog');
    if (!dialog.open || dialog.dataset.itemId !== id) return false;
    const image = document.querySelector('#detail-image');
    if (expectsPhoto) return !image.hidden && image.complete && image.naturalWidth > 0;
    const status = document.querySelector('#photo-status');
    return image.hidden && !status.hidden && status.textContent === '照片待补充 · Photo coming';
}"""


def record_spines(ctx):
    from playwright.sync_api import sync_playwright

    widths = (320, 390, 768, 1024, 1440, 1920)
    zone = next(zone for zone in ctx.catalog["zones"] if zone["id"] == "records-a")
    problems = []
    with sync_playwright() as driver:
        launch = {}
        if not Path(driver.chromium.executable_path).is_file():
            launch["channel"] = "chrome"
        with driver.chromium.launch(**launch) as browser:
            for width in widths:
                mobile = width <= 650
                page = browser.new_page(viewport={"width": width, "height": 900},
                                        is_mobile=mobile, has_touch=mobile, reduced_motion="reduce")
                page.set_default_timeout(2500)
                page.goto(ctx.origin + "#/records/a")
                row = page.locator('#zone-view[data-zone-id="records-a"] .record-spines')
                row.wait_for()
                spines = row.locator(".record-spine")
                count = spines.count()
                if count != len(zone["items"]):
                    problems.append(f"{width}px: expected {len(zone['items'])} spines, got {count}")
                    page.close()
                    continue
                if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                    problems.append(f"{width}px: page scrolls horizontally")
                if width >= 1440 and row.evaluate("el => el.scrollWidth > el.clientWidth"):
                    problems.append(f"{width}px: desktop shelf requires horizontal scrolling")
                for edge, spine in (("first", spines.first), ("last", spines.last)):
                    outside = spine.evaluate("""async (button, edge) => {
                        const row = button.closest('.record-spines');
                        row.scrollTo({ left: edge === 'first' ? 0 : row.scrollWidth,
                                       behavior: 'instant' });
                        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                        const { left, right } = button.getBoundingClientRect();
                        const start = row.getBoundingClientRect().left + row.clientLeft;
                        const style = getComputedStyle(row);
                        const min = Math.max(0, start + parseFloat(style.paddingLeft));
                        const max = Math.min(innerWidth, start + row.clientWidth - parseFloat(style.paddingRight));
                        return Math.max(min - left, right - max);
                    }""", edge)
                    if outside > 0.5:
                        problems.append(f"{width}px: {edge} spine exceeds the padded shelf or viewport by {outside:.2f}px")
                page.close()
    return result(f"Records shelf endpoints checked at {', '.join(map(str, widths))}px", problems)


def modals(ctx):
    from playwright.sync_api import Error, sync_playwright

    catalog = ctx.catalog
    items = {i["id"]: i for i in catalog["items"]}
    problems = []
    attempted = set()
    loaded = 0
    placeholders = 0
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
                    item = items[iid]
                    is_record = zone.get("layout") == "record-wall"
                    photos = item.get("detail_images") or item.get("card_images")
                    expects_photo = not is_record or bool(photos or item.get("image"))
                    # The list is the normal accessible modal entry point even where
                    # a painted hotspot is absent or has a clipped, irregular shape.
                    trigger = page.locator(f'#zone-view .zone-item-list button[data-item-id="{iid}"]')
                    try:
                        if is_record:
                            spine = page.locator(f'#zone-view .record-spine[data-item-id="{iid}"]')
                            spine.evaluate("button => button.click()")
                            trigger = page.locator(f'#zone-view .record-sleeve[data-item-id="{iid}"]')
                        first = loaded + placeholders == 0
                        if first:
                            trigger.focus()
                            page.keyboard.press("Enter")
                        else:
                            trigger.evaluate("(button) => { button.focus(); button.click(); }")
                        page.wait_for_function(ITEM_OPEN, arg=[iid, expects_photo])
                        if expects_photo:
                            sources = [entry["src"] for entry in photos] if photos else [item["image"]]
                            paths = {urlsplit(source).path for source in sources}
                            photo = page.locator("#detail-image").evaluate(
                                "(image) => [image.src, image.currentSrc]")
                            for source in photo:
                                if urlsplit(source).path.lstrip("/") not in paths:
                                    problems.append(f"{iid}: unexpected modal image {source}")
                        story = item.get("story")
                        if iid in MAIN_ROOM_ITEMS and story == STORY_PLACEHOLDER:
                            story = "Story pending."
                        if story is not None and page.locator("#detail-story").text_content() != story:
                            problems.append(f"{iid}: modal story differs from catalog")
                        if first:
                            page.keyboard.press("Escape")
                            if not trigger.evaluate("(el) => document.activeElement === el"):
                                problems.append(f"{iid}: Escape did not restore focus")
                        else:
                            page.locator("#close-dialog").evaluate("(button) => button.click()")
                        if page.locator("#item-dialog").evaluate("(d) => d.open"):
                            problems.append(f"{iid}: dialog did not close on input")
                        loaded += expects_photo
                        placeholders += not expects_photo
                    except Error as exc:
                        problems.append(f"{iid}: {str(exc).splitlines()[0]}")
                        page.locator("#close-dialog").evaluate("(button) => button.click()")
                page.set_viewport_size({"width": 375, "height": 812})
                if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                    problems.append(f"{zone['id']}: horizontal overflow at 375px")
                page.set_viewport_size({"width": 1440, "height": 900})
            problems.extend(f"{iid}: no reachable zone list entry" for iid in sorted(items.keys() - attempted))
    return result(f"{loaded + placeholders}/{len(items)} modals checked across {len(catalog['zones'])} zones; "
                  f"{loaded} photos loaded and {placeholders} Records photo placeholders displayed",
                  list(dict.fromkeys(problems)))
