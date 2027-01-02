---
icon: lucide/scroll-text
---
# Changelog

## Unreleased

-   **FIX**: Blocks.Caption: Honor the automatic level limit when a figure has a manual number.
-   **ENHANCE**: Arithmatex: Reject a `tex_inline_wrap` or `tex_block_wrap` that is not a list of two strings with a
    clear `ValueError` instead of an `IndexError` or silently ignoring extra items.
-   **ENHANCE**: InlineHilite: Greatly improve speed when a paragraph contains many unmatched runs of backticks.
-   **FIX**: Blocks: Ranged number validators now reject `NaN` when a minimum or maximum is set.
-   **FIX**: Blocks: Fix the error message when a value exceeds the maximum of a ranged number validator.
-   **FIX**: MagicLink: Keep the default exclusions for a custom host when overriding the exclusions for an
    unrelated provider.
-   **FIX**: MagicLink: Do not include the trailing slash in the text and title of shortened Bitbucket repository
    links.
-   **FIX**: MagicLink: Shorten social links when `hide_protocol` is enabled and `repo_url_shortener` is not.
-   **FIX**: MagicLink: Do not shorten links to custom repository providers when only `social_url_shortener` is enabled.
-   **FIX**: MagicLink: Do not treat the query or fragment of a link, such as `https://github.com/user/repo#readme`, as
    part of the repository name, or as part of the title in Bitbucket issue and pull request links. These links are no
    longer shortened.
-   **FIX**: Snippets: Report missing sections in empty files when `check_paths` is enabled.
-   **FIX**: Snippets: Decode downloaded content before splitting it into lines so that snippets encoded in
    UTF-16 are read correctly.
-   **FIX**: FancyLists: A generic list marker, such as `#.`, no longer inherits the type of the list directly before it
    if that list uses the other convention, such as `B)`. It now starts a decimal list, as documented.
-   **FIX**: FancyLists: Fix a crash when an unordered list follows an empty `#!html <ul>` element.
-   **FIX**: SmartSymbols: Convert ordinal numbers with a thousands separator if the last group starts with a zero, such
    as `1,000th` and `10,001st`. `1,100th` was already converted.
-   **FIX**: Details, Tabbed: Keep the parent item's text and checkbox before a nested list when a paragraph
    follows the list.
-   **FIX**: ProgressBar: Fix a crash on fractions with numbers too large for a float.
-   **FIX**: Blocks: Keep a list item's text before a nested list when a block follows the list without a blank line.
-   **FIX**: PathConverter: Preserve the last segment of a relative link when it names the output directory
    or one of its parents without a trailing slash.
-   **FIX**: PathConverter: On Windows, fix links when `base_path` or `relative_path` is the root of a network share with
    no trailing separator, such as `\\server\share`.

## 14.1

-   **NEW**: Slugs: Add the `keep_marks` option to keep combining marks, such as vowel signs and viramas, in slugs.
-   **NEW**: Blocks.Caption: Add the `link_text` option to generate the text of empty, same-page links to numbered
    figures, such as `[](#fig-id)` becoming `Figure 1`. Figure types accept a new `link` template for this text.
-   **NEW**: Blocks: Add the `text_only` decorator for third-party blocks to mark an `on_validate` event that only depends
    on the argument and options. This avoids validating a rejected block again for every line, such as a header, that is
    parsed directly before it.
-   **ENHANCE**: SmartSymbols: Greatly improve speed when a paragraph contains a large number of symbols.
-   **ENHANCE**: FancyLists: Greatly improve speed when the list type changes many times with no blank lines in between.
-   **ENHANCE**: Blocks, Details, Tabbed, FancyLists: Greatly improve speed when there are many consecutive headers or
    horizontal rules with no blank lines in between, especially when followed by a block with invalid options.
-   **ENHANCE**: Blocks: Greatly improve speed when an option that must be an HTML identifier, such as `type` or an `id`
    or `class` in `attrs`, is given a very long, invalid value.
-   **FIX**: Blocks.HTML, Blocks.Caption: Resolve CSS escapes in the selector, so `div.md\:flex` gives the class
    `md:flex` and `[title="say \"hi\""]` gives the value `say "hi"`, instead of keeping the backslashes. A literal
    backslash, even in a quoted value, must be escaped: `[title="C:\\temp"]`.
-   **FIX**: Blocks.HTML: Resolve CSS escapes in the tag name as well, so `my\:tag` gives the tag `my:tag`. Tag and
    attribute names with escaped characters that would break the HTML tag, such as `div\>x`, are now rejected.
-   **FIX**: Blocks.HTML: Reject tag names that do not start with an ASCII letter, such as `_x`, as HTML does not treat
    them as tags.
-   **FIX**: Blocks.HTML, Blocks.Caption: Only lowercase ASCII letters in tag and attribute names, as HTML does.
-   **FIX**: PathConverter: Links that end with `.` or `..`, such as `..` or `..?lang=en#intro`, are now also treated as
    directories and converted with a trailing slash.
-   **FIX**: PathConverter: Links are now resolved as URLs instead of being decoded to a file path and encoded again.
    Encoded characters, such as `%2F`, and semicolons, such as in `page.html;` or `..;v=1`, are kept as they are, and
    characters that are allowed in a URL, such as `@` and `+`, are no longer encoded.
-   **FIX**: PathConverter, B64: Ignore white space around a link, as browsers do.
-   **FIX**: B64: Never embed a local file for a URL, such as `https://example.com/image.png` or `other:image.png`, even
    if its path matches a local file.
-   **FIX**: B64: On Windows, ignore case when checking if an image is under the restricted path. In Python 3.14+, images
    with an absolute path, such as `C:/path/image.png`, were always rejected.
-   **FIX**: B64: Find images with a semicolon in their name, such as `a;b.png`. If there is no such file, what follows
    the semicolon is still ignored, so `image.png;v=1` embeds `image.png`.
-   **FIX**: Blocks: Fix an exception when an option name is not a string, such as `1`, or is `self`, `parent`, or `arg`.
    Such blocks are now rejected like any other block with an unknown option.
-   **FIX**: Blocks: Fix an infinite loop with certain malformed, nested blocks where a block could be moved into itself.
-   **FIX**: Blocks: Fix quadratic processing time with many consecutive blocks that have no blank lines between them.
-   **FIX**: Blocks Tab: Fix quadratic processing time with many tabs in one tab group.
-   **FIX**: Blocks: Fix many consecutive blocks nested directly in another block, with no blank lines between them,
    being treated as too deeply nested and left as plain text.
-   **FIX**: Blocks: Fix an infinite loop, or repeated content, when a block directly follows a blockquote or list that
    contains another block, with no blank line between them.
-   **FIX**: Blocks: When an end fence closes a nested block instead of the outer block, such as when both use the same
    fence length, properly end the nested block. Previously, the outer block was ended twice, which could cause incorrect
    output, an exception, or an infinite loop.
-   **FIX**: Blocks.Caption: Keep the space between an auto-generated caption prefix and a caption that starts with
    inline formatting (such as `*italic*` or `` `code` ``).
-   **FIX**: Blocks.Caption: Fix a crash when an author sets an attribute, such as `__figure_num`, that the extension
    used internally for numbering. Such attributes are now treated like any other attribute.
-   **FIX**: Blocks.Caption: Fix a crash when a numbered caption specifies a dotted nesting depth, such as `^1.2`, or an
    extremely large number. Nesting depths that are dotted or greater than 99, and numbers longer than 100 characters,
    are now rejected as invalid. The combined nesting depth of nested captions is also limited to 99.
-   **FIX**: Snippets: A snippet path that is a directory is now treated as a missing snippet instead of raising an
    unexpected error, and no longer hides a file with the same name in a later base path.
-   **FIX**: Snippets: On Windows, ignore case when checking if a snippet is under a restricted base path.
-   **FIX**: Snippets: Fix a snippet that includes itself being inserted more than once if its path is written
    differently, such as with a different case on file systems that ignore case, or if it is included through a link.
-   **FIX**: Blocks.Caption: When a caption starts with block-level raw HTML, such as a fenced code block or a raw
    `<div>`, the caption prefix is placed in its own paragraph instead of wrapping the HTML in a paragraph.
-   **FIX**: InlineHilite: Fix lines being joined together, with nothing between them, when inline code that is
    highlighted with Pygments spans more than one line. Line endings in inline code are now always converted to a space.
-   **FIX**: MagicLink: Do not match a repository shorthand reference from the middle of a path segment, such as linking
    `ile.py#1` in `path/to/file.py#1` or `c#1` in `aa/bb/cc#1`.
-   **FIX**: Blocks.Tab, Tabbed (legacy): Fix an exception, or tabs missing their IDs, when slugs are enabled and both
    extensions are enabled with a different `alternate_style`, even if only one syntax is used. Using both extensions
    together is still not recommended.
-   **FIX**: Highlight: Apply `line_spans`, `line_anchors`, and `anchor_linenums` to indented code blocks, not just fenced
    code blocks.
-   **FIX**: Highlight: Fix issue where text directly following an indented code block in a tight list could be lost.
-   **FIX**: Blocks: Fix issue where a block with blank lines in a `def_list` definition rendered its content as code and
    did not end.
-   **FIX**: Blocks: Fix issue where content could lose indentation when in a block that creates a list or list item, such
    as `/// html | ul`, or in multiple levels of lists. In some cases, this could also cause an infinite loop.
