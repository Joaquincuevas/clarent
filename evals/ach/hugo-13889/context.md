# Regression in infinite recursion prevention of partialCached

Source: https://github.com/gohugoio/hugo/issues/13889 (opened 2025-08-04T22:14:07Z). Everything below is copied verbatim from the thread, up to 2025-08-06T08:28:31Z (exclusive).

## Issue body

### What version of Hugo are you using (`hugo version`)?

<pre>
$ hugo version
hugo v0.148.2-40c3d8233d4b123eff74725e5766fc6272f0a84d+extended windows/amd64 BuildDate=2025-07-27T12:43:24Z VendorInfo=gohugoio
</pre>

### Does this issue reproduce with the latest release?

Yes

### Description

With the recursion prevention in #13631, valid recursive partials now fail. This is a simple repro: https://github.com/n1xx1/repro-hugo-infinite-recursion

If the partialCached here (https://github.com/n1xx1/repro-hugo-infinite-recursion/blob/main/layouts/_shortcodes/include.html#L3) is replaced with partial, it works just fine.

Maybe adding the key to the check if it's a circular call could prevent the issue while keeping the detection.

## Comment 1 — 2025-08-05T08:49:11Z — https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154154424

I think we have had this issue discussed before (tried to search, didn't find it). If I remember correctly, my take on this then was:

* When using `partialCached` with recursive partials, it was incredibly easy to deadlock.
* The "old way" of handling it was to timeout, which wasn't very user friendly when the timeout was set very high.
* The "new way" of handling it may have some false negatives, which I have argued still is a symptom of a template that needs to be adjusted (e.g. by moving the cache out of the recursion).

If we can fix this in an easy way (that's not going back to timeouts), I'm open ears. I had a look at the repro above, and with only 2 content pages it is easy to reason about, but that construct becomes a deadlock trap with more content.

## Comment 2 — 2025-08-05T10:15:16Z — https://github.com/gohugoio/hugo/issues/13889#issuecomment-3154575539

> When using partialCached with recursive partials, it was incredibly easy to deadlock.

I'm looking at the code and I'm really struggling to understand where the deadlocks come from since the template rendering happen without a lock on the cache. The only thing that would deadlock, from what I can tell is when the key is the same.

In the case of different key:

- `IncludeCached` with key `["include", "a"]`
- `cache.GetOrCreate` with key `["include", "a"]`, the key is created and the partial is called (no lock)
- _inside the included page_
- `IncludeCached` with key `["include", "b"]`
- `cache.GetOrCreate` with key `["include", "b"]`, the key is created and the partial is called (no lock)
- _inside the other included page_
- wait channel closed of key `["include", "b"]`
- wait channel closed of key `["include", "a"]`

In the case of same key:

- `IncludeCached` with key `["include", "a"]`
- `cache.GetOrCreate` with key `["include", "a"]`, the key is created and the partial is called (no lock)
- _inside the included page_
- `IncludeCached` with key `["include", "a"]`
- `cache.GetOrCreate` with key `["include", "b"]`, the key already exists, wait on the channel
- deadlock

From your testing @bep, did the deadlock also happen with different cache keys?

## Comment 3 — 2025-08-06T06:34:00Z — https://github.com/gohugoio/hugo/issues/13889#issuecomment-3157579924

> I think we have had this issue discussed before (tried to search, didn't find it)

Maybe this one? https://discourse.gohugo.io/t/circular-call-stack-detected-for-recursive-partialcached-since-0-146-7/54559
