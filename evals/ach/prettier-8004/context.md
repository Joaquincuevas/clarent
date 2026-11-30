# Markdown inserts unexpected newline in lists

Source: https://github.com/prettier/prettier/issues/8004 (opened 2020-04-09T23:25:42Z). Everything below is copied verbatim from the thread, up to 2024-09-07T08:05:36Z (exclusive).

## Issue body

If I insert a newline between two top-level list elements, a newline is also inserted between the first top-level element and its children elements (unexpectedly, to my eye).

```
- Top level item 1
  - Nested item 1
  - Nested item 2
  
- Top level item 2
```

becomes

```
- Top level item 1

  - Nested item 1  // (spurious newline inserted above ^)
  - Nested item 2
  
- Top level item 2
```

I insert the newline between "Nested item 2" and "Top level item 2" intentionally, to keep the the top level items visually distinct, but the effect is slightly ruined by prettier's addition of a newline between "Top level item 1" and "Nested item 1".

That extra insertion doesn't make sense to me, and appears to be a bug.

Playground link is here: [https://prettier.io/playground/#...](https://prettier.io/playground/#N4Igxg9gdgLgprEAuEBiABAUQB4Ac5jwAmAOlGQLToAqEu6ANnAG5wPoCW8AtugIxl06KgDk4AZ2Kce-QcPRjJcItLi8ATJRp1GLNqo1kyGAKpQ4eAsSNQqtek1bsua2VCGiJUl7z7oAFACu5paEyujmAO4MHOboAIa4+PEATuIJAEYQrOgAegCUcp5KKj7omu7oWva6TgblIAA0IHQwHNDiyKCpKRCRAAqpCJ0o8QyR8QCenc0ZKfFgANZwMADKuAuxAObIMCmBcM0AFjDcDADqRy7iG2Bwq8NcHMxck8jg4jMgseJwKTD9eZbbjxZAAMzGv2aACtxNgAELzJYrVbxbhwAAysTg4MhhxAsOwq22TAAioEIPBcQwoSANmk-u8QSlFkQ+lAmnSUrEYOcOEQYEdkAAOAAMzVwvV+53muHekokf1YnIAjhT4IC6CMQPFxBRzMplJyUnA1RwTYD4sDQUgITT8b9uBxdvsHSS4OTKTjbXjmjB4hk+QKhUh1H75hwYlAtgBhCDcEHvCQAVk5gV+1ADIzttOYBwAklAiAg1mBubgYABBIurGCTJjU34AXybQA)

## Comment 1 — 2020-04-21T15:22:08Z — https://github.com/prettier/prettier/issues/8004#issuecomment-617248371

When this is fixed, do you think files will format back to the correct format? I've disabled prettier on markdown files for now but I really miss it.

## Comment 2 — 2020-05-06T10:59:21Z — https://github.com/prettier/prettier/issues/8004#issuecomment-624581252

Came here to report the same bug, but I also found a variation that might be related.

Regarding the bug in this issue, note that this happens to all such lists but not the last one!
[Playground](https://prettier.io/playground/#N4Igxg9gdgLgprEAuEBaABAS3QG0wazl0wGcYAdKddDAd0xgAtLqMSBXAIxZq3gFsSlShmx5CxMjzoNmVXh27zRAoVBFZiEvFOXp6TaekVGGcQZRAAaEBAAOMTNBLJQAQwBOHiLQAKnhBcUNxxaNwBPFxtODzcwQhgAZTs4zCgAc2QYD3Y4G0YYfhwAdUYzEhSwOETAhkwANwZw5HASKJA0kjgPGF9Y9P43ZAAzEK6bACsSAA8AIVj4uCS3fjgAGTS4EbG8kCnpxLT0nDgARXYIeG2ccZAUjy6PFsGPfAATHyhrO480mGLMG8mMgABwABhsdm8XWKsTsLShcEe9S2NgAjhd4H17EEQG4SKgoHA4G8Sd8PHAMZgKX03AMhkhRjddl1+JgsjkWUcTudLltGTsbDA3JwAUDGMgAExC2KYPAZADCEH4gxaSIArN92F0ACoioJM271XIASSgpNgiTAvwcAEFzYkYOETtcugBfN1AA)

If there are **two** line breaks between the top-level lists, the second one will get an asterisk instead of a dash `-`. If more than 2, happens to every other list!
[Playground](https://prettier.io/playground/#N4Igxg9gdgLgprEAuEBaABAS3QG0wazl0wGcYAdKddDAd0xgAtLqMSBXAIxZq3gFsSlYVAzY8hYmR50GzKrw7cFYgUKgixxSXmkr09JjPRLjDOIJGUtEoror7D81ia5m1IkABoQEAA4wmNAkyKAAhgBOERC0AAqRCCEoYTi0YQCeIT6cEWFghDAAyn55mFAA5sgwEexwPoww-DgA6ozmJCVgcIWJDJgAbgzpyOAkWSBlJHARMLG55fxhyABmKVM+AFYkAB4AQrn5cEVh-HAAMmVwK2t1IFvbhWXlOHAAiuwQ8Nc46yAlEVMIiNFhF8AATGJQbx-CJlGDNTBgpjIAAcAAYfH5olNmrk-CMsXBAf0rj4AI4feBzfxJEBhEioKBwOBglnQiJwCmYDlzMILJZIVY-W5TfiYKo1EVPF7vT5XQU3HwwMKcBFIxjIABMStymDwFQAwhB+IsRkSAKzQ9hTAAqKqSQt+-VqAEkoKzYIUwLCAgBBd2FGDpF7fKYAXzDQA)

## Comment 3 — 2020-06-17T06:40:50Z — https://github.com/prettier/prettier/issues/8004#issuecomment-645183377

@eins78 Nice find, I can reproduce the variation. Thanks for sharing, I can at least work around the issue for now.

Quick testing shows it is fixed in  #8140, I think?

[Playground](https://deploy-preview-8140--prettier.netlify.app/playground/#N4Igxg9gdgLgprEAuEBiABAGQJYGca4A6UxAtOgCoQAO6ANnAG5x3rbwC26AjMeuuQBycfHAAmbTjz4D0w0RPZwuAJhllKNekxaTl6NVHIURMYoRjkc+EABoQNGNmi5koAIYAnTxADuABS8EVxR3Ol93AE9XewAjT3cwAGs4GABlakTsKABzZBhPAFc4e2VY8TFxTHdcwvccuAAxCE8OdxgnXOQQd0KYCDsQAAsYDjoAdSGlXEywODTg9mxGdkjusFwYkGzcOE8YfwSctuQAMzDd+wArXAAPACEE5NS09w44HCg4M4uSkBvbmlsjkGABFQoQeA-OiXECZTy7TzdNqeJJiPxQQbUTzZGDjbBiGBDZAADgADPZsRBduMEtRutiRHtmIMAI4Q+CHGghHq4UhfcTiQaeODs7Aiw71E5Ic4wv67DjYfJFeXAsEc74y372GDuWL4wnEpAqHUJbB0YEAYQgHGlIBEAFZBoVdhQ9SFZbDGMUAJJQSqwNJgHHUGAAQX9aRgkQY0N2AF940A)

## Comment 4 — 2020-07-19T21:35:33Z — https://github.com/prettier/prettier/issues/8004#issuecomment-660713410

@nonissue In your playground, there's a change in behavior depending on whether there's trailing whitespace on Line 6 (line after - Nested Item 2)

## Comment 5 — 2020-07-29T10:16:27Z — https://github.com/prettier/prettier/issues/8004#issuecomment-665576153

> Quick testing shows it is fixed in #8140, I think?

@bbycroft is correct, it is only fixed in the case when trailing whitespace is left in the otherwise empty line. I guess the spaces are "keeping the blocks together", but my editor like many others would just strip that whitespace on saving.

[your playground with trailing spaces removed](https://deploy-preview-8140--prettier.netlify.app/playground/#N4Igxg9gdgLgprEAuEBiABAGQJYGca4A6UxAtOgCoQAO6ANnAG5x3rbwC26AjMeuuQBycfHAAmbTjz4D0w0RPZwuAJmJlKNekxaTl6NVHIURMdTHI58IADQgaMbNFzJQAQwBOHiAHcACp4ILihudD5uAJ4udgBGHm5gANZwMADK1AnYUADmyDAeAK5wdsox4mLimG45BW7ZcABiEB4cbjCOOcggbgUwELYgABYwHHQA6oNKuBlgcKlB7NiM7BFdYLjRIFm4cB4wfvHZrcgAZqE7dgBWuAAeAELxSSmpbhxwOFBwp+fFINc3qSy2QYAEUChB4N86BcQBkPDsPF1Wh5EmJfFABtQPFkYGNsGIYINkAAOAAMdixEB2Y3i1C6WJEu2YAwAjuD4AcaMFurhSJ9xOIBh44GzsMKDnVjkgztDfjsONg8oU5UDQeyvtKfnYYG4YniCUSkCptfFsHQgQBhCAcKUgEQAVgGBR2FF1wRlMMYRQAklAKrBUmBsdQYABBP2pGARBhQnYAXzjQA)

## Comment 6 — 2021-01-30T02:40:33Z — https://github.com/prettier/prettier/issues/8004#issuecomment-770142492

We usually have to disable Prettier for markdown files because of this issue. For example, if trying to use a numbered list that each have a code command to run, will cause the numbers to show up as only `1.` instead of sequentially increasing [Prettier Playground](https://deploy-preview-8140--prettier.netlify.app/playground/#N4Igxg9gdgLgprEAuEBiVACAynGBXABwB0oSBGAOgwEkoBnGAQwBtmMATOAhTqMASzh0SAAzEAjRnQAWJKAQC2GfvSatRYkuSpYmAJxgYY0uBjpw9ANwsaRkmXMVn9MWyAA0ICARj9odZFBGPT0IAHcABWCEAJQWMMYATwDPcT1GMABrXCwCDJUAc2QYPTw4TzgFcTh2TnYAGUYoArxGArgAMQg9BUYYX2bkEEY8GAgPEGkYBWYAdWl+eDo8sDgcekX+S0XEobA6FJAVcwMI9ILe5AAzFnNPACs6AA8AIXSsnMYFOHqVOGvbuUQI8nlhCsw4ABFPAQeAA5h3EB5PQnIa9PSZdjhKATAh6FQwWb8djGZAADgADJ48RBzLN0gQhnihBZrBMAI4w+BnbyxYZ0AC0UDgNRqEz0cE5-AlZzalyQNwRQPMCn4xVKyvBUK5-wVgM8THERJJ0mQACYDel+MxCgBhCAKeUgIQAVgmeHMABVGOJYorEZYyrReDAsGB8T4AIJQdi6RIQ+HmAC+SaAA).

Supposedly there is a workaround where you can use the `<!-- prettier-ignore -->` comment, but it doesn't work in the example I posted above. It does work for @eins78 example though.

## Comment 7 — 2021-02-03T02:24:38Z — https://github.com/prettier/prettier/issues/8004#issuecomment-772162256

I was frustrated by this, but realised that it's consistent behaviour. [Have a look at this Playground!](https://deploy-preview-8140--prettier.netlify.app/playground/#N4Igxg9gdgLgprEAuEBiVACAKgdwhgGQEsBnGEgHSioAk4AnODAQ0YxjwwBtTyA6bAAsmjZiWjtBpDNKKwGAB0bwAJixIYSAVzCCZGmIOYxJTAGZF6ZDFWhMjBzkXgBbEgKzCMcFwpgBPbjkmQ2MMMwguLggcDWcfDAAhdgYXOWM4Ay8ea2YoFSo5FSIwDKywwyYoOAAPEzt9FjAYLWYowOZNOEh8jDs+KioAWgwASVcMAEEqDAwRgGUtACN4lynpqFmF5dWpxOGxif3qKBHxhI2tjEWVicnLueudu+PBqHRsTmIyEgB+N4A8ptKpotPQzMwwHAADSSaTRCAAaw0PERIU4OX4GBoMTgADcGLCQT4-IEeNUWGZ4PQbFBtLcLskiiUypIwvTVhp7ixepNki5mGiMFoFCwMEt6EiEH0zGYMApWMwAOb0ZgKPRUHDOKTArydEhyJVcJiY2EClRMEUymSuLk8tTJPJqSqWUEMtwDE6LeiSrT5Q3eXwBILVOJZJgkfywZg1a2VEgRiD0cjWhWqlVqwQaLWGORBH6ezyybOCQJKOAwGBEBgyOkMFPEoNk4KU6k2i6FryicSbXbJFQQTJQADkJkYUKIBLZJhgohgLgQJmkS26zC0CZtw-D3DES9chV1Jt4ZrgeQDoRnXhJwfJTGYVJrzgwA6Ho9rxVK8DFEqlJwgsvlRUM3VT03jOO4ZkeG5dnuSDtndPYwMOBJjiuaCjgeeC+1Q2kiw0FdIAXDQXCTJgICWPEiAgdcMBwYRNmYFRiigJUeQgSoaW+PcfAERI4GiHBYWqHAQ0yKg1QUU8aQiGklnYvROSme0klA05kLWTCngQ2DNig55GSQ841hwrCMLgrTsMMiYAGFzPQhJrM0+y1msnCqA+AB1Ut-hOTwRFPHs4Q0IwFEkukgjRLhAmkC98xTHooT8Vp2gwHoYGYPMXC0LgqwUY1CltM1BXPLxcw0Tpu2gZglmNZSegNMhpTkaly3SqsJCWQIAAVlCrBhPQAJWMYQaVCTYcHoZwAyynKiDyiNDWNIZdkxEhYSfPBsudbpBCgFkUpXDASMYKh6t4Rd2Hwdd7FPZilQ0VUOLZYEIAUIZjQJLg4vbNxYTgPglT4JA3nQTAuKmKyLgOIykhBj5wdeNSYY2cCULhsHeAwWyTlRjToaON43hAaEQFe9q6WQUBWElHAutYBASGQEA2hwZh-EZkmJUhNEYHmBUwENZBZy0GEQB8FcmLgFQCDyJVWiVOAADEkwFStBZQNcYAgYmQEEecuC8+ISH5uB5gZqbKICJmwBIDmQDkBNkx65UBWQCEuATEmACsSBqRJVTAHn5mYBdiGqN22k9kAfZqeZFrgABFLR2LgCOPdFtNHaZgV6ERAccCgHWlGajyiBUQxkAADgABhJpQIATDzVQUJny0dgkdYAR2T+AetexmNZIIZqilqWdcYbvLDgZ2lVdpB3ajhM0iF+gRZJg0WONJOU7TqP0qWUvy8EZAACYSdnDLySVayIBcOexZIABWHXrqwaqB4X0W8RF0Z8kXeYwCTT8JMfI8wAjGl3nAAAvlAoAA)

## Comment 8 — 2021-03-12T00:07:54Z — https://github.com/prettier/prettier/issues/8004#issuecomment-797139878

As added clarification. I tested with 4 space indentation (MkDocs enforces it for lists), and noted that with another level of nesting that the white-space must align up to the current parent level to not cause a new line.

For the next child (nested) layer, 2 spaces (from the parent indentation position) is required to remove it's new line insertion, despite using 4 spaces for indentation.

So the logic isn't adapting this white-space to the configured indentation width either AFAIK, additionally this happens:

```markdown
- A
    - B
        - C
      - D
        - E
```

I pulled `D` back two spaces, curious if it will correct the indentation to align with the other two, but results in:

```markdown
-   A
    -   B
        -   C
        -   D
            -   E
```

Which may reveal some more insights into how it's parsing the content. The additional white space between the `-` and the value following it is due to inserting the `<indentation width> - 1` (also undesirable).

---

**EDIT:** I looked at the AST differences regarding new line insertion. If you add the two space white-space indent on the new line, the only real differences that seem to be affecting it is boolean values of `spread` and `loose` being different. `markdown` parser logic only seems to handle `loose`:

https://github.com/prettier/prettier/blob/1ce6b8dc3d3a21155bd95cb56824fe8e720837b7/src/language-markdown/printer-markdown.js#L782-L817

That file also makes some assumptions with hard-coded `2` tab-width  which probably causes the odd behaviour I describe above.

---

```markdown
- A
    - B
      
      - C
      - D

        - E
```

The above also provides insights on how the `indent` value in the AST differs when the 2nd new line (one above the `E`) is modified (new line prior to `C` has white space padding).

It's still treated the same as a position starting from line 1 (`A`) to line 7 (`E`), but sets `loose` to `true` when the line is blank(which also results in the relative index value in the `indent` array being collapsed down to `1` instead of the same indent level as all other items in the `indent` array in other objects).

There's also a final `"loose": true` appended for that final object which might have something to do with the logic. I think that's related with the `spread: true` in some way that separates the list item.

---

```markdown
- A
    - B
      
      - C
      - D

        - E
F
```

Without the newline as a separator results in:

```markdown
-   A - B

          - C
          - D

            - E

    F
```

`B` gets swallowed into part of `A`, while `C`, `D` and `E` due to the indentation become grouped as `code` block, followed by `F` text. Despite that empty blank line prior to `E`.

Make `F` a list item and it resolves back to how we had before, but inserts a new line for `F` as well:

```markdown
- A
    - B
      - C
      - D

        - E
- F
```

Results in:

```markdown
-   A

    -   B

        -   C
        -   D

            -   E

-   F
```

---

```markdown
- A
    - B
      - C
      - D

      - E
```

Blank line no spaces, outputs as:

```markdown
- A

  - B

    - C
    - D

    - E
```

Two spaces on the blank line before `E` has the same output, 3 or 4 spaces results in:

```markdown
- A
  - B

    - C
    - D

    - E
```

5 and 6 spaces also results in no output change, the next space would be where a `-` would be, so at 7 spaces another line collapses (again a `spread` and `loose` booleans flip, with an added `loose: true`):

```markdown
- A
  - B
    - C
    - D

    - E
```

8 spaces, the `spread` and `loose` property changes/additions thus far revert and this empty line is collapsed:

```markdown
- A
  - B
    - C
    - D
    - E
```

If I change the input indentation from 4 spaces to 2, the trigger values for the same results above are 3, 5, 6 spaces. So when the spaces surpass the `-` for an indentation level, it triggers, and with the final nested level to properly collapse requires one more spac

[... cut by evals/fetch.py ...]

## Comment 9 — 2024-02-18T19:51:10Z — https://github.com/prettier/prettier/issues/8004#issuecomment-1951427887

First and foremost, thank you for maintaining this project!
Any news on this?
Being affected by the same issue. It's quite annoying that the indented lists get an empty line between them and the item of the parent list.
I'm considering disabling formatting with prettier for markdown for this reason.

## Comment 10 — 2024-08-25T06:30:03Z — https://github.com/prettier/prettier/issues/8004#issuecomment-2308675385

Any news on this?