-   **FIX**: MagicLink: Fix Bitbucket commit and compare links that led to a 404 page. Bitbucket links of the form
    `/commits/<hash>` and `/branches/compare/<newer>..<older>#diff` are now also shortened.
-   **FIX**: MagicLink: Shorten `http` links to GitHub, GitLab, Bitbucket, and X the same way as `https` links.
-   **FIX**: MagicLink: Links to the configured `user` and `repo` that use `www.` are now shortened as internal links, such
    as `#1` instead of `user/repo#1`.
-   **FIX**: MagicLink: Shorten `http` links to custom providers when `hide_protocol` is enabled.
-   **FIX**: MagicLink: Shorten links with an uppercase or mixed-case protocol, such as `HTTPS://github.com/user`,
    when `hide_protocol` is enabled.
-   **FIX**: SmartSymbols: Only convert fractions that stand alone. Fractions that touch an ASCII letter or `_`, or that
    are joined to other text by `.`, `,`, or `:`, such as in `10.0.0.1/8`, `1.5/8`, or `1/2.html`, are now left as is.
-   **FIX**: Quotes: Fix a leading `>` in a custom callout title being silently removed. It is now parsed as a blockquote,
    and can be escaped (`\>`) to be used as text.
-   **FIX**: BracketSpan: Fix brackets in a nested span's attributes, such as `title="Shortcut [Ctrl+S]"`, breaking
    the outer span and replacing text in a following span.
-   **FIX**: FancyLists: The `type` of a `fancylists` block is only meant to resolve ambiguous list markers and is now
    ignored if the first list item is not valid for that type, including its case. For example, `ii.` with `type=I` now
    creates a lowercase Roman numeral list instead of being labeled as uppercase. A specified `start` still applies.
-   **FIX**: FancyLists: Fix an exception when a caption is the first thing in a `fancylists` block.
-   **FIX**: Blocks.Admonition, Blocks.Details: Honor an empty default title (`title: ''`) in custom `types`, and no longer
    ignore the custom `class` when the default title is empty.
-   **FIX**: Keys: Fix an alias, such as `cmd`, overriding a key with the same name that is defined in `key_map`.
-   **FIX**: Details, Blocks.Details, Blocks.Admonition: Fix exponential processing time with certain titles that start
    with `#` and end with a backslash.

## 14.0.1

-   **ENHANCE**: Tasklist: Reduce memory usage by processing list items directly under each parent.
-   **ENHANCE**: Caption, Tabbed, Blocks Tab: Only build a document-wide parent map when it is actually needed.
-   **FIX**: Blocks: Fix parsing slowing down dramatically as the amount of content inside a block grows.
-   **FIX**: Slugs: Treat backslashes in a word separator literally instead of as replacement escapes.
-   **FIX**: ProgressBar: Better fraction and progress class level calculations.
-   **FIX**: SmartSymbols: Do not convert fractions that are part of a longer slash-separated sequence, such as the
    date `1/2/2025` or the path `/api/1/2`.
-   **FIX**: PathConverter: Keep the trailing slash on converted links that point to a directory, such as `guide/` or
    `guide/?lang=en#intro`. On Windows, a trailing backslash is kept as a trailing slash.
-   **FIX**: PathConverter, B64: Convert unquoted `src` and `href` (PathConverter only) values in raw HTML.
-   **FIX**: PathConverter, B64: Read attributes in raw HTML the way browsers do, just like StripHTML, so that a tag is
    no longer skipped due to things like attribute names such as `@click` or attributes separated by `/`.

## 14.0

-   **BREAK**: BetterEm, Caret, Tilde, Mark: When CommonMark punctuation rules are enabled, escaped punctuation is now
    treated as punctuation, as it is in CommonMark (e.g. `**a\-**b` is no longer bold). Escaping punctuation is no
    longer a way around the rules; disable `punctuation` instead.
-   **NEW**: Caret, Tilde: `punctuation` now defaults to `None`, which enables CommonMark punctuation rules only when
    superscript or subscript is disabled, just as before. An explicit `True` or `False` is now always respected.
    Previously, `False` was ignored when superscript or subscript was disabled.
-   **NEW**: Mark: Add a `punctuation` option to allow disabling CommonMark punctuation rules.
-   **NEW**: Snippets: Add the `url_max_time` option to limit the total time spent on a single URL, including retries.
    The default is 60 seconds.
-   **NEW**: Require at least Python Markdown 3.11.0 for performance improvements.
-   **NEW**: The `extra` install option now requires at least Pygments 2.20.
-   **NEW**: Highlight: Require at least Pygments 2.20 when Pygments is enabled. If using an older version, an error
    will be raised.
-   **FIX**: Critic: Reject an invalid `mode` instead of silently treating it as `reject`.
-   **FIX**: ProgressBar: Reject non-positive `progress_increment` values when `level_class` is enabled.
-   **FIX**: SuperFences, Highlight, Arithmatex: Preserve double quotes in HTML attribute values, including custom
    fences, without double-encoding existing character references.
-   **FIX**: Highlight: Fix character references (e.g. `&quot;`) in `css_class` and in the IDs of line spans and line
    anchors being escaped twice with Pygments 2.20+.
-   **FIX**: Blocks: Fix a block that follows another block with no blank line between them, in a list nested in a
    block, being moved out of the list.
-   **FIX**: FancyLists: Numbered lists should only accept ASCII digits.
-   **FIX**: PathConverter, B64: Fix Windows `file://` URLs that use backslashes raising a `ValueError` on
    Python 3.16.
-   **FIX**: PathConverter: Escape converted URLs so that quotes in a query or fragment cannot break out of the
    attribute and literal character references (e.g. `&amp;copy;`) are preserved.
-   **FIX**: PathConverter: Keep an empty query or fragment (e.g. `page.html#`) when converting URLs.
-   **FIX**: PathConverter: Do not convert links that start with `//` when a slash is written as a character reference.
-   **FIX**: PathConverter, B64: Fix an unescaped `&` in a raw HTML URL being read as a character reference when it is
    followed by a name that only starts like one (e.g. `?a=1&region=us` became `?a=1®ion=us`).
-   **FIX**: MagicLink: The `mention` label is now used in the title of shortened user links.
-   **FIX**: StripHTML: Read attributes the way browsers do, so attributes are no longer missed when they are separated
    by `/` (`<img/onerror=...>`) or by nothing after a quoted value, or when the tag contains a name or unquoted value
    with characters such as `@`, `.`, or `"`. Text inside the value of another attribute is no longer stripped, and
    `on*` attributes and attributes listed in `strip_attributes` are now also stripped when they have no value
    (`<details open>`).
-   **FIX**: StripHTML: End tags are read with their attributes, as browsers do, so a quoted value in an end tag no
    longer hides the tags that follow it, and an end tag with attributes or a slash (`</script x>`) now ends the content
    of `script` and `style`.
-   **FIX**: StripHTML: Improve scanning time caused by long runs of white space in a tag.
-   **FIX**: StripHTML: Fix a `KeyError` when a tag name only matches `script` or `style` through Unicode case folding
    (e.g. `<ſcript>`).
-   **FIX**: BetterEm, Caret, Tilde, Mark: Pair delimiters in the same order as the CommonMark reference
    implementation. This fixes a number of cases that did not follow CommonMark, including the "rule of 3" when
    the closer can also open, text after several spans that close at once ending up in the wrong span, and
    pairing resuming in the middle of a delimiter run that could not be used.
-   **FIX**: BetterEm, Caret, Tilde, Mark: Inline elements (code, HTML, links, etc.) next to a delimiter count as
    punctuation, as their source would in CommonMark, and hard line breaks count as white space.
-   **FIX**: Caret, Tilde: The "no space" rule for superscript and subscript is now applied while pairing in
    CommonMark order: only the superscript/subscript part of a pair is dropped when its content would contain
    white space (e.g. `^^^a b^^^` is now `^<ins>a b</ins>^`). This also fixes cases where superscript and
    subscript could contain unescaped white space.
-   **FIX**: BetterEm, Caret, Tilde, Mark: The rest of a closing delimiter run that directly follows an escaped
    space is classified like the whole run.
