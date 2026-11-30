# Regression in Hugo 0.154.1: REF_NOT_FOUND for ref "definitions/_" (section exists, worked in previous versions)

Source: https://github.com/gohugoio/hugo/issues/14344 (opened 2026-01-03T17:30:47Z). Everything below is copied verbatim from the thread, up to 2026-02-16T15:02:38Z (exclusive).

## Issue body

Hi Hugo team,

I’m hitting a reproducible REF_NOT_FOUND error in Hugo 0.154.1 when referencing a section whose name is `_` (underscore). This worked correctly in earlier Hugo versions.

Environment:
- macOS (Apple Silicon)
- Hugo: v0.154.1+extended+withdeploy darwin/arm64 (installed via Homebrew)
- Previously working on: Hugo 0.152.0
- Theme/modules: HBStack + hugomods/shortcodes

Content structure:
- `content/_index.md`
- `content/definitions/_index.md`
- `content/definitions/_/_index.md`
- `content/definitions/_/<many leaf bundles>/index.md`

The section `definitions/_` exists and is rendered at:
  `/definitions/_/`

Confirmed via:
  `hugo list all | rg `/definitions/_/``
which shows the section with kind=section and the correct permalink.

Repro steps:
1) In `content/_index.md` (homepage), add:
     `{{< ref "definitions/_" >}}`
2) Run:
     `hugo --gc --cleanDestinationDir`

Actual result:
  `ERROR [en] REF_NOT_FOUND: Ref "definitions/_": ".../content/_index.md:...": page not found`

Expected result:
  ref `definitions/_` should resolve to `/definitions/_/`

Important notes:
- This exact ref worked in previous Hugo versions (same content, same structure).
- The problem appears only when the last path segment is `_`.
- Other refs such as`{{< ref "definitions/a" >}}` work normally.
- The failure occurs both:
  - in Markdown (`{{< ref "definitions/_" >}}`)
  - inside shortcodes that call ref internally
- Using a literal URL (`/definitions/_/`) works.
- The section is not disabled, draft, or headless.

Workarounds:
- Hardcode the link: `/definitions/_/`
- Avoid using ref for `_` sections

This looks like a regression or path normalization issue in ref resolution involving `_` as a section name.

Happy to provide a minimal reproduction repository if needed.

## Comment 1 — 2026-01-04T16:08:53Z — https://github.com/gohugoio/hugo/issues/14344#issuecomment-3708212778

Although I question the wisdom of using an underscore for a directory name in any Hugo site, note that this  began in v0.153.0 not v0.154.1.

## Comment 2 — 2026-01-04T18:15:12Z — https://github.com/gohugoio/hugo/issues/14344#issuecomment-3708306281

Yes, it fails in 0.153.x and doesn't fail in 0.152.2
"underscore" is used for dictionary-like site to "catch all" non-alphabetic symbols; `/_/`, `/a/`, `/b/`, ..., `/z/`, ...
I'd use `/#/` instead but Netlify Linux build servers don't support filenames starting with `#`

## Comment 3 — 2026-01-10T15:25:44Z — https://github.com/gohugoio/hugo/issues/14344#issuecomment-3733030810

I was able to reproduce the issue with this integration test on v0.153.0 and onward. I'd be happy to work on a fix if someone can point me in the right direction.

```go
// Issue 14344
func TestRefUnderscoreIssue14344(t *testing.T) {
	t.Parallel()

	files := `
-- hugo.toml --
baseURL = 'https://example.org/'
-- layouts/home.html --
{{ .Content }}
-- content/_index.md --
---
title: home
---
{{% ref "definitions/_" %}}
-- content/definitions/_/_index.md --
---
title: underscore
---
`

	b := hugolib.Test(t, files)

	b.AssertFileContent("public/index.html",
		`https://example.org/definitions/_/`,
	)
}
```

## Comment 4 — 2026-02-16T14:47:44Z — https://github.com/gohugoio/hugo/issues/14344#issuecomment-3908883641

It seems this regression was introduced [as part of the dimensions feature](https://github.com/bep/hugo/commit/264022a75a8e4d91d7461747eef4d06267cc519f#diff-73eb5682022a1cf7c0643d977602c6e151a12dfd6792d17f320faeeeaef16c64R191) enhancements in this commit. The `parseIdentifier` seems to interpret a single underscore in a path as a custom identifier (strips leading and trailing underscore, leaving nothing).
