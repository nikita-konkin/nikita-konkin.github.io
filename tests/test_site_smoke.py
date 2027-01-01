from __future__ import annotations

from pathlib import Path
import re

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_PAGES = [
    ROOT / "index.html",
    ROOT / "blog.html",
    ROOT / "projects.html",
    ROOT / "oborbot.html",
    ROOT / "tags.html",
    ROOT / "about.md",
    ROOT / "404.md",
    ROOT / "en" / "index.html",
    ROOT / "en" / "blog.html",
    ROOT / "en" / "projects.html",
    ROOT / "en" / "oborbot.html",
    ROOT / "en" / "tags.html",
    ROOT / "en" / "about.md",
    ROOT / "en" / "404.html",
]
TEMPLATE_FILES = [
    ROOT / "_includes" / "site_header.html",
    ROOT / "_includes" / "article_card.html",
    ROOT / "_includes" / "page_landing.html",
    ROOT / "_includes" / "page_projects.html",
    ROOT / "_includes" / "page_oborbot.html",
    ROOT / "_includes" / "page_blog.html",
    ROOT / "_layouts" / "article.html",
]
DATA_FILES = [
    ROOT / "_config.yml",
    ROOT / "_data" / "projects.yml",
]
TRANSLATED_PAGE_PAIRS = [
    (ROOT / "index.html", ROOT / "en" / "index.html", "/en/", "/"),
    (ROOT / "blog.html", ROOT / "en" / "blog.html", "/en/blog/", "/blog/"),
    (ROOT / "projects.html", ROOT / "en" / "projects.html", "/en/projects/", "/projects/"),
    (ROOT / "oborbot.html", ROOT / "en" / "oborbot.html", "/en/projects/oborbot/", "/projects/oborbot/"),
    (ROOT / "tags.html", ROOT / "en" / "tags.html", "/en/tags/", "/tags/"),
    (ROOT / "about.md", ROOT / "en" / "about.md", "/en/about/", "/about/"),
    (ROOT / "404.md", ROOT / "en" / "404.html", "/en/404.html", "/404.html"),
]
MOJIBAKE_MARKERS = ("Ð", "Ñ", "â€”", "â†’", "â€œ", "â€", "Â«", "Â»", "ï¸")


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _front_matter(path: Path) -> dict:
    text = _read_text(path)
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    assert match, f"{path.relative_to(ROOT)} must keep YAML front matter"
    return yaml.safe_load(match.group(1))


@pytest.mark.smoke
def test_public_pages_have_title_and_description() -> None:
    for path in PUBLIC_PAGES:
        meta = _front_matter(path)
        assert meta.get("title"), f"{path.relative_to(ROOT)} needs a title"
        assert meta.get("description"), f"{path.relative_to(ROOT)} needs a description"
        assert meta.get("lang") in {"ru", "en"}, (
            f"{path.relative_to(ROOT)} must declare ru/en language metadata"
        )
        assert meta.get("translation_url"), (
            f"{path.relative_to(ROOT)} must expose a translation_url for the header switch"
        )


@pytest.mark.smoke
def test_page_translation_pairs_are_reciprocal() -> None:
    for ru_path, en_path, ru_translation_url, en_translation_url in TRANSLATED_PAGE_PAIRS:
        ru_meta = _front_matter(ru_path)
        en_meta = _front_matter(en_path)
        assert ru_meta["lang"] == "ru", f"{ru_path.relative_to(ROOT)} must stay Russian"
        assert en_meta["lang"] == "en", f"{en_path.relative_to(ROOT)} must stay English"
        assert ru_meta["translation_url"] == ru_translation_url, (
            f"{ru_path.relative_to(ROOT)} must point to {ru_translation_url}"
        )
        assert en_meta["translation_url"] == en_translation_url, (
            f"{en_path.relative_to(ROOT)} must point back to {en_translation_url}"
        )


@pytest.mark.smoke
def test_homepage_sections_match_navigation_anchors() -> None:
    homepage = _read_text(ROOT / "_includes" / "page_landing.html")
    header = _read_text(ROOT / "_includes" / "site_header.html")
    sections = ("approach", "featured-work", "writing", "contact")
    for section in sections:
        assert f'id="{section}"' in homepage, f"page_landing.html must expose #{section}"
        assert f'href="#{section}"' in header, f"site header must link to #{section}"


@pytest.mark.smoke
def test_public_sources_do_not_contain_common_mojibake_markers() -> None:
    for path in [*PUBLIC_PAGES, *TEMPLATE_FILES, *DATA_FILES]:
        text = _read_text(path)
        assert not any(marker in text for marker in MOJIBAKE_MARKERS), (
            f"{path.relative_to(ROOT)} contains mojibake markers from broken UTF-8 text"
        )


