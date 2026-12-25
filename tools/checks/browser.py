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


def atlas(ctx):
    from playwright.sync_api import sync_playwright
    from .common import ROOT, json_file

    colors = json_file(ROOT / "data/color-sort.json")
    items = ctx.catalog["items"]
    order = ("tshirts shirts sweaters hoodies jackets bottoms dresses shoes hats bags totes "
             "accessories objects toys magnets records posters rugs main-room").split()
    problems, console, errors = [], [], []
    with sync_playwright() as driver:
        launch = {} if Path(driver.chromium.executable_path).is_file() else {"channel": "chrome"}
        with driver.chromium.launch(**launch) as browser:
            page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            page.set_default_timeout(5000)
            page.on("console", lambda msg: console.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(ctx.origin)
            nav = page.locator('.browse-nav a[href="#/atlas"]')
            nav.click()
            page.locator(".atlas-grid").first.wait_for()
            if nav.get_attribute("aria-current") != "page":
                problems.append("missing active nav state")
            for lang, title in {"en": "Atlas", "ko": "도감", "ja": "図鑑",
                                "zh-Hant": "圖鑑", "zh-Hans": "图鉴"}.items():
                page.select_option("#lang-toggle", lang)
                if nav.text_content() != title or page.inner_text("#atlas-title") != title:
                    problems.append(f"{lang}: expected {title}")
            sections = page.locator("#atlas-sections > section:visible")
            rows = sections.evaluate_all("""sections => sections.map(s => ({
                id: s.dataset.category,
                cols: getComputedStyle(s.querySelector('ul')).gridTemplateColumns.split(' ').length,
                items: [...s.querySelectorAll('a')].map(a => a.dataset.itemId)
            }))""")
            ids = [iid for row in rows for iid in row["items"]]
            if len(set(ids)) != len(items) or sorted(ids) != sorted(i["id"] for i in items):
                problems.append(f"expected all {len(items)} catalog IDs exactly once")
            if [row["id"] for row in rows] != order:
                problems.append("incorrect section order")
            for row in rows:
                expected = [i["id"] for i in items if i["category"] == row["id"]]
                expected.sort(key=lambda iid: colors[iid]["key"] if colors[iid] else float("inf"))
                if row["cols"] != 7 or row["items"] != expected:
                    problems.append(f"{row['id']}: wrong column count or color order")

            # Force lazy images through the decoder, including offscreen sections.
            photos = page.locator(".atlas-grid img").evaluate_all("""async imgs => {
                for (let i = 0; i < imgs.length; i += 2) {
                    await Promise.allSettled(imgs.slice(i, i + 2).map(img => {
                        img.loading = 'eager';
                        return img.decode();
                    }));
                }
                return imgs.map(img => [img.parentElement.dataset.itemId,
                    img.complete && img.naturalWidth ? new URL(img.currentSrc).pathname.slice(1) : '']);
            }""")
            broken = [iid for iid, path in photos if not path]
            sources = {i["id"]: {v["src"] for v in i["card_images"]} or {i["image"]}
                       for i in items if i["image"] or i["card_images"]}
            if sorted(iid for iid, _ in photos) != sorted(sources):
                problems.append("missing or duplicate cutouts")
            problems.extend(f"{iid}: wrong image {path}" for iid, path in photos
                            if path not in sources.get(iid, set()))

            pill = page.locator('#atlas-filters [data-filter="shoes"]')
            pill.press("Enter")
            if sections.count() != 1 or sections.get_attribute("data-category") != "shoes":
                problems.append("shoes filter failed")
            link = sections.locator("a").last
            link.scroll_into_view_if_needed()
            y = page.evaluate("scrollY")
            link.click()
            dialog = page.locator("#item-dialog[open]")
            dialog.wait_for()
            if page.url != ctx.origin + link.get_attribute("href") or (
                    dialog.get_attribute("data-item-id") != link.get_attribute("data-item-id")):
                problems.append("wrong item URL or dialog")
            page.click("#close-dialog")
            page.wait_for_url("**/#/atlas")
            dialog.wait_for(state="hidden")
            if abs(page.evaluate("scrollY") - y) > 2 or sections.count() != 1:
                problems.append("lost scroll or filter after close")
            link.click()
            dialog.wait_for()
            page.go_back()
            page.wait_for_url("**/#/atlas")
            dialog.wait_for(state="hidden")
            page.go_forward()
            dialog.wait_for()
            page.keyboard.press("Escape")
            page.wait_for_url("**/#/atlas")
            page.locator('#atlas-filters [data-filter=""]').click()
            if sections.count() != len(order):
                problems.append("All filter failed")
            page.set_viewport_size({"width": 375, "height": 812})
            if not page.evaluate("""() => document.documentElement.scrollWidth <= innerWidth &&
                [3,4].includes(getComputedStyle(document.querySelector('.atlas-grid'))
                .gridTemplateColumns.split(' ').length)"""):
                problems.append("mobile grid overflow or incorrect column count")
    return result(f"{len(ids)} items in {len(rows)} sections, {len(photos)} images, "
                  f"{len(console)} console errors, {len(errors)} page errors, {len(broken)} broken images",
                  problems + console + errors + broken)


def standalone_zones(ctx):
    from playwright.sync_api import sync_playwright
    from .standalone import LABELS, RETIRED

    problems = []
    products = {i["id"]: i for i in ctx.catalog["items"] if i.get("product")}
    zones = [z for z in ctx.catalog["zones"] if not products.keys().isdisjoint(z["items"])]
    with sync_playwright() as driver:
        launch = {} if Path(driver.chromium.executable_path).is_file() else {"channel": "chrome"}
        with driver.chromium.launch(**launch) as browser:
            for w, h in ((1440, 900), (390, 844)):
                page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce",
                                        is_mobile=w < 650, has_touch=w < 650)
                page.set_default_timeout(5000)
                page.on("pageerror", lambda exc: problems.append(str(exc)))
                page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
                for iid, target in RETIRED.items():
                    page.goto(ctx.origin + "#/item/" + iid)
                    page.wait_for_url(ctx.origin + target)
                    page.locator(f'#zone-view[data-zone-id="{target[2:].replace("/", "-")}"]').wait_for()
                for zone in zones:
                    zid = zone["id"]
                    page.goto(ctx.origin + f"#/{zone['category']}/{zone['letter']}")
                    view = page.locator(f'#zone-view[data-zone-id="{zid}"]')
                    view.wait_for()
                    hits = view.locator(".hotspot").evaluate_all("""buttons => buttons.map(b => {
                        const id = b.dataset.itemId;
                        const layer = document.querySelector('[data-layer-item-id="' + id + '"]');
                        const r = b.getBoundingClientRect(), l = layer.getBoundingClientRect();
                        return r.width && r.height && ['left','top','width','height'].every(
                            key => Math.abs(r[key] - l[key]) < 1) ? id : null;
                    })""")
                    if hits != zone["items"]:
                        problems.append(f"{zid}: misaligned hotspots at {w}px")
                    if zid == "magnets-a":
                        first = products[zone["items"][0]]
                        for lang, label in LABELS.items():
                            page.select_option("#lang-toggle", lang)
                            if (not view.locator("h1").inner_text().startswith(label)
                                    or view.locator(".hotspot").first.get_attribute("aria-label") != first["names"][lang]):
                                problems.append(f"{lang}: wrong label at {w}px")
                    view.locator(".hotspot").first.click()
                    page.wait_for_function(ITEM_OPEN, arg=[zone["items"][0], True])
                    page.click("#close-dialog")
                page.close()
    return result(f"{len(products)} hotspots in {len(zones)} zones, redirects and labels at both widths", problems)
