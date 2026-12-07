#!/usr/bin/env python3
"""Exercise the magazine refresh on the existing port 8775 preview."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://127.0.0.1:8775/"
CATALOG = json.loads((ROOT / "data/catalog.json").read_text())
FEATURED = json.loads((ROOT / "data/featured.json").read_text())
ITEMS = {item["id"]: item for item in CATALOG["items"]}
VIEWS = {
    "home": ("#/", "#room-tiles a"),
    "featured": ("#/featured", "#featured-grid a"),
    "overview": ("#/overview", "#overview-grid a"),
    "modal": ("#/item/cr-006", "#detail-image:not([hidden])"),
}


def listen(page, errors):
    page.on("console", lambda message: errors["console"].append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: errors["page"].append(str(error)))
    page.on("requestfailed", lambda request: errors["requests"].append((request.url, request.failure)))
    page.on("response", lambda response: errors["http"].append((response.url, response.status)) if response.status >= 400 else None)


def open_view(page, view):
    route, selector = VIEWS[view]
    page.goto(BASE + route, wait_until="networkidle")
    page.locator(selector).first.wait_for()
    if view == "modal":
        page.wait_for_function("flipState === 'open'")


def check_modal(page, item):
    dialog = page.locator("#item-dialog")
    expect(dialog).to_be_visible()
    expect(dialog).to_have_attribute("data-item-id", item["id"])
    assert page.locator("#detail-name").text_content() == (item.get("display_name") or item.get("name") or item["id"])
    story = item.get("story")
    assert page.locator("#detail-story").text_content() == (story if isinstance(story, str) else "故事待补充")
    images = item.get("detail_images") or item.get("card_images")
    if images or item.get("image"):
        page.wait_for_function("""() => {
            const image = document.getElementById('detail-image');
            return !image.hidden && image.complete && image.naturalWidth > 0;
        }""")
        path = page.locator("#detail-image").evaluate("(image) => image.currentSrc")
        if images:
            assert urlsplit(path).path.lstrip("/") in {image["src"] for image in images}
    else:
        expect(page.locator("#photo-status")).to_contain_text("照片暂时无法显示")


def check_items(page):
    checked = set()
    for zone in CATALOG["zones"]:
        route = f"#/{zone['category']}/{zone['letter']}"
        page.goto(BASE + route, wait_until="networkidle")
        expect(page.locator("#zone-view")).to_have_attribute("data-zone-id", zone["id"])
        for item_id in zone["items"]:
            selector = f'[data-item-id="{item_id}"]'
            hotspot = page.locator(f"#zone-view .hotspot{selector}")
            trigger = hotspot if hotspot.count() else page.locator(f"#zone-view .list-item{selector}")
            # A hotspot may have a clipped center, so use its keyboard entry point.
            trigger.focus()
            page.keyboard.press("Enter")
            check_modal(page, ITEMS[item_id])
            page.locator("#close-dialog").click()
            expect(page.locator("#item-dialog")).to_be_hidden()
            expect(trigger).to_be_focused()
            assert page.url == BASE + route
            checked.add(item_id)
    assert checked == ITEMS.keys()
    print(f"Item modals: {len(checked)}/{len(ITEMS)} across {len(CATALOG['zones'])} zones", flush=True)


def check_routes(page):
    modal = page.locator("#item-dialog")
    open_view(page, "home")
    page.locator('#room-tiles a[href="#/shoes"]').click()
    expect(page.locator("#zone-view")).to_have_attribute("data-zone-id", "shoes-a")
    page.locator("#zone-view .list-item").first.click()
    expect(modal).to_be_visible()
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()
    page.go_back()
    expect(page.locator("#hub-view")).to_be_visible()
    page.go_forward()
    expect(page.locator("#zone-view")).to_be_visible()

    open_view(page, "home")
    page.locator('.browse-nav a[href="#/featured"]').click()
    album = page.locator("#featured-grid a")
    expect(album).to_have_count(len(FEATURED))
    assert album.evaluate_all("(links) => links.map(link => link.getAttribute('href'))") == [
        f"#/item/{item_id}" for item_id in FEATURED
    ]
    assert album.locator("img").evaluate_all("(images) => images.every(image => image.src.includes('/assets/items/detail/'))")
    album.first.focus()
    page.keyboard.press("Enter")
    check_modal(page, ITEMS[FEATURED[0]])
    expect(page).to_have_url(BASE + f"#/item/{FEATURED[0]}")
    page.go_back()
    expect(page).to_have_url(BASE + "#/featured")
    expect(modal).to_be_hidden()
    expect(album.first).to_be_focused()
    page.go_forward()
    check_modal(page, ITEMS[FEATURED[0]])
    page.locator("#close-dialog").click()
    expect(page).to_have_url(BASE + "#/featured")
    expect(modal).to_be_hidden()
    page.go_back()
    expect(page.locator("#hub-view")).to_be_visible()
    page.go_forward()
    expect(page.locator("#featured-view")).to_be_visible()

    open_view(page, "home")
    page.locator('.browse-nav a[href="#/overview"]').click()
    page.locator('#overview-grid a[href="#/shoes"]').click()
    expect(page.locator("#zone-view")).to_have_attribute("data-zone-id", "shoes-a")
    page.go_back()
    expect(page.locator("#overview-view")).to_be_visible()
    page.go_back()
    expect(page.locator("#hub-view")).to_be_visible()
    page.go_forward()
    expect(page.locator("#overview-view")).to_be_visible()
    page.go_forward()
    expect(page.locator("#zone-view")).to_be_visible()

    for view in ("featured", "overview", "modal"):
        open_view(page, view)
    check_modal(page, ITEMS["cr-006"])
    for category in CATALOG["categories"]:
        page.goto(BASE + f"#/{category['id']}")
        expect(page.locator("#zone-view")).to_have_attribute("data-category", category["id"])
    for old, new in CATALOG["redirects"].items():
        page.goto(BASE + f"#/{old}")
        expect(page).to_have_url(BASE + new)
        if new.startswith("#/item/"):
            check_modal(page, ITEMS[new.rsplit("/", 1)[1]])
        else:
            _, category, letter = new.split("/")
            expect(page.locator("#zone-view")).to_have_attribute("data-zone-id", f"{category}-{letter}")
    print(f"Navigation: all three flows, Back/Forward, deep links, {len(CATALOG['categories'])} room entrances and {len(CATALOG['redirects'])} redirects passed", flush=True)


def check_views(page, size, shots):
    for view in VIEWS:
        open_view(page, view)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), view
        if view == "modal":
            assert page.locator("#item-dialog").evaluate("(dialog) => dialog.scrollWidth <= dialog.clientWidth")
        if shots:
            page.screenshot(path=shots / f"after-{view}-{size}.png")
    if size == "desktop" and shots:
        open_view(page, "featured")
        page.locator("#featured-grid a").first.click()
        check_modal(page, ITEMS[FEATURED[0]])
        page.wait_for_function("flipState === 'open'")
        page.screenshot(path=shots / "after-featured-click-desktop.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", type=Path, help="Optional output directory for after screenshots")
    args = parser.parse_args()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    errors = {name: [] for name in ("console", "page", "requests", "http")}
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            desktop = browser.new_page(viewport={"width": 1440, "height": 900})
            listen(desktop, errors)
            check_routes(desktop)
            check_views(desktop, "desktop", args.shots)
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            listen(mobile, errors)
            check_views(mobile, "mobile", args.shots)
            print("Mobile 390×844: home, album, overview and modal fit horizontally", flush=True)
            desktop.emulate_media(reduced_motion="reduce")
            check_items(desktop)
    finally:
        print(json.dumps(errors, ensure_ascii=False, indent=2))
    assert not any(errors.values())


if __name__ == "__main__":
    main()