@pytest.mark.smoke
def test_projects_include_exposes_tag_filter_hooks() -> None:
    text = _read_text(ROOT / "_includes" / "page_projects.html")
    for marker in ("data-tag-filter", "data-project-list", "data-tag-card", "data-tag-chip"):
        assert marker in text, (
            f"page_projects.html lost the '{marker}' hook the tag filter depends on"
        )


@pytest.mark.smoke
def test_tag_hub_pages_reuse_the_project_list() -> None:
    for path in (ROOT / "tags.html", ROOT / "en" / "tags.html"):
        assert "page_projects.html" in _read_text(path), (
            f"{path.relative_to(ROOT)} must render the shared project list to stay a real tag hub"
        )


@pytest.mark.smoke
def test_default_layout_includes_the_analytics_snippet() -> None:
    head = _read_text(ROOT / "_layouts" / "default.html").split("</head>")[0]
    assert "{% include analytics.html %}" in head, (
        "default.html dropped the analytics include from <head>, so no page is counted"
    )


@pytest.mark.smoke
def test_analytics_snippet_counts_only_the_published_site() -> None:
    text = _read_text(ROOT / "_includes" / "analytics.html")
    assert re.search(
        r"\{%-?\s*if\s+goatcounter\s*!=\s*\"\"\s+and\s+jekyll\.environment\s*==\s*\"production\"\s*-?%\}",
        text,
    ), "analytics.html must not render outside the production build or without a GoatCounter code"


@pytest.mark.smoke
def test_analytics_snippet_reports_to_the_configured_goatcounter_site() -> None:
    text = _read_text(ROOT / "_includes" / "analytics.html")
    assert "{%- assign goatcounter = site.goatcounter | strip -%}" in text and (
        '"https://{{ goatcounter }}.goatcounter.com/count?p="' in text
    ), (
        "analytics.html does not send counts to the GoatCounter site named in _config.yml"
    )


@pytest.mark.smoke
def test_analytics_snippet_runs_no_third_party_code() -> None:
    text = _read_text(ROOT / "_includes" / "analytics.html")
    assert "<script src" not in text and "gc.zgo.at" not in text, (
        "analytics.html loads a third-party script instead of sending one image request"
    )


