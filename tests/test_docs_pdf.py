#!/usr/bin/env python3
"""Tests for the cross-repository documentation PDF builder.

Run from the portfolio repository root:

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "docs_pdf.py"
RUSTDOCS_PDF_PATH = (
    Path(__file__).resolve().parents[1]
    / "strength-training-app"
    / "tools"
    / "rustdocs_pdf.py"
)
SPEC = importlib.util.spec_from_file_location("docs_pdf", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
docs_pdf = importlib.util.module_from_spec(SPEC)
sys.modules["docs_pdf"] = docs_pdf
SPEC.loader.exec_module(docs_pdf)


def _pdf_dependencies_available() -> bool:
    """Return whether Markdown and a loadable WeasyPrint are installed."""
    try:
        import markdown  # noqa: F401
        import weasyprint  # noqa: F401
    except (ImportError, OSError):
        return False
    return True


PDF_DEPENDENCIES_AVAILABLE = _pdf_dependencies_available()


class DocsPdfTests(unittest.TestCase):
    """Exercise collection, grouping, link rewriting and the CLI."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

        self.write("README.md", "# Portfolio\n")
        self.write("AGENTS.md", "# Portfolio agents\n")
        self.write("docs/README.md", "# Portfolio docs\n")
        self.write("private/docs/portfolio-notes.md", "# Portfolio notes\n")

        self.write("strength-training-app/README.md", "# Server\n")
        self.write("strength-training-app/USER-GUIDE.md", "# Server guide\n")
        self.write("strength-training-app/ROADMAP.md", "# Server roadmap\n")
        self.write("strength-training-app/AGENTS.md", "# Server agents\n")
        self.write("strength-training-app/CHANGELOG.md", "# Server changelog\n")
        self.write("strength-training-app/docs/README.md", "# Server docs\n")
        self.write("strength-training-app/docs/API.md", "# HTTP API\n")
        self.write("strength-training-app/private/docs/server-notes.md", "# Server notes\n")

        self.write("StrengthApp/README.md", "# iOS\n")
        self.write("StrengthApp/USER-GUIDE.md", "# iOS guide\n")
        self.write("StrengthApp/DEVICE-ACCEPTANCE.md", "# Device acceptance\n")
        self.write("StrengthApp/WATCH-ACCEPTANCE.md", "# Watch acceptance\n")
        self.write("StrengthApp/AGENTS.md", "# iOS agents\n")
        self.write("StrengthApp/docs/README.md", "# iOS docs\n")
        self.write("StrengthApp/private/docs/ios-notes.md", "# iOS notes\n")

    def write(self, relative: str, body: str) -> Path:
        """Create a Markdown fixture below the temporary workspace root."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return path

    def collect(self, **kwargs: object) -> list[object]:
        """Collect documents with all three test repositories."""
        return docs_pdf.collect_documents(root=self.root, **kwargs)

    def test_collects_all_three_repositories_and_private_notes(self) -> None:
        documents = self.collect()
        counts = Counter(document.repo.key for document in documents)

        self.assertEqual(counts, {"portfolio": 4, "server": 8, "ios": 7})
        self.assertEqual(
            list(dict.fromkeys(document.repo.key for document in documents)),
            ["portfolio", "server", "ios"],
        )
        relative_paths = {document.relative for document in documents}
        self.assertIn("private/docs/portfolio-notes.md", relative_paths)
        self.assertIn("private/docs/server-notes.md", relative_paths)
        self.assertIn("private/docs/ios-notes.md", relative_paths)
        self.assertEqual(len({document.section_id for document in documents}), 19)

    def test_private_notes_can_be_excluded(self) -> None:
        documents = self.collect(include_private=False)

        self.assertFalse(
            any(document.relative.startswith("private/") for document in documents)
        )
        self.assertEqual(
            Counter(document.repo.key for document in documents),
            {"portfolio": 3, "server": 7, "ios": 6},
        )

    def test_repository_slugs_are_distinct_for_same_relative_path(self) -> None:
        documents = self.collect()
        readmes = [document for document in documents if document.relative == "README.md"]

        self.assertEqual(len(readmes), 3)
        self.assertEqual(len({document.slug for document in readmes}), 3)
        self.assertTrue(all(document.repo.key in document.slug for document in readmes))

    def test_repo_filter_and_explicit_include(self) -> None:
        repos = [repo for repo in docs_pdf.default_repos(self.root) if repo.key == "ios"]
        self.write("StrengthApp/private/docs/extra.md", "# Extra iOS notes\n")

        documents = docs_pdf.collect_documents(
            root=self.root,
            repos=repos,
            include=["StrengthApp/private/docs/extra.md"],
            include_private=False,
        )
        self.assertEqual({document.repo.key for document in documents}, {"ios"})
        self.assertIn("private/docs/extra.md", {document.relative for document in documents})

    def test_include_outside_selected_repositories_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as outside:
            path = Path(outside) / "external.md"
            path.write_text("# External\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "outside the selected repositories"):
                docs_pdf.collect_documents(root=self.root, include=[str(path)])

    def test_rewrite_links_between_repositories(self) -> None:
        self.write(
            "docs/README.md",
            "# Portfolio docs\n\n"
            "[Server API](../strength-training-app/docs/API.md)\n\n"
            "[iOS docs](../StrengthApp/docs/README.md)\n\n"
            "[Same doc](#details)\n\n"
            "[Code](../strength-training-app/strength_coach/cli.py)\n",
        )
        documents = self.collect()
        source = next(
            document
            for document in documents
            if document.repo.key == "portfolio" and document.relative == "docs/README.md"
        )
        server_api = next(
            document
            for document in documents
            if document.display_path == "strength-training-app/docs/API.md"
        )
        ios_readme = next(
            document
            for document in documents
            if document.display_path == "StrengthApp/docs/README.md"
        )

        rewritten = docs_pdf.rewrite_links(
            source.path.read_text(encoding="utf-8"), source, documents
        )

        self.assertIn(f"(#{server_api.section_id})", rewritten)
        self.assertIn(f"(#{ios_readme.section_id})", rewritten)
        self.assertIn(f"(#{source.slug}-details)", rewritten)
        self.assertIn("Code", rewritten)
        self.assertNotIn("strength_coach/cli.py", rewritten)

    def test_build_html_groups_and_labels_the_three_repositories(self) -> None:
        original = docs_pdf._markdown_to_html
        docs_pdf._markdown_to_html = lambda text: "<h1>Document</h1>"
        self.addCleanup(setattr, docs_pdf, "_markdown_to_html", original)
        documents = self.collect()

        output = docs_pdf.build_html(documents, "Test documentation")

        self.assertEqual(output.count('class="repo-divider'), 3)
        for key in ("portfolio", "server", "ios"):
            self.assertIn(f'id="repo-{key}"', output)
            self.assertIn(f'class="doc repo-{key}"', output)
        self.assertIn("Portfolio (strength-app)", output)
        self.assertIn("Server (strength-training-app)", output)
        self.assertIn("iOS client (StrengthApp)", output)
        self.assertIn("strength-training-app/docs/API.md", output)
        self.assertIn("StrengthApp/docs/README.md", output)
        self.assertIn("Documents are grouped by the repository that owns them", output)

    def write_python_api(self) -> None:
        """Create a minimal Sphinx reference below the server fixture."""
        base = self.root / "strength-training-app" / "dist" / "python-api" / "generated"
        base.mkdir(parents=True, exist_ok=True)
        (base / "alpha.html").write_text(
            '<!doctype html><html><head><title>alpha</title></head><body>'
            '<div class="body" role="main">'
            '<h1>alpha module<a class="headerlink" href="#alpha" title="Permalink">¶</a></h1>'
            "<p>Alpha docs.</p>"
            '<p><a href="beta.html#value">Beta</a></p>'
            '<div class="section" id="functions"><dl><dt><code>alpha()</code></dt></dl></div>'
            "</div>"
            '<div class="sphinxsidebar">navigation</div>'
            "</body></html>",
            encoding="utf-8",
        )
        (base / "beta.html").write_text(
            '<!doctype html><html><head><title>beta</title></head><body>'
            '<div class="body" role="main"><h1>beta module</h1><p>Beta docs.</p></div>'
            "</body></html>",
            encoding="utf-8",
        )

    def write_swift_api(self) -> None:
        """Create a minimal DocC RenderNode tree below the iOS fixture."""
        base = self.root / "dist" / "swift-api" / "data" / "documentation"
        module_dir = base / "strengthcore"
        module_dir.mkdir(parents=True, exist_ok=True)
        module = {
            "identifier": {"url": "doc://StrengthCore/documentation/StrengthCore"},
            "metadata": {
                "title": "StrengthCore",
                "role": "collection",
                "modules": [{"name": "StrengthCore"}],
            },
            "topicSections": [
                {
                    "title": "Classes",
                    "identifiers": ["doc://StrengthCore/documentation/StrengthCore/IOSAPIClient"],
                }
            ],
            "references": {
                "doc://StrengthCore/documentation/StrengthCore/IOSAPIClient": {
                    "title": "IOSAPIClient",
                    "abstract": [{"type": "text", "text": "Pairing and requests."}],
                }
            },
        }
        (base / "StrengthCore.json").write_text(json.dumps(module), encoding="utf-8")

        article = {
            "identifier": {"url": "doc://StrengthCore/documentation/StrengthCore/StrengthCore"},
            "metadata": {
                "title": "StrengthCore",
                "role": "collectionGroup",
                "modules": [{"name": "StrengthCore"}],
            },
            "abstract": [{"type": "text", "text": "Shared client contracts."}],
            "primaryContentSections": [
                {
                    "kind": "content",
                    "content": [
                        {
                            "kind": "paragraph",
                            "inlineContent": [
                                {"type": "text", "text": "The server remains authoritative."}
                            ],
                        }
                    ],
                }
            ],
        }
        (module_dir / "strengthcore.json").write_text(json.dumps(article), encoding="utf-8")

        symbol = {
            "identifier": {
                "url": "doc://StrengthCore/documentation/StrengthCore/IOSAPIClient"
            },
            "metadata": {
                "title": "IOSAPIClient",
                "role": "symbol",
                "modules": [{"name": "StrengthCore"}],
            },
            "primaryContentSections": [
                {
                    "kind": "declarations",
                    "declarations": [
                        {"languages": ["swift"], "tokens": [{"text": "class IOSAPIClient"}]}
                    ],
                }
            ],
        }
        (module_dir / "iosapiclient.json").write_text(json.dumps(symbol), encoding="utf-8")

    def write_rust_api(self) -> None:
        """Create a minimal rustdoc site below the server fixture."""
        base = self.root / "strength-training-app" / "rust" / "target" / "doc"
        crate = base / "resolver_core"
        crate.mkdir(parents=True, exist_ok=True)
        (crate / "index.html").write_text(
            '<!doctype html><html lang="en"><head>'
            "<title>resolver_core - Rust</title></head><body>"
            '<nav class="sidebar">navigation</nav>'
            '<main><div class="width-limiter">'
            '<section id="main-content" class="content" tabindex="-1">'
            '<div class="main-heading"><h1>Crate <span>resolver_core</span>'
            '<button id="copy-path">Copy item path</button></h1>'
            '<span class="sub-heading"><a class="src" href="../src/lib.rs">Source</a></span>'
            "</div>"
            '<details class="toggle top-doc" open>'
            '<summary class="hideme"><span>Expand description</span></summary>'
            '<div class="docblock"><p>Crate docs.</p></div></details>'
            '<h2 id="structs">Structs<a class="anchor" href="#structs">§</a></h2>'
            '<dl><dt><a href="struct.Demo.html">Demo</a></dt></dl>'
            "</section></div></main></body></html>",
            encoding="utf-8",
        )
        (crate / "struct.Demo.html").write_text(
            '<!doctype html><html lang="en"><head>'
            "<title>Demo in resolver_core - Rust</title></head><body>"
            '<nav class="sidebar">navigation</nav>'
            '<main><div class="width-limiter">'
            '<section id="main-content" class="content" tabindex="-1">'
            '<div class="main-heading"><h1>Struct <span class="struct">Demo</span>'
            '<button id="copy-path">Copy item path</button></h1>'
            '<span class="sub-heading"><a class="src" href="../src/lib.rs">Source</a></span>'
            "</div>"
            '<pre class="rust item-decl"><code>pub struct Demo;</code></pre>'
            '<details class="toggle top-doc" open>'
            '<summary class="hideme"><span>Expand description</span></summary>'
            '<div class="docblock"><p>Demo docs.</p></div></details>'
            '<h2 id="fields">Fields<a class="anchor" href="#fields">§</a></h2>'
            '<span id="structfield.value" class="structfield">'
            "<code>pub value: u32</code></span>"
            '<section id="impl-Demo"><h3>impl Demo</h3>'
            '<a href="index.html#structs">Back to crate</a></section>'
            "</section></div></main></body></html>",
            encoding="utf-8",
        )
        cli = base / "resolver_cli"
        cli.mkdir(parents=True, exist_ok=True)
        (cli / "index.html").write_text(
            '<!doctype html><html lang="en"><head>'
            "<title>resolver_cli - Rust</title></head><body>"
            '<nav class="sidebar">navigation</nav>'
            '<main><section id="main-content" class="content">'
            '<div class="docblock"><p>CLI docs.</p></div>'
            "</section></main></body></html>",
            encoding="utf-8",
        )

    def test_python_api_pages_drop_navigation_and_link_between_pages(self) -> None:
        self.write_python_api()

        pages = docs_pdf.collect_python_api(self.root)

        self.assertEqual([page.title for page in pages], ["alpha module", "beta module"])
        alpha = pages[0]
        self.assertNotIn("navigation", alpha.body_html)
        self.assertNotIn("Permalink", alpha.body_html)
        self.assertIn('id="python-api-alpha-functions"', alpha.body_html)
        self.assertIn('href="#python-api-beta-value"', alpha.body_html)
        self.assertEqual(alpha.repo_key, "server")
        self.assertEqual(alpha.source, "strength-training-app/dist/python-api/generated/alpha.html")

    def test_swift_api_pages_render_catalogs_and_skip_symbols_by_default(self) -> None:
        self.write_swift_api()

        pages = docs_pdf.collect_swift_api(self.root)

        self.assertEqual(len(pages), 2)
        article = next(page for page in pages if "authoritative" in page.body_html)
        self.assertIn("Shared client contracts.", article.body_html)
        self.assertEqual(article.repo_key, "ios")
        module = next(page for page in pages if "Classes" in page.body_html)
        self.assertIn("IOSAPIClient", module.body_html)
        self.assertIn("Pairing and requests.", module.body_html)

        with_symbols = docs_pdf.collect_swift_api(self.root, include_symbols=True)
        self.assertEqual(len(with_symbols), 3)
        self.assertEqual(len({page.key for page in with_symbols}), 3)
        symbol = next(page for page in with_symbols if page.title == "IOSAPIClient")
        self.assertIn("class IOSAPIClient", symbol.body_html)

    def test_rust_api_pages_drop_navigation_and_link_between_pages(self) -> None:
        self.write_rust_api()

        pages = docs_pdf.collect_rust_api(self.root)

        self.assertEqual(
            [page.title for page in pages], ["resolver_core", "Demo", "resolver_cli"]
        )
        by_title = {page.title: page for page in pages}
        crate = by_title["resolver_core"]
        item = by_title["Demo"]
        self.assertNotIn("navigation", crate.body_html)
        self.assertNotIn("Source", crate.body_html)
        self.assertNotIn("Copy item path", crate.body_html)
        self.assertNotIn("Expand description", crate.body_html)
        self.assertIn("Crate docs.", crate.body_html)
        self.assertIn(f'href="#{item.key}"', crate.body_html)
        self.assertIn(f'id="{item.key}-fields"', item.body_html)
        self.assertIn(f'href="#{crate.key}-structs"', item.body_html)
        self.assertIn("impl Demo", item.body_html)
        self.assertEqual(crate.repo_key, "server")
        self.assertEqual(crate.group, "Rust API reference (resolver_core)")
        self.assertEqual(
            crate.source,
            "strength-training-app/rust/target/doc/resolver_core/index.html",
        )

        without_symbols = docs_pdf.collect_rust_api(self.root, include_symbols=False)
        self.assertEqual(
            [page.title for page in without_symbols], ["resolver_core", "resolver_cli"]
        )

    def test_rust_api_pages_are_bundled_into_the_combined_reference(self) -> None:
        self.write_python_api()
        self.write_rust_api()
        self.write_swift_api()
        original = docs_pdf._markdown_to_html
        docs_pdf._markdown_to_html = lambda text: "<h1>Document</h1>"
        self.addCleanup(setattr, docs_pdf, "_markdown_to_html", original)

        documents = self.collect()
        api_pages = docs_pdf.collect_api_pages(root=self.root)
        output = docs_pdf.build_html(documents, api_pages=api_pages)

        self.assertEqual(
            [page.title for page in api_pages if page.group == "Rust API reference (resolver_core)"],
            ["resolver_core", "Demo"],
        )
        self.assertIn("Rust API reference (resolver_core)", output)
        self.assertIn('id="api-rust-api-resolver-core-index"', output)
        self.assertIn("CLI docs.", output)

    def test_rust_readme_is_bundled_with_server_documents(self) -> None:
        self.write("strength-training-app/rust/README.md", "# Rust resolver\n")

        documents = self.collect()

        server_paths = {
            document.relative for document in documents if document.repo.key == "server"
        }
        self.assertIn("rust/README.md", server_paths)

    def test_api_pages_follow_the_selected_repositories(self) -> None:
        self.write_python_api()
        self.write_swift_api()
        repos = docs_pdf.default_repos(self.root)

        server_only = docs_pdf.collect_api_pages(root=self.root, repos=[repos[1]])
        ios_only = docs_pdf.collect_api_pages(root=self.root, repos=[repos[2]])

        self.assertEqual({page.repo_key for page in server_only}, {"server"})
        self.assertEqual({page.repo_key for page in ios_only}, {"ios"})

    def test_build_html_adds_api_reference_sections_and_contents(self) -> None:
        self.write_python_api()
        self.write_swift_api()
        original = docs_pdf._markdown_to_html
        docs_pdf._markdown_to_html = lambda text: "<h1>Document</h1>"
        self.addCleanup(setattr, docs_pdf, "_markdown_to_html", original)

        documents = self.collect()
        api_pages = docs_pdf.collect_api_pages(root=self.root)
        output = docs_pdf.build_html(documents, api_pages=api_pages)

        self.assertEqual(output.count('class="doc api-page'), len(api_pages))
        self.assertIn("Python API reference", output)
        self.assertIn("Swift API reference (StrengthCore)", output)
        self.assertIn('class="toc-api toc-group-server"', output)
        self.assertIn('id="api-python-api-alpha"', output)
        self.assertIn("4 API pages", output)

    def test_help_explains_how_to_run_and_lists_all_repositories(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as raised:
            docs_pdf.main(["--help"])

        self.assertEqual(raised.exception.code, 0)
        help_text = output.getvalue()
        for token in (
            "python3 scripts/docs_pdf.py",
            "portfolio",
            "strength-training-app",
            "StrengthApp",
            "Rust",
            "--repo",
            "--no-private",
            "--no-api-reference",
            "--api-symbols",
            "--list",
            "requirements-docs.txt",
        ):
            self.assertIn(token, help_text)

    def test_list_groups_documents_by_repository(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = docs_pdf.main(["--root", str(self.root), "--list"])

        self.assertEqual(result, 0)
        text = output.getvalue()
        self.assertIn("== Portfolio (strength-app)", text)
        self.assertIn("== Server (strength-training-app)", text)
        self.assertIn("== iOS client (StrengthApp)", text)
        self.assertIn("19 documents and 0 API pages across 3 repositories", text)

    def test_missing_repository_is_reported_as_an_error(self) -> None:
        empty = self.root / "empty"
        empty.mkdir()
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result = docs_pdf.main(["--root", str(empty), "--list"])

        self.assertEqual(result, 1)
        self.assertIn("repository not found", errors.getvalue())

    def load_rustdocs_pdf(self) -> object:
        """Load the standalone Rust docs PDF utility module."""
        spec = importlib.util.spec_from_file_location("rustdocs_pdf", RUSTDOCS_PDF_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules["rustdocs_pdf"] = module
        spec.loader.exec_module(module)
        return module

    def test_rustdocs_pdf_utility_uses_the_same_pages_and_lists_them(self) -> None:
        self.write_rust_api()
        utility = self.load_rustdocs_pdf()
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            result = utility.main(["--root", str(self.root), "--list"])

        self.assertEqual(result, 0)
        text = output.getvalue()
        self.assertIn("== Rust API reference (resolver_core)", text)
        self.assertIn("3 pages across 2 crates", text)
        self.assertEqual(
            [page.key for page in utility.collect_pages(root=self.root)],
            [page.key for page in docs_pdf.collect_rust_api(self.root)],
        )
        self.assertIn(
            "Rust API reference (resolver_core)",
            utility.build_html(utility.collect_pages(root=self.root)),
        )

    def test_rustdocs_pdf_utility_reports_missing_rustdoc(self) -> None:
        utility = self.load_rustdocs_pdf()
        errors = io.StringIO()

        with contextlib.redirect_stderr(errors):
            result = utility.main(["--root", str(self.root)])

        self.assertEqual(result, 1)
        self.assertIn("no rustdoc pages found", errors.getvalue())

    @unittest.skipUnless(
        PDF_DEPENDENCIES_AVAILABLE,
        "optional documentation PDF dependencies are not installed",
    )
    def test_render_pdf_writes_a_pdf(self) -> None:
        output = self.root / "dist" / "docs.pdf"
        with contextlib.redirect_stdout(io.StringIO()):
            result = docs_pdf.main(
                ["--root", str(self.root), "--no-private", "-o", str(output)]
            )

        self.assertEqual(result, 0)
        self.assertTrue(output.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