-   **FIX**: Caret, Tilde: Fix input that took quadratic time with the "no space" rule (e.g. `x^2 x^2 ...`) (#3097).
-   **FIX**: ProgressBar: Fix quadratic processing time with many unclosed titles or attribute lists. Titles and
    attribute lists can no longer contain the start of another progress bar (`[=`). In titles, it can be escaped
    (`\[=`).
-   **FIX**: Blocks.Caption: Fix nested figure numbering inflating depth (and skipping `auto_level` prematurely) under
    relative depths or manual numbers, and clean up internal `__figure_num` attributes on skipped or unprefixed figures.
-   **FIX**: Blocks.Tab: Fix consecutive tabs not being grouped when the tab group has additional classes.
-   **FIX**: Blocks: Do not add duplicate classes when applying `attrs`.
-   **FIX**: Tabbed (legacy): Fix an exception when a tab follows an HTML element that uses the same classes as a tab
    group.
-   **FIX**: Blocks.Tab, Tabbed (legacy): When `slugify` is enabled, only assign slugs to generated tab groups. An HTML
    element that uses the same classes as a tab group could cause an exception or have its IDs replaced.
-   **FIX**: SuperFences: Fix exponential processing time in fence headers with many quoted options followed by invalid
    content.
-   **FIX**: SuperFences: Fix excessive time and memory use with many overlapping `hl_lines` ranges.
-   **FIX**: SuperFences: Fix quadratic processing time with many fences in one document and with long fences followed
    by an invalid header.
-   **FIX**: SuperFences: A quoted option now ends at its closing quote. Headers with invalid content between options
    (e.g. `title="a", linenums="1"`) were sometimes accepted and are now always treated as invalid.
-   **FIX**: SuperFences: Limit the starting line number in `linenums` to 999999999 as very large numbers, which are
    repeated on every line, could greatly inflate the output.
-   **FIX**: Highlight: When using `line_spans` or `line_anchors`, code blocks with an ID longer than 256 characters now
    use the code block number in the IDs of lines instead of repeating the long ID on every line.
-   **FIX**: Snippets: Always enforce `url_max_size` on the content that is actually downloaded, even if the server
    reports a wrong `Content-Length`.
-   **FIX**: Arithmatex: Fix quadratic (or worse) processing time for a large number of unclosed inline math openers
    by finding the closer with a linear time scan instead of the regular expression. Output is unchanged.

## 13.1.2

-   **FIX**: MagicLink: Fix issue were new URL parser can consume Python Markdown placeholders unexpectedly (#3062).

## 13.1.1

-   **FIX**: PathConverter, B64: Treat links with a scheme but no network location, such as `magnet:?xt=...`,
    `sms:+123`, or `xmpp:user@example.org`, as URLs instead of relative paths.
-   **FIX**: StripHTML: Match HTML tag and attribute names case insensitively so that attributes such as `ONCLICK` are
    stripped just like `onclick`.
-   **FIX**: StripHTML: Improve scanning time caused by unclosed comments, `script`, or `style` tags and long runs of
    whitespace. Output is unchanged.
-   **FIX**: B64 and PathConverter: Match HTML tag and attribute names case insensitively (`<IMG SRC="...">`), and
    do not treat a tag that merely starts with `script` or `style` (`<scripty>`) as a `script` or `style` tag.
-   **FIX**: Keys: Fix quoted keys dropping escaped backslashes that come before another escape.
-   **FIX**: Keys: Fix a `+` inside a quoted key being treated as a key separator instead of content.
-   **FIX**: B64: Improve scanning time caused by unclosed `script`, `style`, or comment tags and long runs of
    whitespace. Unclosed `script`, `style`, and comment tags are now treated as running to the end of the content, as
    browsers do, so images after them are no longer converted.
-   **FIX**: PathConverter: Improve scanning time caused by unclosed `script`, `style`, or comment tags and long runs of
    whitespace. Unclosed `script`, `style`, and comment tags are now treated as running to the end of the content, as
    browsers do, so links after them are no longer converted.
-   **FIX**: PathConverter: Fix `src` (and `href`) on `script` and `style` tags not being converted when the tag is
    listed in `tags`. Only the content of these tags is now skipped.
-   **FIX**: PathConverter and B64: Do not convert text that merely looks like a `src` or `href` attribute inside the
    value of another attribute.
-   **FIX**: BetterEm: Fix quadratic processing time in emphasis handling for many unclosed openers which the rule of 3
    keeps an ambiguous closer from pairing with, such as `*a **b` repeated.

## 13.1

-   **NEW**: Snippets: Respect the `Retry-After` header when a URL responds with a 429. The server's requested delay is
    used instead of our backoff, and the snippet fails right away if it is longer than the longest we would wait
    ourselves (`backoff_factor` times `max_retries`).
-   **NEW**: Snippets: Split snippet processing into steps that an extension can override (`parse_snippet_target`,
    `select_snippet_lines`, and `process_snippet_lines`) to add notation or change included content, and add
    `get_syntax_mask` to find which lines are snippet notation so they can be left alone. (#3040)
-   **FIX**: Fix an issue where only our test environment required Python Markdown 3.10.3. Installs must require this.
-   **FIX**: Snippets: Fix quadratic time complexity when parsing very long runs of `;` or `-` in content, and very long
    snippet paths with line ranges.
-   **FIX**: Quotes, Details (legacy), Tabbed (legacy), FancyLists, Blocks, and Snippets: Gracefully stop short of the
    recursion limit when content is nested too deeply, instead of raising a `RecursionError`. This includes content
    nested inside of a document structure that is already deep, such as a quote or tab inside of many nested lists.
    Content past the limit is no longer specially processed (Snippets skips includes past the limit, as it does for
    cyclic includes).

## 13.0

-   **BREAK**: Arithmatex: Generic mode is now the default mode as the old MathJax script approach has not been
    supported in MathJax for a long time now. We still provide script approach and have updated configuration to get it
    properly working in recent MathJax versions.
-   **BREAK**: Arithmatex: Non-generic mode now escapes content in script to prevent closing `</script>` from causing
    unintended behavior. Guidance on configuration for non-generic mode has been updated in the documentation.
-   **NEW**: Require at least Python Markdown 3.10.3 for performance improvements.
-   **NEW**: Drop Python 3.10 and require Python >= 3.11.5 as possessive quantifiers are broken on lower versions.
-   **NEW**: MagicLink: Bare `http://`, `https://`, and `www.` links now follow GFM's extended autolink rules for what
    is considered the end of a link (trailing punctuation, entities, unbalanced `)` and `]`) and what a link can follow.
    Links no longer start after arbitrary punctuation (quotes are still allowed), and `http://host` style links with a
    short host are allowed.
-   **FIX**: Critic: Fix quadratic (and cubic for substitutions) time complexity when parsing a large number of unclosed
    CriticMarkup openers by replacing the regular expression with a linear time scanner.
-   **FIX**: PathConverter, B64: Handle elements with unquoted attributes.
-   **FIX**: Arithmatex: Fix `generic` mode output when `tex_inline_wrap` or `tex_block_wrap` contain braces.
-   **FIX**: InlineHilite: Fix regression related to unmatched opening and closing.
-   **FIX**: FancyLists: Keep `i` and `I` in alphabetical lists after a blank line.
-   **FIX**: BracketSpan: Fix unwanted colon attributes with `{: ...}` syntax.
-   **FIX**: Snippets: Fix escaped section markers starting or ending a section before its start.
-   **FIX**: StripHTML: Fix crash when `strip_comments` is disabled.
-   **FIX**: Quotes: Fix callouts in indented blockquotes.
-   **FIX**: Details, Admonitions, SaneHeaders: Improve performance of header patterns.
-   **FIX**: Blocks.HTML: Improve performance of HTML patterns.
-   **FIX**: MagicLink: Fix URLs with balanced parentheses or brackets losing their closing character.
-   **FIX**: MagicLink: Improve performance of link and email patterns by removing excessive backtracking.
-   **FIX**: ProgressBar: Fix crash on malformed `100` percent values like `[=100,0%]`.
-   **FIX**: BracketSpan: Fix text being dropped or misplaced when an unpaired `[` precedes a span that is returned from
    the cache, e.g. `[[]{#a}[b[]{#c}`.
-   **FIX**: BetterEm, Tilde, Caret, Mark: Apply the CommonMark "rule of 3" so an ambiguous closing delimiter can skip
    an incompatible opener and pair with an earlier one, e.g. `__[A](u){target="_blank"}__: x`.
-   **FIX**: BetterEm, Tilde, Caret, Mark: Better handling of Python Markdown placeholders when when evaluating
    CommonMark punctuation rules.
-   **FIX**: Blocks.Caption: Fix crash when a numbered caption is nested inside a figure not created by the caption
    block.
-   **FIX**: BetterEm, Tilde, Caret, Mark: Fix text being dropped when a stray delimiter that cannot open or close
    appears between delimiter pairs parsed together, e.g. `***l* * **e**`.
-   **FIX**: BetterEm, Tilde, Caret, Mark: Fix text being dropped or misplaced when unused delimiters inside a
    parsed span were reprocessed against delimiter pairs found later in the same text.
-   **FIX**: Tilde, Caret: Fix a crash when a subscript or superscript with no space allowed starts inside emphasis,
    e.g. `*a ~b~*` with `delete` disabled.
-   **FIX**: BetterEm, Tilde, Caret, Mark: Unusable delimiters dropped by another delimiter's region no longer leave
    stale space tracking that can reject valid pairs later.
-   **FIX**: Blocks.Caption: Fix crash when a numbered caption is nested inside a figure not created by the caption
    block.

## 12.3

-   **NEW**: BetterEm: Expose a way to disable CommonMark punctuation rules in BetterEm if desired via a new
   `punctuation` option.

## 12.2

-   **NEW**: Add official support for Python 3.15.
-   **NEW**: Tilde, Caret: For backwards compatibility, disable CommonMark punctuation rules by default. If subscript or
    superscript is disabled in the respective extension, CommonMark rules will be honored again. A new `punctuation`
    rule has been added to force CommonMark rules. When done, people will need to be aware of punctuation when subscript
    or superscript is enabled and escape any that violates CommonMark rules.
-   **NEW**: Highlight: Highlight now allows in the `auto_title_map` specifying the title as a simple string or a
    dictionary containing the title and the title mode: either `text` or `html`, with `text` being the default. This
    allows a title to be specified and treated as HTML when the mode is `html`.
-   **NEW**: SuperFences: Add new `title_mode` option for Pygments fenced blocks that allows a user to specify a title
    to be treated as HTML via `title_mode="html"`.

## 12.1

-   **NEW**: SuperFences: Add optional `reset` function that can be specified for custom fences.
-   **FIX**: Tilde, Caret: Fix performance for long invalid delimiters.

## 12.0.1

-   **FIX**: BetterEm: fix a case with new logic.

## 12.0

-   **BREAK**: BetterEm: Complete rewrite. There may be some subtle differences between legacy behavior and new
    CommonMark behavior.

    -   `*` and `_` emphasis are handled at the same time to provide more natural nesting.
    -   More performant.
    -   CommonMark compliant.

-   **BREAK**: Tilde, Caret, Mark: Rewritten and now built upon the latest BetterEm logic.

    -   When used with BetterEm, Tilde, Caret, and Mark will be added to the same delimiter processor under the hood and
        will be parsed at the same time as emphasis, allowing for better nesting logic.
    -   More performant. Performance issues reported by (@lexdotdev).
    -   Tilde, Caret, Mark: Allow deletion, insertions, and marking mid-word by default. Set `smart_delete`,
        `smart_insert`, or `smart_mark`, respectively, to enable previous behavior, which prevented mid-word deletion.
    -   Tilde, Caret: Add new option `no_space` to control whether the Pandoc style requirement of "no unescaped
        spaces" is enabled for subscript and superscript, respectively. `no_space` is enabled by default.

-   **NEW**: Details, Blocks.Details, Blocks.Admonitions: Allow and handle headers specially in titles.
-   **NEW**: Quotes: Allow and handle headers specially in callout titles.
-   **NEW**: BracketSpan: New extension that allows for the creation of spans using a Pandoc style bracket notation.
-   **NEW**: Arithmatex: Remove deprecated `inline_mathjax_preview_format`, `inline_mathjax_format`, and
    `inline_generic_format`. Use `arithmatex_inline_format` instead.
-   **NEW**: Arithmatex: Remove deprecated `fence_mathjax_preview_format`, `fence_mathjax_format`, and
    `fence_generic_format`. Use `arithmatex_fenced_format` instead.
-   **NEW**: Emoji: Remove undocumented and deprecated "old style" custom emoji index logic.
-   **NEW**: Slugs: Remove deprecated `uslugify`, `uslugify_encoded`, `uslugify_cased`, `uslugify_cased_encoded`, `gfm`,
    and `gfm_encoded`. Use the documented `slugify` method with appropriate arguments instead.

## 11.0.2

-   **FIX**: InlineHilite: Improve performance of inline code matching.
-   **FIX**: Keys: Fix regex pattern inefficiencies.
-   **FIX**: Blocks.HTML: Fix backtracking in HTML extension.

## 11.0.1

-   **FIX**: BetterEm: Fix regex pattern inefficiencies.
-   **FIX**: Tilde: Fix regex pattern inefficiencies.
-   **FIX**: Caret: Fix regex pattern inefficiencies.
-   **FIX**: MagicLink: Fix regex pattern inefficiencies.

## 11.0

-   **BREAK**: B64: Restricts relative links to `base_path` by default. Can be disabled by setting new `restrict_path`
    option to `False`. The new `root_path` can be specified if paths are desired to be restricted to a different
    location separate  `base_path` which is also used as a relative base for image paths.
-   **NEW**: Drop Python 3.9 support.
-   **FIX**: Tabbed: Fix issue where an empty title would cause an exception.

## 10.21.3

-   **FIX**: Snippets: Fix regression that allows a snippet to be loaded outside of the base path using directory
    traversal when `restrict_base_path` is enabled (the default). Found by @gistrec.

## 10.21.2

-   **FIX**: Highlight: Latest Pygments versions cannot handle a "filename" for code block titles of `None`.

## 10.21

-   **NEW**: Caption: Add support for specifying not only IDs but classes and arbitrary attributes. Initial work by
    @joapuiib.
-   **FIX**: MagicLink: Fix a matching pattern for Bitbucket repo.

## 10.20.1

-   **FIX**: Quotes: Ensure the first class for callouts (the alert type) is always rendered lowercase.

## 10.20

-   **NEW**: Quotes: New blockquotes extension added that uses a more modern approach when compared to Python Markdown's
    default. Quotes specifically will not group consecutive blockquotes together in the same lazy fashion that the
    default Python Markdown does which follows a more modern trend to how parsers these days handle block quotes.

    In addition, Quotes also provides an optional feature to enable specifying callouts/alerts in the style used by
    GitHub and Obsidian.

## 10.19.1

-   **FIX**: Arithmatex: Fix issue where block `$$` math used inline within a paragraph could result in nested math
    parsing.

## 10.19

-   **NEW**: Emoji: Update Twemoji to use Unicode 16.
-   **NEW**: Critic: Roll back `view` mode deprecation as some still like to use it, though further enhancements to this
    mode are not planned.

## 10.18

-   **NEW**: Critic: `view` mode has been deprecated. To avoid warnings or future issues, explicitly set `mode` to
    either `accept` or `reject`. In the future, the new default will be `accept` and the `view` mode will be removed
    entirely.
-   **FIX**: Block Admonition: `important` should have always been available as a default.

## 10.17.2

-   **FIX**: Blocks: Blocks extensions will now better handle nesting of indented style Admonitions, Details, and Tabbed
    and other non-conflicting blocks.

## 10.17.1

-   **FIX**: Fix an issue where Highlight can override another extension in the "registered" list in Python Markdown.

## 10.17

-   **NEW**: Allow specifying static IDs in caption block headers via `#id` syntax.

## 10.16.1

-   **FIX**: Inefficient regular expression pattern for figure caption numbers.

## 10.16

-   **NEW**: Add early support for Python 3.14.
-   **NEW**: Drop support for Python 3.8.
-   **NEW**: Snippets: Added `max_retries` and `backoff_retries` options to configure new retry logic for HTTP 429
    errors (Too Many Requests client error).
-   **NEW**: Caption: Prefix templates are now preserved exactly as specified allowing the insertion of HTML tags if
    desired.
-   **FIX**: Caption: Fix issue where manual numbers in auto were not respected appropriately.

## 10.15

-   **NEW**: SuperFences: Add `relaxed_headers` option which can tolerate bad content in the fenced code header. When
    enabled, code blocks with bad content in the header will likely still convert into code blocks, often respecting
    the specified language.
-   **NEW**: Add type hints to the Blocks interface and a few additional files.
-   **FIX**: Blocks: Fix some corner cases of nested blocks with lists.
-   **FIX**: Tab and Tabbed: Fix a case where tabs could fail if `combine_header_slug` was enabled and there was no
    header.

## 10.14.3

-   **FIX**: Blocks: An empty, raw block type should not cause an error.

## 10.14.2

-   **FIX**: Blocks: Fix some corner cases with `md_in_html`.

## 10.14.1

-   **FIX**: MagicLink: Ensure that repo names that start with `.` are handled correctly.
-   **FIX**: FancyLists: Fix case were lists could be falsely created when a line started with `.` or `)`.

## 10.14

-   **NEW**: Blocks.HTML: Add new `custom` option to specify tags and the assumed handling for them when automatic mode
    is assumed. This can also be used to override the handling for recognized tags with automatic handling.
-   **FIX**: Fix tests to pass with Pygments 2.19+.

## 10.13

-   **NEW**: Snippets: Allow multiple line numbers or line number blocks separated by `,`.
-   **NEW**: Snippets: Allow using a negative index for number start indexes and end indexes. Negative indexes are
    converted to positive indexes based on the number of lines in the snippet.
-   **FIX**: Snippets: Properly capture empty newline at end of file.
-   **FIX**: Snippets: Fix issue where when non sections of files are included, section labels are not stripped.
-   **FIX**: BetterEm: Fixes for complex cases.
-   **FIX**: Blocks: More consistent handling of empty newlines in block processor extensions.

## 10.12

-   **NEW**: Blocks: Blocks extensions no longer considered in beta.
-   **NEW**: Details: Details is marked as "legacy" in documentation in favor of the new `pymdownx.blocks.details` approach.
-   **NEW**: Tabbed: Tabbed is marked as "legacy" in documentation in favor of the new `pymdownx.blocks.tab` approach.
-   **NEW**: Caption: Add new "blocks" style extension called Caption which helps with specifying figures with captions.
-   **NEW**: Emoji: Add a new `strict` option that will raise an exception if an emoji is used whose name has changed,
    removed, or never existed.
-   **FIX**: Emoji: Emoji links should be generated such that they point to the new CDN version.

## 10.11.2

-   **FIX**: SuperFences: Fix a regression where certain patterns could cause a hang.

## 10.11.1

-   **Fix**: SuperFences: Fix regression where an omitted language in conjunction with options in the fenced header
    can cause a fence to not be parsed.

## 10.11

-   **NEW**: SuperFences: Allow fenced code to be parsed in the form ` ```lang {.class #id} `.

## 10.10.2

-   **FIX**: BetterEm: Add better support for `*em, **em,strong***` and `_em, __em,strong___` cases.
-   **FIX**: Caret: Add better support for `*sup, **sup,ins***`.
-   **FIX**: Tilde: Add better support for `*sub, **sub,del***`.

## 10.10.1

-   **FIX**: FancyLists: Remove a mistaken semicolon from injected classes.

## 10.10

-   **NEW**: FancyLists: Add new FancyLists extension.
-   **NEW**: MagicLink: Change social links to support `x` instead of `twitter`. `twitter` is still recognized but is
    now deprecated and will be removed at a future time.
-   **NEW**: Emoji: Update Twemoji data to the latest.
-   **FIX**: PathConverter: Fixes for latest changes in Python regarding `urlunparse`.

## 10.9

-   **NEW**: Officially support Python 3.13.
-   **FIX**: Snippets: Better handling of cases where URL snippet requests contain no header length.

## 10.8.1

-   **FIX**: Snippets: Fix snippet line range with a start of line 1.

## 10.8

-   **NEW**: Require Python Markdown 3.6+.
-   **FIX**: Fix some test cases.
-   **FIX**: Fix warnings due to recent changes in Python Markdown.

## 10.7.1

-   **FIX**: SmartSymbols: Ensure symbols are properly translated in table of content tokens.

## 10.7

-   **NEW**: Emoji: Update Twemoji and Gemoji data to latest.
-   **NEW**: Emoji: Due to recent Gemoji update, non-standard emoji are no longer indexed. So emoji such as `:octocat:`
    are no longer resolved.
-   **NEW**: Highlight: Added new option `default_lang` which will cause code blocks with no language specifier to be
    highlighted with the specified default language instead of plain text. This affects indented code blocks and code
    blocks defined with SuperFences.
-   **NEW**: InlineHilite: `style_plain_text` can be specified with a language string (in addition to its previous
    boolean requirement) to treat inline code blocks with no explicit language specifier with a specific default
    language.

## 10.6

-   **NEW**: MagicLink: Allow configuring custom repository providers based off the existing providers.

## 10.5

-   **NEW**: Blocks: Admonitions and Details now allow configuring custom block classes and default titles.
-   **FIX**: Keys: Ensure that Keys does not parse base64 encoded URLs.

## 10.4

-   **NEW**: Snippets: Allow PathLike objects for `base_path` to better support interactions with MkDocs.
-   **FIX**: Block Admonitions: Empty titles should be respected.
-   **FIX**: Block Details: Empty summary should be respected.

## 10.3.1

-   **FIX**: SuperFences: Fix an issue where braces were not handled properly in attributes.

## 10.3

-   **NEW**: Officially support Python 3.12.
-   **NEW**: Drop Python 3.7 support.

## 10.2.1

-   **FIX**: Tabbed: Fix regression.

## 10.2

-   **NEW**: Highlight: Add new `stripnl` option to configure Pygments' default handling of stripping leading
    and trailing new lines from code blocks. Mainly affects fenced code blocks.
-   **FIX**: SuperFences: Fix issue where when SuperFences attempts to test if a placeholder is its own, it can throw
    an exception.

## 10.1

-   **NEW**: Add new `combine_header_slug` option in legacy Tabbed extension and new Block Tab extension that will
    prefix a content tab's slug with the parent header's slug. This allows for content tab slugs that are scoped to the
    header they are under.

## 10.0.1

-   **FIX**: Regression related to snippets nested deeply under specified base path.

## 10.0

-   **Break**: Snippets: snippets will restrict snippets to ensure they are under the `base_path` preventing snippets
    relative to the `base_path` but not explicitly under it. `restrict_base_path` can be set to `False` for legacy
    behavior.

## 9.11

-   **NEW**: Emoji: Update to new CDN and use Twemoji 14.1.2.
-   **NEW**: Snippets: Ignore nested snippet section syntax when including a section.

## 9.10

-   **NEW**: Blocks: Add new experimental general purpose blocks that provide a framework for creating fenced block
    containers for specialized parsing. A number of extensions utilizing general purpose blocks are included and are
    meant to be an alternative to (and maybe one day replace): Admonitions, Details, Definition Lists, and Tabbed. Also
    adds a new HTML plugin for quick wrapping of content with arbitrary HTML elements.
-   **NEW**: Highlight: When enabling line spans and/or line anchors, if a code block has an ID associated with it, line
    ids will be generated using that code ID instead of the code block count.
-   **NEW**: Snippets: Expand section syntax to allow section names with `-` and `_`.
-   **NEW**: Snippets: When `check_paths` is enabled, and a specified section is not found, raise an error.
-   **NEW**: Snippets: Add new experimental feature `dedent_sections` that will de-indent (remove any common leading
    whitespace from every line in text) from that block of text.
-   **NEW**: MagicLink: Update GitLab links to match recent changes and to be more correct.
-   **NEW**: MagicLink: Relax required hash length when performing link shortening.

## 9.9.3

-   **FIX**: Highlight: Remove extraneous new lines from end of indented code blocks when using
    `#!py use_pygments = False`.

## 9.9.2

-   **FIX**: Snippets syntax can break in XML comments as XML comments do not allow `--`. Relax Snippets syntax such
    that `-8<-` (single `-`) are allowed.

## 9.9.1

-   **FIX**: Use a different CDN for Twemoji icons as MaxCDN is no longer available.

## 9.9

-   **ENHANCE**: BetterEm: Further improvements to strong/emphasis handling:
    -   Ensure that one or more consecutive `*` or `_` surrounded by whitespace are not considered as a token.
-   **ENHANCE**: Caret: Apply recent BetterEm improvements to Caret:
    -   Fix case where `^^` nested between `^` would be handled in an unexpected way.
    -   Ensure that one or more consecutive `^` surrounded by whitespace are not considered as a token.
-   **ENHANCE**: Tilde: Apply recent BetterEm improvements to Tilde:
    -   Fix case where `~~` nested between `~` would be handled in an unexpected way.
    -   Ensure that one or more consecutive `~` surrounded by whitespace are not considered a token.
-   **ENHANCE**: Mark: Apply recent BetterEm improvements to Mark:
    -   Ensure that one or more consecutive `=` surrounded by whitespace are not considered a token.

## 9.8

-   **NEW**: Formally declare support for Python 3.11.
-   **FIX**: BetterEm: Fix case where `**` nested between `*` would be handled in an unexpected way.

## 9.7

-   **NEW**: Tabbed: Add new syntax to allow forcing a specific tab to be select by default.
-   **NEW**: Snippets: Add new option to pass arbitrary HTTP headers.
-   **NEW**: Snippets: Allow specifying sections in a snippet and including just the specified section.

## 9.6

-   **NEW**: Highlight: Allow greater granularity of specifying where language guessing takes place via `guess_lang`
    option (e.g. `block` vs `inline`).
-   **NEW**: Tabbed: Add options for generating tab IDs from tab titles.
-   **NEW**: Snippets: Add support for specifying specific lines for Snippets.
-   **NEW**: Snippets: Commenting out files in block format no longer requires a space directly after `;`.
-   **NEW**: Snippets: A new sane way to escape snippets is now available.

## 9.5

-   **NEW**: InlineHilite: Custom inline code block formatters can now be forced to raise an exception by raising a
    `InlineHiliteException`.
-   **NEW**: Snippets: Add new options to handle importing snippets from URL.
-   **NEW**: Snippets: Snippets will only swallow missing file errors (unless `check_paths` is enabled), all other
    errors will be propagated up.
-   **NEW**: Snippets: When a file or URL is missing, raise `SnippetMissingError` instead of `IOError`.
-   **FIX**: Snippets: Small issues related to recursive inclusion of snippets.

## 9.4

-   **NEW**: Highlight: Changes in order to support Pygments 2.12+. If using Pygments and a version less than 2.12 is
    installed, Highlight will raise an exception.

## 9.3

-   **NEW**: B64: Allow SVG to be encoded and inlined.
-   **NEW**: PathConverter: Add option to use `file://` prefix on absolute paths.
-   **FIX**: Highlight: Ensure that `extend_pygments_lang` is not case sensitive regarding language names.

## 9.2

-   **NEW**: Drop Python 3.6 support and formally add Python 3.10 support.
-   **NEW**: Highlight: Add `pygments_lang_option` to enable attaching language classes to Pygments code blocks.
-   **NEW**: SuperFences: Custom fence validators and formatters can now be forced to raise an exception by raising a
    `SuperFencesException`.
-   **NEW**: Keys: Add `power` and `fingerprint` keys.
-   **FIX**: SuperFences: Fix case where custom fence in a blockquote was not gracefully handled.
-   **FIX**: Arithmatex: fix issue where if you limit the inline or block syntax to specific input types, access to
    certain matched groups could cause an error.

## 9.1

-   **NEW**: Highlight: If `linenums` is enabled globally via the `highlight` extension, and a code block specifies a
    line number of zero (e.g. SuperFences), disable line numbers for that code block.
-   **FIX**: Snippets: Add missing documentation for `auto_append` feature that was added in 8.2.
-   **FIX**: Highlight: When `attr_list` is enabled, attributes were not properly added to Pygments code blocks in the
    `table` format. (#1505)

## 9.0

Please see [Migration Notes](./releases/9.0.md) for details on upgrading to 9.0.

-   **NEW**: Arithmatex: Wrap MathJax "script" format (non-preview) with a container element just like all other
    Arithmatex output formats.
-   **NEW**: Arithmatex: MathJax (non-generic) form's container element now has the `arithmatex` class added just like
    everywhere else.
-   **NEW**: Arithmatex: Add options to override HTML element container type of inline and block math.
-   **NEW**: Arithmatex: Add new formatter functions intended to replace old math fenced/inline block formatters. New
    formatter functions are configurable. All others are marked as deprecated and will be removed at some future date.
-   **NEW**: Emoji: Upgraded Twitter emoji database to support latest emoji. It is a known issue that Twitter has
    `:man_in_santa_hat:` and `:mx_claus:` backwards -- same for `:mrs_claus:` and `:woman_in_santa_hat:`. That is on
    Twitter's side, not ours.
-   **NEW**: Highlight: Add support for the Pygments option `linespans`.
-   **NEW**: Highlight: Add support for Pygments option `lineanchors`.
-   **NEW**: Highlight: Add support for Pygments option `anchorlinenos`.
-   **NEW**: Highlight: Remove `legacy_no_wrap_code` option.
-   **NEW**: Add support for generating title headers pulled from the Pygments lexer for code blocks. Feature can be
    enabled via the new `auto_title` option. If a specific name is not preferred, these names can be overridden via
    a user defined mapping called `auto_title_map`.
-   **NEW**: SuperFences: Allow setting a title, or overriding an auto title via the new `title` option in a fenced code
    header.
-   **NEW**: SuperFences: Allow adding ID and arbitrary `data-` attributes on Pygments code blocks. The latter requires
    the `attr_list` extension to be enabled.
-   **NEW**: SuperFences: Removed old deprecated option `highlight_code` which no longer did anything.
-   **NEW**: SuperFences: Remove legacy code meant to help with transitioning to new custom fence function format.
-   **NEW**: Tabbed: New alternate style that allows for a scrollable tabs if they overflow. Feature is experimental,
    see docs for more information.
-   **NEW**: Slugs: Add new configurable `slugify` function that aims to replace all other slugify methods. Deprecate
    `uslugify`, `uslugify_encoded`, `uslugify_case`, `uslugify_case_encoded`, `gfm`, and `gfm_encoded`. `slugify` takes
    parameters returning a function that performs the desired slug handling. `slugify` adds new options `case="fold"`
    for case folding and `normalize='<normalize format here>'` (uses `NFC` by default).
-   **FIX**: BetterEm: Fix some complex cases related to "smart" logic. (#1413)
-   **FIX**: EscapeAll: Fix issue where an escaped HTML entity may end up with incorrect slug and incorrect table of
    content entry.
-   **FIX**: Highlight: Fix issue that occurs when showing only nth line numbers and using `pymdownx-inline`. Lines not
    showing a line number would not render with the proper leading space.

## 8.2

-   **NEW**: Snippets: now accepts a list of base paths which will be resolved in the order they are specified.
    Compatibility is present with legacy behavior, and a single string path will still be accepted.
-   **NEW**: Snippets: allow for specifying certain snippets to auto-append to every file. Useful for appending
    abbreviations, reference links, etc.
-   **NEW**: Snippets: a snippet base path can be a full path to a file. When a base path is a full path to a file, only
    that file will be included from the specified folder. This allows for targeting a one off file outside of the normal
    snippet paths(s).
-   **NEW**: MagicLink: add GitHub Discussions support to MagicLink. Can now use `?<num>` to link discussions. Full
    discussion links will also be shortened if shortening is enabled. (#1187)
-   **NEW**: MagicLink: add new `normalize_issue_symbols` option to make issues, pull request, and discussion links all
    render with `#` instead of `#`, `!`, and `?` respectively. Input syntax is still the same. Great if you want a
    GitHub style look where all issue types are just rendered with `#`.
-   **FIX**: MagicLink: documentation will not render links with special icons added via CSS so as not to confuse users
    that may think that is part of MagicLink. While possible with CSS, MagicLink provides no CSS automatically.
-   **FIX**: Tabbed &amp; Details: Fix corner case with lists. (#1225)
-   **FIX**: Fix issue with unescaping logic in code blocks.

## 8.1.1

-   **FIX**: Ensure content immediately before Details content or Tabbed content gets preserved.
-   **FIX**: StripHTML: Fix some corner cases related to stripping comments.

## 8.1

-   **NEW**: Drop support for Python 3.5.
-   **NEW**: Officially support Python 3.9.
-   **NEW**: Tabbed titles can now have simple Markdown in them which can be parsed and rendered (like emoji, bold,
    etc.).
-   **FIX**: Avoid parsing script tags in PathConverter and B64 extensions.

## 8.0.1

-   **FIX**: Fix issue with `pymdownx-inline` an Pygments 2.7+.

## 8.0

Please see [Migration Notes](./releases/8.0.md) for details on upgrading to 8.0.

-   **NEW**: Added SaneHeaders extension.
-   **NEW**: SuperFences \& InlineHilite: gracefully handle failing custom formatters and/or validators. Users should
    add their own debug code to their formatter/validator if they suspect it isn't working.
-   **NEW**: SuperFences: if a custom fence validator fails, try the next custom fence until all are exhausted.
-   **NEW**: SuperFences: no longer allow custom options in the form `key=` (no value). Only keys with values or keys
    with no value and no `=` are accepted. Keys with no value will now assume the value to be the key name.
-   **NEW**: SuperFences: if `attr_list` extension is enabled, fenced code that use brace attribute list style headers
    (` ```{lang #id .class attr=value}`) will attach arbitrary attributes that are included in the header to the code
    element.
-   **NEW**: SuperFences: when Pygments is disabled, options (such as `linenums`) included in fenced code headers no
    longer do anything. If `attr_list` is enabled, and the brace header is used, such options will be treated as HTML
    attributes. JavaScript highlighter options should be defined in the brace header form with `attr_list` enabled in
    order to generate appropriate, compatible HTML with the chosen JavaScript highlighter.
-   **NEW**: SuperFences: backwards incompatible changes where made to custom fence API. See
    [Migration Notes](./releases/8.0.md) for instructions on how to migrate to the new API. Some temporary support
    for most of the old format is in place, but is deprecated.
-   **NEW**: SuperFences: has removed legacy code tab feature. Associated `legacy_tab_classes` option has been removed.
    Please use the Tabbed extension to create general purpose tabs for code blocks or other content.
-   **NEW**: Highlight: add new option `language_prefix` which controls the prefix applied to language classes when
    Pygments is not being used.
-   **NEW**: Highlight: A new option called `code_attr_on_pre` was added to the Highlight extension and controls whether
    language classes, and any ids, attributes, and classes that are defined in fenced code attribute list style headers,
    are attached to the code element or pre element. This has effect when using Pygments.
-   **NEW**: Highlight: option `linenums` now defaults to `None` and accepts `None`, `True`, or `False`. `None` is
    disabled by default, but can be enabled per code block. `True` enables line numbers globally. `False` disables
    globally and cannot be enabled manually per code block.
-   **NEW**: ExtraRawHTML: remove extension.
-   **FIX**: Fix issues with complex emphasis combinations in BetterEm.
-   **FIX**: Details: fix corner cases related to extension and lists.
-   **FIX**: Tabbed: fix corner cases related to extension and lists.
-   **FIX**: EscapeAll: Handle HTML entities special.
-   **FIX**: SuperFences: Fix parameter unpacking bug.

## 7.1

-   **NEW**: SuperFences will now allow number ranges in `hl_lines` option. (#878)
-   **NEW**: Emoji extension now requires custom emoji indexes to take an `options` and `md` argument. The old
    non-argument format is deprecated and still accepted, but support for indexes with no arguments will be removed at a
    future time.
-   **NEW**: Highlight now allows the specifying of a custom line number class when not using Pygments.
-   **FIX**: Better Arithmatex patterns. Fix issue #888 which caused a hang due to a regular expression typo. Also
    ensure `#!tex $$..$$` and `#!tex begin{}...end{}` patterns properly don't match if the tail markers are escaped.

## 7.0

Please see [Migration Notes](./releases/7.0.md) for details on upgrading to 7.0.

-   **NEW**: MagicLink will now shorten user name and repository links when link shortening is enabled.
-   **NEW**: Added MagicLink options `social_url_shortener` and `shortener_user_exclude` were added.
-   **NEW**: UML examples are now demonstrated with Mermaid in documentation.
-   **NEW**: SuperFences, if using the attribute list format (` ``` {.lang .additional_class, linenums="1"} `) allows
    adding additional classes. IDs can be added as well, though Pygments generated code blocks do not have a mechanism
    to actually insert IDs. The first provided class will always be treated as the language class.
-   **NEW**: Custom SuperFences' formatters should now also include the keyword parameters`classes` and `id_value` to
    allow injecting classes and IDs via the now supported attribute list format. If a code block defines no additional
    IDs and classes, the old form will be used. Formatters should include `**kwargs` at the end to future proof them
    from future changes.
-   **NEW**: Deprecate the SuperFences `highight_code` option. As SuperFences syntax has language classes built right
    in, disabling the `highlight_code` option makes little sense. While `highlight_code` is still accepted, it currently
    does nothing and will be removed at some future time.
-   **NEW**: If a custom fence (SuperFences) or inline (InlineHilite) is given the name of `*`, it will override the
    default fence logic.
-   **NEW**: SuperFences and InlineHilite no longer sync settings from CodeHilite.
-   **NEW**: Add new Tabbed extension for general purpose tabbed content in Markdown.
-   **NEW**: Deprecate old SuperFences tabbed content feature. This will be removed in 8.0.
-   **NEW**: SuperFences' tabbed content classes have changed from `supferfences-tabs` and `superfences-content` to
    `tabbed-set` and `tabbed-content` respectively. Old style classes can be enabled with the `legacy_tab_classes`
    option in SuperFences. This new option will be retired with SuperFences tabbed content feature in 8.0.
-   **NEW**: Upgrade to Twemoji 12.1.5.
-   **NEW**: New key codes and key code changes in Keys extension:
      -   Added `super`, `left-super`, and `right-super` key codes as an alternative to `meta`. Aliases `lsuper` and
          `rsuper` were also added.
      -   Added the `alt-graph` key code with `altgr` alias.
      -   Added the following new aliases: `lwindows` and `rwindows` for consistency.
      -   Added new codes `left-meta` and `right-meta` for consistency with other modifiers. Aliases `lmeta` and `rmeta`
          were also added.
      -   Added `left-option`, `right-option`, `left-command`, `right-command`, `left-meta`, and `right-meta` codes for
          consistency across similar modifier keys. Additional aliases were added as well: `loption`, `roption`, `lopt`,
          `ropt`, `left-opt`, `right-opt`, `lcommand`, `rcommand`, `lcmd`, `rcmd`, `left-cmd`, `right-cmd`, `lmeta`, and
          `rmeta`.
      -   `alt` no longer uses `menu`, `lmenu`, and `rmenu` as key aliases. `context-menu` now uses the alias `menu`.
          `context-menu` will display with `Menu` now.
-   **FIX**: Numerous deprecation warnings associated with the recent release of Python Markdown 3.2.
-   **FIX**: Ensure ExtraRawHTML raises a deprecation warning.

## 6.3

-   **NEW**: `pymdownx.extrarawhtml` is now deprecated in favor of Python Markdown's `md_in_html` extension found in the
    3.2 release.
-   **NEW**: When using Pygments 2.4+, code under `pre` elements will also be wrapped in `code` blocks:
    `#!html <pre><code></code></pre>`. `legacy_no_wrap_code` option has been provided as a temporary way to get the old
    behavior during the transition period, the option will be removed in the future.
-   **NEW**: Remove deprecated `version` and `version_info`.
-   **FIX**: Allow single word hostnames in MagicLink auto-link.

## 6.2.1

-   **FIX**: Fix issue in PathConverter where Windows path conversion from relative to absolute doesn't always work in
    all browsers.

## 6.2

-   **NEW**: Upgrade Twemoji to use 12.1.3.
-   **NEW**: Downgrade and lock EmojiOne version 2.2.7. 2.2.7 is the last truly free version of EmojiOne. This is the
    safest version that users should use. EmojiOne will not be updated anymore as they are now JoyPixels and have a
    license that is not that permissible. We've reverted support for any version greater than 2.2.7 to ensure we don't
    accidentally cause a user to improperly use JoyPixels' assets.
-   **NEW**: Drop specialized `to_awesome` generator for EmojiOne.
-   **FIX**: MagicLink: match the auto-link pattern in the current Markdown package.
-   **FIX**: Fix fenced math escape issue when using MathJax script output format.

## 6.1

-   **NEW**: Upgrade Twemoji to 12.1.2 using the latest JoyPixels' (formally EmojiOne) short name index in
    @JoyPixels/emoji-toolkit 5.0.4.
-   **NEW**: Upgrade EmojiOne to 4.5.0 to the last release in the 4+ series. EmojiOne was rebranded as JoyPixels, but
    while the index is licensed under MIT, the image assets are no longer as permissible as they once were. The Emoji
    extension will only reference the last release under the older more permissible license (4.5.0). The option to use
    the CDN with EmojiOne 2.7 is still available as well which used an even more permissible license.
-   **NEW**: Upgrade Gemoji to 3.0.1.
-   **NEW**: `version` and `version_info` are now accessible via the more standard form `__version__` and
    `_version_info__`. The old format, while available, is now deprecated.
-   **FIX**: Fix GitHub emoji CDN links to use their latest.
-   **FIX**: Fix issue where entities in the form `&#35;` would trigger MagicLink's shorthand for issues.
-   **FIX**: Don't install tests when installing package.
-   **FIX**: Fix for BetterEm case `**Strong*em,strong***`.
-   **FIX**: Fixes for non-word character boundary cases in BetterEm, Caret, Mark, and Tilde extensions.

## 6.0

Please see [Migration Notes](./releases/6.0.md) for details on upgrading to 6.0.0.

-   **NEW**: Allow custom inline highlight code blocks. (!380)
-   **NEW**: SuperFences now has one custom format convention which now also accepts the markdown class object to allow
    access to meta.
-   **NEW**: SuperFences no longer adds `flow` and `sequence` as default custom fences. Users will need to configure
    them themselves.
-   **NEW**: Add new SuperFences formatters in Arithmatex that are compatible with SuperFences' custom fence feature and
    InlineHilite's custom inline feature. (!380)
-   **NEW**: Requires Python Markdown 3.0.1 and utilizes the new priority registry when adding extensions and uses the
    new inline processor API instead of the old methodology.
-   **NEW**: Better aliases for Twemoji specific emoji.
-   **NEW**: Upgrade support for EmojiOne to 4.0.0 and Twemoji to 11.2.0.
-   **FIX**: Fixes to SuperFences behavior of "preserve tabs" vs "normal" operations.
-   **FIX**: Fixes to PathConverter's output. (#392)
-   **FIX**: Remove unnecessary path code in B64.
-   **FIX**: Fix issues with double escaping entities in code blocks after Python Markdown 3.0 update.

## 5.0

-   **NEW**: Add validator to custom fences so custom options can be used. (!350)
-   **NEW**: Add global `linenums_special` option to Highlight extension. Can be overridden per fence in SuperFences.
    (!360)
-   **NEW**: Add `linenums_style` option to set line number output to Pygments `table` or `inline` format.  Also provide
    a custom `pymdownx-inline` format for more sane inline output in regards to copy and paste. See Highlight
    documentation for more info. (!360)
-   **NEW**: Remove deprecated Github and PlainHTML extension. Remove deprecated Arithmatex option `insert_as_script`
    and deprecated MagicLink option `base_repo_url`.
-   **FIX**: Add workaround in Highlight extension for line number alignment issues in Pygments with certain `step`
    values. (!360)

## 4.12

-   **NEW**: Add option to fail if specified snippet isn't found. (#335)
-   **FIX**: Windows issue with `preserve_tabs` option in SuperFences. (#328)

## 4.11

-   **NEW**: Allow Arithmatex's "smart dollar" logic to be turned off via setting the option `smart_dollar` to `False`.
    (#297)
-   **NEW**: Add support for tabbed groups in SuperFences.

## 4.10.2

-   **FIX**: Failure with code highlight when guessing is enabled, but a bad language name is provided.

## 4.10.1

-   **FIX**: Update Twemoji to 2.6.0 and EmojiOne 3.1.3.

## 4.10

-   **NEW**: SuperFences now adds experimental support for preserving tabs in fenced code blocks. (#276)

## 4.9.2

-   **FIX**: Issues with task lists that span multiple lines. (#267)
-   **FIX**: Require latest Python Markdown.

## 4.9.1

-   **FIX**: Output issue when no user and/or repository is specified.

## 4.9

-   **NEW**: Add option to make task lists editable. (!249)
-   **FIX**: Remove internal references to deprecated options.

## 4.8

-   **NEW**: Set progress bar class level increments via `progress_increment` instead of using the hard coded value of
    `20`.
-   **FIX**: Compatibility changes for next Markdown release.

## 4.7

-   **NEW**: Bring back generic output for Arithmatex. Now under the `generic` option. (#185)
-   **FIX**: StripHTML should allow space before close of opening tag.
-   **FIX**: MagicLink should not auto-link inside a link. (#151)

## 4.6

-   **NEW**: Arithmatex now *just* uses the script wrapper output as it is the most reliable output, and now previews
    can be achieved by providing a span with class `MathJax_Preview` that gets auto hidden when the math is rendered.
    `insert_as_script`, `tex_inline_wrap`, and `tex_block_wrap` have all been deprecated as they are now entirely
    unnecessary. A new option has been added called `preview` that controls whether the script output generates a
    preview or not when the rendered math output is loading. Users no longer need to configure `tex2jax.js` in there
    MathJax configuration anymore. (#171)
-   **NEW**: PlainHTML has been renamed to StripHTML. `strip_attributes` is now a list instead of a string with a
    default of `[]`. `pymdownx.plainhtml` is still available with the old convention for backwards compatibility, but
    will be removed for version 5.0. (!176)
-   **FIX**: PlainHTML has better script and style content avoidance to keep from stripping HTML tags and attributes
    from style and script content. (!174)
-   **FIX**: PlainHTML can strip attributes that are not quoted. (!174)

## 4.5.1

-   **FIX**: If an invalid provider is given, default to `github`. If no `user` or `repo` is specified, do not convert
    links that depend on those default values. (#169)

## 4.5

-   **NEW**: Add GitLab style compare link shorthand and link shortening. (#160)
-   **NEW**: Deprecate GitHub extension. It is now recommended to just include the extensions you want to create a
    GitHub feel instead of relying on a an extension to package something close-ish. (#159)

## 4.4

-   **NEW**: Add social media mentions -- Twitter only right now. (#156)
-   **FIX**: Use correct regular expression for GitLab and Bitbucket.

## 4.3

-   **NEW**: Shorthand format for referencing non-default provider commits, issues, pulls, and mentions. (!147)
-   **NEW**: Shorthand format for mentioning a repo via `@user/repo`. (!149)
-   **NEW**: Add repository provider specific classes. (!149)
-   **NEW**: Make repository labels configurable. (!149)
-   **FIX**: Adjust pattern boundaries auto-links.

## 4.2

-   **NEW**: MagicLink can now auto-link a GitHub like shorthand for repository references. (!139)
-   **NEW**: MagicLink now renders pull request links with a slightly different output from issues. (!139)
-   **NEW**: Deprecate `base_repo_url` in MagicLink in favor of the new `provider`, `user`, and `repo`. (!139)
-   **NEW**: MagicLink now adds classes to repository links. (!139)
-   **NEW**: MagicLink now adds title to repository links. (!139)
-   **NEW**: MagicLink no longer styles repository commit hashes as code. (!143)
-   **FIX**: MagicLink repository link outputs now better reflect default user and repository context. (!143)
-   **FIX**: PlainHTML should not strip tags that are part of JavaScript code. (!140)

## 4.1

-   **NEW**: Details can now have multiple classes defined.

## 4.0

-   **NEW**: Details extension will now derive a title from the class if only a class is provided. (#107)
-   **NEW**: Remove deprecated legacy emoji generator format.
-   **NEW**: Remove deprecated `use_codehilite_settings`.
-   **NEW**: Remove deprecated `spoilers` extension redirect.
-   **NEW**: Update emoji databases: EmojiOne (3.1.2) and Twemoji to .(2.5.0)

## 3.5

-   **NEW**: Add new slugs to preserve case. (!103)
-   **NEW**: Add new GFM specific slug (both percent encoded and normal) that only lowercases ASCII chars just like GFM
    does. (#101)
-   **FIX**: PathConverter should not try and convert obscured email address (with HTML entities). (#100)
-   **FIX**: Don't normalize Unicode in slugs with `NFKD`, use `NFC` instead. (#98)
-   **FIX**: Don't let EscapeAll escape CriticMarkup placeholders.  EscapeAll will no longer escape `STX` and `ETX`;
    they will just pass through. (#95)
-   **FIX**: Replace CriticMarkup placeholders after replacing raw HTML placeholders. (#95)

## 3.4

-   **NEW**: Renamed Spoilers to Details
-   **NEW**: No longer attach the `spoilers` class to `details` tags.
-   **NEW**: Provide better example of UML script in documents.

## 3.3

-   **NEW**: Added support for pull request link shortening in MagicLink. (!88)
-   **NEW**: Added new Spoilers extension. (#85)

## 3.2.1

-   **FIX**: Cannot set Highlight's CSS class.

## 3.2

-   **NEW**: Add support for Twemoji 2.3.5.
-   **NEW**: Update to EmojiOne 3.0.2.
-   **NEW**: Emoji generators now also take `category` which is also no included in all indexes.
-   **FIX**: Excessive new lines at end of code blocks.

## 3.1

-   **NEW**: Highlight extension now runs normal indented code blocks through highlighter.
-   **FIX**: When Pygments is disabled, `linenums` class was attached to code blocks even if `linenums` was disabled and
    not enabled via fence headers.

## 3.0

-   **NEW**: Added Keys extension.
-   **NEW**: Generalized custom fences (#60). `flow` and `sequence` fence are now just custom fences and can be disabled
    simply by overwriting the `custom_fences` setting.
-   **NEW**: Remove deprecated `no_nl2br` in GitHub extension. (#24)
-   **NEW**: Remove deprecated HeaderAnchor extension. (#24)
-   **NEW**: Remove deprecated PyMdown extension. (#24)
-   **NEW**: Remove deprecated GitHubEmoji extension. (#24)
-   **NEW**: Remove deprecated `nested` option in SuperFences. (#24)
-   **NEW**: Wrapper extensions (such as GitHub and Extra) can now allow setting the included sub extensions settings
    (#61). Workaround settings that directly set specific extensions settings has been removed.
-   **NEW**: Deprecated `use_codehilite_settings` in SuperFences and InlineHilite and now does nothing.  The settings
    will be removed in the future.  If `pymdownx.highlight` is used, it's settings will be used instead of CodeHilite.
    Eventually, the both SuperFences and InlineHilite will require `pymdownx.highlight` to be used and will have
    CodeHilite support stripped.
-   **FIX**: Fix MathJax CDN references and usage in documentation.  MathJax CDN is shutting down and must now use
    Cloudflare CDN. (#63)

## 2.0

-   **NEW**: SuperFences and InlineHilite can be configured via the new Highlight extension.
-   **NEW**: InlineHilite now has all highlighting features pushed to the Highlight extension.  This removes all the
    CodeHilite code that used to be in it and instead relocates it to Highlight.
-   **NEW**: Deprecate the nesting option in SuperFences.  Nesting is default and the only acceptable behavior moving
    forward.  The ability to turn off nesting will be removed in 3.0.

## 1.8

-   **NEW**: MagicLink special repository link shortener for GitHub, GitLab, and Bitbucket. (#49)
-   **FIX**: GitHub asterisk emphasis should never have had smart enabled for it. (#50)
-   **FIX**: MagicLink fix for compatibility with wrapped symbols like `~`, `*` etc. which are commonly used.
-   **FIX**: MagicLink encodes emails like Python Markdown does for consistency.
-   **FIX**: MagicLink doesn't allow Unicode for email and does allow Unicode in a URL. (#53)
-   **FIX**: InlineHilite now returns a proper `etree` element so that the `attr_list` extension and function properly
    with it. (#48)
-   **FIX**: InlineHilite will no longer break if Pygments is not installed (478b410a2199d55f3e70b452516511d3810c61a5).

## 1.7

-   **NEW**: Arithmatex now supports `\(...\)`, `\[...\]`, and `\begin{}...\end{}`.
-   **NEW**: Arithmatex has an option to embed the math code in MathJax script tags.
-   **FIX**: Unfortunately the wrap option is now run through an HTML escaper and HTML tags can no longer be fed in this
    way.  Arithmatex also now wraps "wrapped" content with spans to containerize content and keep one equation from
    bleeding into the next.
-   **FIX**: Better handling of escaped Arithmatex inline tokens.
-   **FIX**: Better handling of escaped InlineHilite tokens.
-   **FIX**: Update InlineHilite and SuperFences so that the language option can accept things like `c#` and `.net` etc.
-   **FIX**: Snippets now removes carriage returns from imported files to prevent breakage.

## 1.6.1

-   **FIX**: Don't install tools or tests folder when installing from Pypi.

## 1.6

-   **NEW**: EscapeAll has the option to perform more like Pandoc in that you can enable escaped newlines to be
    `hardbreaks`, and escaped spaces to be `nbsp`.
-   **NEW**: Rework poorly thought out snippets format to require quoting file names with single line format.  Add a
    block format.  Allow commenting out lines temporarily.  And allow a way to escape them by placing a space after
    them.
-   **FIX**: Fix documentation issues.

## 1.5

-   **NEW**: New EscapeAll extension.
-   **NEW**: New Snippets extension for including external files into a Markdown file.
-   **NEW**: Arithmatex now has configurable output wrapper.
-   **NEW**: PathConverter no longer verifies existence of path to allow it more flexible usage.
-   **NEW**: PathConverter now only converts relative paths when converting to a relative or absolute location.
-   **NEW**: Improved support for path identification for PathConverter and B64.
-   **FIX**: Fixed issue where Arithmatex was un-escaping `$` within math region.
-   **FIX**: Fixed issue where plugins would append globally changing the escape list opposed to just in the in the
    Markdown instance.
-   **FIX**: Fixed logic issue where the `mark`, `caret`, and `tilde` extension weren't quite modeling `betterem` inline
    behavior.
-   **FIX**: Critics shouldn't allow escaping critic marks as it is not in the spec.

## 1.4

-   **NEW**: HeaderAnchor extension is now deprecated.  It will be removed in a future version.
-   **NEW**: HeaderAnchor is no longer included in the `pymdownx.github` extension.
-   **NEW**: Slugify functions are moved to `pymdownx.slug` in preparation of HeaderAnchor removal.
-   **FIX**: GitHubEmoji is not "pending" deprecation, but is actually deprecated.

## 1.3

-   **NEW**: New Emoji extension that aims to replace GitHubEmoji.  By default it is configured for EmojiOne and Gemoji
    (GitHub's emoji).
-   **NEW**: GitHubEmoji is deprecated. Please use the Emoji extension instead.
-   **NEW**: PyMdown extension is deprecated.  PyMdown extension was just a wrapper, please configure the desired
    individual extension(s) instead of relying on PyMdown.
-   **NEW**: `github` extension now turns off `nl2br` by default in order properly emulate recent changes in GFM.
    `no_nl2br` option is deprecated and will be removed in the future as it no longer reflects GFM behavior.

## 1.2

-   **NEW**: Add option to output task lists in a more customizable way.

## 1.1

-   **NEW**: Add pypi 3.5 info in setup
-   **NEW**: Add option to MagicLink extension to allow the stripping of link protocols (`http://` etc.).
-   **NEW**: Add option to `github` extension to disable the use of `nl2br` to reflect recent changes to GitHub Flavored
    Markdown.  Currently the default is the legacy (uses `nl2br`), but a warning will be displayed.  In the future, the
    option will be defaulted to not use `nl2br`.

## 1.0.1

-   **FIX**: Ordinal number 11th, 12th, and 13th

## 1.0.0

-   **NEW**: Initial release.
