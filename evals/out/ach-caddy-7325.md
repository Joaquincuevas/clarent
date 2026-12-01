# ACH: Caddy #7325: default_sni has no effect for SNI-less TLS clients

**Question:** Why does Caddy v2.10.2 reject a TLS handshake that has no SNI ("no certificate available for '<server IP>'") even though `default_sni` and `fallback_sni` are set in the Caddyfile global options?

## Conclusion

- One hypothesis has fewer inconsistencies than the rest.
- Leader(s): H1 (margin over the next: 15)
- This is a ranking of inconsistencies, **not a probability**.

## Hypothesis ranking (lower inconsistency = better)

| # | Hypothesis | Inconsistency | State | Contradicted by |
|---|-----------|---------------:|--------|-----------------|
| 1 | **H1** The Caddyfile adapter drops `default_sni` and `fallback_sni` when site addresses have no explicit `https://` scheme (regression from df99502 / #5808). The resulting JSON has no `tls_connection_policies`, so at runtime nothing substitutes a default server name. | 0 | alive | — |
| 1 | **H5** Something else, not covered by H1-H4. | 0 | catch-all | — |
| 2 | **H2** The adapted config does contain `default_sni`, but Caddy or CertMagic's runtime certificate selection ignores it when the ClientHello has an empty ServerName, and falls back to the local IP. | 15 | refuted | E5, E7 |
| 3 | **H4** User configuration error. `default_sni` is set in the wrong place, or names a host for which Caddy holds no usable certificate (for example because certificate issuance failed), so the lookup fails even though the option is honoured. | 21 | refuted | E5, E4, E6 |
| 4 | **H3** The failure comes from the client or protocol side. The gnutls ClientHello (ciphers, groups, signature schemes, versions) is incompatible with Caddy's TLS config, and the missing SNI is incidental. | 54 | refuted | E3, E5, E8, E7 |

## Matrix

| Evidence | weight | H1 | H2 | H3 | H4 | H5 |
|-----------|-----:|:-:|:-:|:-:|:-:|:-:|
| **E1** With `default_sni imusic.co` in global options, `gnutls-cli --disable-sni -p 443 imusic.co` fails with TLS alert 80 (Internal error). _(https://github.com/caddyserver/caddy/issues/7325)_ | 9 | C | C | C | C | N |
| **E2** The reporter initially saw no server log entries (debug logging was not enabled). _(https://github.com/caddyserver/caddy/issues/7325)_ | 2 | N | N | N | N | N |
| **E3** With debug on, the server logs a `tls_get_certificate` event with `ServerName: ""` and then "no certificate matching TLS ClientHello" with identifier set to the server's local IP. The stdlib error is "no certificate available for '87.62.82.107'". No default hostname appears in the lookup. _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473601181)_ | 9 | CC | C | II | C | N |
| **E4** The reproduction config puts `default_sni imusic.jp` and `fallback_sni imusic.jp` in the global options block, with a bare `imusic.jp { ... }` site address. The request still failed. _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473601181)_ | 6 | C | N | N | I | N |
| **E5** A minimal Caddyfile (global `default_sni localhost` plus a bare `localhost` site) adapts to JSON with no `tls_connection_policies` and no `default_sni` anywhere. _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473728575)_ | 9 | CC | I | II | I | N |
| **E6** A bisect of the missing `tls_connection_policies` points to commit df9950297793fbe3930cd3151b6f1a3cea893a38 (#5808). _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473806841)_ | 6 | CC | N | N | I | N |
| **E7** A commenter states that replacing `example.com {` with `https://example.com {` in the Caddyfile works around the issue. This is a reported claim; no output is shown. _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473806841)_ | 6 | C | I | I | N | N |
| **E8** The ClientHello logged by Caddy lists TLS 1.3 and 1.2 versions, modern AEAD ciphers and common signature schemes. The handshake reached Caddy's certificate lookup, so the hello was parsed and not rejected earlier. _(https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473601181)_ | 6 | C | C | II | C | N |

## Evidence diagnosticity

| Evidence | Type | Spread | Spread×weight |
|---|---|--:|--:|
| E3 | diagnostic | 2 | 18 |
| E5 | diagnostic | 2 | 18 |
| E8 | diagnostic | 2 | 12 |
| E4 | diagnostic | 1 | 6 |
| E6 | diagnostic | 1 | 6 |
| E7 | diagnostic | 1 | 6 |
| E1 | supports-only | 0 | 0 |
| E2 | non-diagnostic | 0 | 0 |

Evidence that does **not discriminate** under ACH logic: E1, E2. Consistent with several hypotheses ≠ proof of any.

## Sensitivity (what if this evidence is wrong?)

- No single evidence item changes the leader.

## Recommended next test

| Test | Priority | Favors | Against |
|---|--:|---|---|
| **T1** PROPOSED: Run `caddy adapt` on the minimal Caddyfile (global `default_sni localhost`, site `localhost`) and on a copy with `https://localhost`. Compare the two JSON outputs for `tls_connection_policies[].default_sni`. Outcome predicted by H1: absent without the scheme, present with it. | 18.0 | H1 | H2, H4, H3 |
| **T2** PROPOSED: Bypass the adapter. Hand-write JSON with `tls_connection_policies: [{"default_sni": "<host>"}]`, run it with `caddy run`, and connect with `gnutls-cli --disable-sni`. Outcome predicted by H1: the handshake succeeds and serves the <host> certificate. | 18.0 | H1 | H2, H4, H3 |
| **T3** PROPOSED: Check out the parent of df99502 (and then df99502 itself) and run `caddy adapt` on the minimal Caddyfile. Outcome predicted by H1: `default_sni` is present before the commit and missing at it. | 13.5 | H1 | H2, H4 |
| **T4** PROPOSED: Use the `https://`-prefixed Caddyfile and repeat the SNI-less handshake with a second client (`openssl s_client -noservername -connect host:443`) as well as gnutls-cli. Outcome predicted by H1: both clients succeed, which also rules out a gnutls-specific cause. | 9.0 | H1 | H2, H4, H3 |
| **T5** PROPOSED: Use `localhost` with Caddy's internal CA and a manually loaded certificate, so issuance is not a factor. Repeat the SNI-less handshake on a build and config where the adapted JSON contains `default_sni`. Outcome predicted by H1: success. Failure would point to H2 or H4. | 6.0 | H1 | H2, H4, H3 |

## Warnings

- H5 (catch-all) is not refuted: 'something else' cannot be ruled out. Treat the leader as a working hypothesis, not a conclusion.

---
_Generated by Clarent · ACH method (Heuer, CIA). Weights and thresholds are Clarent's parametrization._