@pytest.mark.smoke
@pytest.mark.parametrize("filename", ["Oborbot.exe", "Oborbot-macOS.zip", "Oborbot-Linux-x86_64.tar.gz", "Oborbot-Android.apk", "2033-NevaBay.zip"])
def test_game_page_offers_each_build(filename: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert f'download="{filename}"' in template, f"Game page does not offer {filename}"


@pytest.mark.smoke
@pytest.mark.parametrize(("page", "size"), [("oborbot.html", "557 718 410"), ("en/oborbot.html", "557,718,410")])
def test_game_page_helps_with_a_damaged_android_download(page: str, size: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert size in _front_matter(ROOT / page).get("repair", "") and "{{ page.repair }}" in template, f"{page} does not explain a damaged Android download"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
@pytest.mark.parametrize("section", ["news", "controls", "needs", "saves", "atlas", "viewers"])
def test_game_page_explains_each_topic(page: str, section: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert _front_matter(ROOT / page).get(section) and f"page.{section}" in template, f"{page} does not explain {section}"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
@pytest.mark.parametrize("key", ["W", "Space", "C", "Tab", "J", "E", "F5", "Esc"])
def test_game_page_lists_each_main_key(page: str, key: str) -> None:
    names = " ".join(row["keys"] for row in _front_matter(ROOT / page).get("controls", []))
    assert key in names.split(), f"{page} does not list the {key} key"


@pytest.mark.smoke
def test_game_fleet_has_a_photo_of_each_vehicle() -> None:
    fleet = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_fleet.yml"))
    photos = {path.stem for path in (ROOT / "assets" / "oborbot" / "fleet").glob("*.webp")}
    assert len(fleet) == 22 and {item["photo"] for item in fleet} == photos, "Fleet gallery lacks a photo of some vehicle"


@pytest.mark.smoke
@pytest.mark.parametrize("lang", ["ru", "en"])
def test_game_map_exists_in_each_language(lang: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert (ROOT / "assets" / "oborbot" / f"map-{lang}.webp").is_file() and "/assets/oborbot/map-" in template, f"Game page lacks the {lang} map"


@pytest.mark.smoke
def test_game_radio_has_a_recording_of_each_station() -> None:
    stations = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_radio.yml"))
    tracks = {path.stem for path in (ROOT / "assets" / "oborbot" / "radio").glob("*.m4a")}
    assert len(stations) == 6 and {item["track"] for item in stations} == tracks, "Radio section lacks a recording of some station"


@pytest.mark.smoke
def test_game_radio_waits_for_the_listener() -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert '<audio controls preload="none"' in template, "Radio recordings do not wait for the listener"


@pytest.mark.smoke
def test_game_radio_stops_the_previous_download() -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert "audio.src = audio.src.split('#')[0] + '#t=' + audio.currentTime" in template, "Radio keeps downloading the previous station"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
@pytest.mark.parametrize("source", ["https://newc-42.itch.io/spacewave", "https://freesound.org/s/581829/", "OpenAI"])
def test_game_page_credits_each_music_source(page: str, source: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert source in _front_matter(ROOT / page).get("credits", "") and "{{ page.credits }}" in template, f"{page} does not credit {source}"


@pytest.mark.smoke
def test_game_cast_has_a_recording_of_each_character() -> None:
    cast = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_voices.yml"))
    clips = {path.stem for path in (ROOT / "assets" / "oborbot" / "voices").glob("*.m4a")}
    assert len(cast) == 11 and {item["clip"] for item in cast} == clips, "Voices section lacks a recording of some character"


@pytest.mark.smoke
@pytest.mark.parametrize("field", ["ru", "en", "role_ru", "role_en", "line_ru", "line_en"])
def test_game_cast_describes_each_character(field: str) -> None:
    cast = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_voices.yml"))
    assert all(item.get(field) for item in cast), f"Voices section lacks {field} of some character"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
@pytest.mark.parametrize("source", ["https://huggingface.co/datasets/Aniemore/resd", "https://github.com/snakers4/silero-models"])
def test_game_page_credits_each_voice_source(page: str, source: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert source in _front_matter(ROOT / page).get("voices_credits", "") and "{{ page.voices_credits }}" in template, f"{page} does not credit {source}"


@pytest.mark.smoke
def test_funny_english_has_a_recording_of_each_joke() -> None:
    jokes = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_english.yml"))
    clips = {path.stem for path in (ROOT / "assets" / "oborbot" / "english").glob("*.m4a")}
    assert jokes and {item["clip"] for item in jokes} == clips, "English section lacks a recording of some joke"


@pytest.mark.smoke
@pytest.mark.parametrize("field", ["line", "reply_ru", "reply_en"])
def test_funny_english_writes_out_each_joke(field: str) -> None:
    jokes = yaml.safe_load(_read_text(ROOT / "_data" / "oborbot_english.yml"))
    assert all(item.get(field) for item in jokes), f"English section lacks {field} of some joke"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
def test_funny_english_links_to_its_stream(page: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert "https://www.youtube.com/watch?v=n0-1a-R6o-8" in _front_matter(ROOT / page).get("english_credits", "") and "{{ page.english_credits }}" in template, f"{page} does not link to the stream with the jokes"


@pytest.mark.smoke
@pytest.mark.parametrize("endpoint", ["downloads.json", "total"])
def test_game_page_does_not_expose_download_statistics(endpoint: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert f"https://disk.konkin-nikita.ru/oborbot/{endpoint}" not in template, f"Game page still references {endpoint}"


@pytest.mark.smoke
def test_game_page_links_to_the_source_repository() -> None:
    projects = yaml.safe_load(_read_text(ROOT / "_data" / "projects.yml"))
    game = next(project for project in projects if project["slug"] == "oborbot")
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert game.get("repo") == "https://github.com/nikita-konkin/oborbot-truck" and '<a class="button" href="{{ game.repo }}">' in template.partition("<iframe")[0], "Game source button is missing above the trailer"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
def test_game_page_links_to_the_full_project(page: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert _front_matter(ROOT / page).get("project") and '<a class="button" href="https://disk.konkin-nikita.ru/s/DfadpcprFEpRfyK">{{ page.project }}</a>' in template.partition("<iframe")[0], f"{page} does not link to the full project"


@pytest.mark.smoke
@pytest.mark.parametrize("page", ["oborbot.html", "en/oborbot.html"])
def test_game_page_shows_the_project_password(page: str) -> None:
    template = _read_text(ROOT / "_includes" / "page_oborbot.html")
    assert _front_matter(ROOT / page).get("password") and "<p>{{ page.password }} <code>PxZcwGqYGk</code></p>" in template.partition("<iframe")[0], f"{page} does not show the project password"
