# Regression after 0.152.2 - PNG to WebPEncode failed: OUT_OF_MEMORY

Source: https://github.com/gohugoio/hugo/issues/14309 (opened 2025-12-27T14:56:38Z). Everything below is copied verbatim from the thread, up to 2025-12-30T13:23:06Z (exclusive).

## Issue body

<!-- Please answer these questions before submitting your issue. Thanks! -->

### What version of Hugo are you using (`hugo version`)?

<pre>
$ hugo version
hugo v0.153.3+extended+withdeploy darwin/arm64 BuildDate=2025-12-26T15:33:04Z VendorInfo=Homebrew
</pre>

### Does this issue reproduce with the latest release?
Yes

### Does the issue happen on 0.152.2?
No

# Description
Using the attached png file which is around ~10mb to convert to WebP causes the following issue:
```
WebPEncode failed: 1 (OUT_OF_MEMORY: Out of memory allocating objects)
```

This problem does not occur on `0.152.2` from the GitHub release therefore is a **regression**. 

<img width="4001" height="2847" alt="Image" src="https://github.com/user-attachments/assets/68371dd5-f89f-4fbb-b4e0-50b332e8d113" />

## Comment 1 — 2025-12-27T15:08:02Z — https://github.com/gohugoio/hugo/issues/14309#issuecomment-3694032587

>Using the attached png file which is around ~10mb to convert to WebP causes the following issue:

You need to resize that image outside of Hugo, and there's many good reason why it's not a great idea to have very large image originals in Hugo.

## Comment 2 — 2025-12-27T15:15:12Z — https://github.com/gohugoio/hugo/issues/14309#issuecomment-3694036949

This seems unusual as I can imagine photographers and there like having many large image files and processing them through hugo for deployment wanting to keep originals for when new image formats arise and someone for example switches out webp to avif etc.

Would an environment variable work as a compromise for those users?

## Comment 3 — 2025-12-30T12:44:23Z — https://github.com/gohugoio/hugo/issues/14309#issuecomment-3699245684

@HeyMeco I had a similar issue a few ways ago and switched back to PNG since I need the full resolution, but it might be possible to load the PNG, use resize on it and feed a smaller version into the WEBP encoder...
I was under the impression this relates to the size in pixel, so maybe its possible to reduce them first.

## Comment 4 — 2025-12-30T12:53:15Z — https://github.com/gohugoio/hugo/issues/14309#issuecomment-3699272603

@cmahnke I had made a toggle for the feature but between changing out versions 0.152.2, dev etc. it for some reason started to just work with the same source files even with the public folder deleted. If it happens again I'll open up a PR for the toggle env variable

## Comment 5 — 2025-12-30T13:23:04Z — https://github.com/gohugoio/hugo/issues/14309#issuecomment-3699344539

>Would an environment variable work as a compromise for those users?

I'll reopen this. Sorry for being a little fast closing this.

>This seems unusual as I can imagine photographers and there like having many large image files and processing them through hugo for deployment wanting to keep originals for when new image formats arise and someone for example switches out webp to avif etc.

I'm a photographer, too, and I have a Sony A7r IV which produces massive 9504 x 6336 pixel which I would never dream about putting into the Hugo workflow. Storage is only one consideration, but I cannot think of a use case for having that resolution on the web. So I export from LigthRoom to some sensible size.

 

>use resize on it and feed a smaller version into the WEBP encoder...

Yes, that should work.

I'll keep this open and consider adding a "memory limit" options to Hugo.
