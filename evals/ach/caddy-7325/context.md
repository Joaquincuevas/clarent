# Cannot get `default_sni` to work

Source: https://github.com/caddyserver/caddy/issues/7325 (opened 2025-10-30T10:48:41Z). Everything below is copied verbatim from the thread, up to 2026-02-21T15:43:23Z (exclusive).

## Issue body

## 1. Environment

### 1a. Operating system and version

```
Ubuntu 24.04.3 LTS
x86_64
```

### 1b. Caddy version (run `caddy version` or paste commit SHA)

```
v2.10.2
```

## 2. Description

### 2a. What happens

I am trying to support connections from a [Beckhoff TwinCAT 3 IoT HTTPS/REST](https://infosys.beckhoff.com/english.php?content=../content/1033/tf6760_tc3_iot_https_rest/index.html&id=) client, which seemingly does not send SNI.

My assumption was the following option would do the trick:

```caddy
{
        default_sni imusic.co
}
```

However, the connection does not succeed:

```sh
$ gnutls-cli --disable-sni -p 443 imusic.co
Processed 147 CA certificate(s).
Resolving 'imusic.co:443'...
Connecting to '83.94.121.59:443'...
*** Fatal error: A TLS fatal alert has been received.
*** Received alert [80]: Internal error
```

### 2c. Log output

No log entries are seen on the server.

Below is the output from `nutls-cli --verbose --debug=9999 --disable-sni -p 443 imusic.co`:


```
|<3>| ASSERT: common.c[_gnutls_x509_get_raw_field2]:1536
|<3>| ASSERT: x509.c[gnutls_x509_crt_get_subject_unique_id]:4029
|<3>| ASSERT: x509.c[gnutls_x509_crt_get_issuer_unique_id]:4076
Processed 147 CA certificate(s).
Resolving 'imusic.co:443'...
Connecting to '83.94.121.59:443'...
|<5>| REC[0xb2d290000]: Allocating epoch #0
|<2>| added 6 protocols, 29 ciphersuites, 22 sig algos and 10 groups into priority list
|<5>| REC[0xb2d290000]: Allocating epoch #1
|<4>| HSK[0xb2d290000]: Adv. version: 3.3
|<2>| Keeping ciphersuite 13.02 (GNUTLS_AES_256_GCM_SHA384)
|<2>| Keeping ciphersuite 13.03 (GNUTLS_CHACHA20_POLY1305_SHA256)
|<2>| Keeping ciphersuite 13.01 (GNUTLS_AES_128_GCM_SHA256)
|<2>| Keeping ciphersuite 13.04 (GNUTLS_AES_128_CCM_SHA256)
|<2>| Keeping ciphersuite c0.2c (GNUTLS_ECDHE_ECDSA_AES_256_GCM_SHA384)
|<2>| Keeping ciphersuite cc.a9 (GNUTLS_ECDHE_ECDSA_CHACHA20_POLY1305)
|<2>| Keeping ciphersuite c0.ad (GNUTLS_ECDHE_ECDSA_AES_256_CCM)
|<2>| Keeping ciphersuite c0.0a (GNUTLS_ECDHE_ECDSA_AES_256_CBC_SHA1)
|<2>| Keeping ciphersuite c0.2b (GNUTLS_ECDHE_ECDSA_AES_128_GCM_SHA256)
|<2>| Keeping ciphersuite c0.ac (GNUTLS_ECDHE_ECDSA_AES_128_CCM)
|<2>| Keeping ciphersuite c0.09 (GNUTLS_ECDHE_ECDSA_AES_128_CBC_SHA1)
|<2>| Keeping ciphersuite c0.30 (GNUTLS_ECDHE_RSA_AES_256_GCM_SHA384)
|<2>| Keeping ciphersuite cc.a8 (GNUTLS_ECDHE_RSA_CHACHA20_POLY1305)
|<2>| Keeping ciphersuite c0.14 (GNUTLS_ECDHE_RSA_AES_256_CBC_SHA1)
|<2>| Keeping ciphersuite c0.2f (GNUTLS_ECDHE_RSA_AES_128_GCM_SHA256)
|<2>| Keeping ciphersuite c0.13 (GNUTLS_ECDHE_RSA_AES_128_CBC_SHA1)
|<2>| Keeping ciphersuite 00.9d (GNUTLS_RSA_AES_256_GCM_SHA384)
|<2>| Keeping ciphersuite c0.9d (GNUTLS_RSA_AES_256_CCM)
|<2>| Keeping ciphersuite 00.35 (GNUTLS_RSA_AES_256_CBC_SHA1)
|<2>| Keeping ciphersuite 00.9c (GNUTLS_RSA_AES_128_GCM_SHA256)
|<2>| Keeping ciphersuite c0.9c (GNUTLS_RSA_AES_128_CCM)
|<2>| Keeping ciphersuite 00.2f (GNUTLS_RSA_AES_128_CBC_SHA1)
|<2>| Keeping ciphersuite 00.9f (GNUTLS_DHE_RSA_AES_256_GCM_SHA384)
|<2>| Keeping ciphersuite cc.aa (GNUTLS_DHE_RSA_CHACHA20_POLY1305)
|<2>| Keeping ciphersuite c0.9f (GNUTLS_DHE_RSA_AES_256_CCM)
|<2>| Keeping ciphersuite 00.39 (GNUTLS_DHE_RSA_AES_256_CBC_SHA1)
|<2>| Keeping ciphersuite 00.9e (GNUTLS_DHE_RSA_AES_128_GCM_SHA256)
|<2>| Keeping ciphersuite c0.9e (GNUTLS_DHE_RSA_AES_128_CCM)
|<2>| Keeping ciphersuite 00.33 (GNUTLS_DHE_RSA_AES_128_CBC_SHA1)
|<4>| EXT[0xb2d290000]: Preparing extension (Server Name Indication/0) for 'client hello'
|<4>| EXT[0xb2d290000]: Preparing extension (Extended Master Secret/23) for 'client hello'
|<4>| EXT[0xb2d290000]: Sending extension Extended Master Secret/23 (0 bytes)
|<4>| EXT[0xb2d290000]: Preparing extension (Client Certificate Type/19) for 'client hello'
|<4>| EXT[0xb2d290000]: Client certificate type was set to default cert type (X.509). We therefore do not send this extension.
|<4>| EXT[0xb2d290000]: Preparing extension (PSK Key Exchange Modes/45) for 'client hello'
|<4>| EXT[0xb2d290000]: Sendin

[... cut by evals/fetch.py ...]

## Comment 1 — 2025-10-30T19:31:23Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3469740526

Thanks for opening an issue! We'll look into this.

It's not immediately clear to me what is going on, so I'll need your help to understand it better.

Ideally, we need to be able to reproduce the bug _in the most minimal way possible_ **using the latest version of Caddy.** This allows us to write regression tests to verify the fix is working. If we can't reproduce it, then you'll have to test our changes for us until it's fixed -- and then we can't add test cases, either.

I've attached a template below that will help make this easier and faster! **This will require some effort on your part -- please understand that we will be dedicating time to fix the bug you are reporting if you can just help us understand it and reproduce it easily.**

This template will ask for some information you've already provided; that's OK, just fill it out the best you can. :+1: I've also included some helpful tips below the template. Feel free to let me know if you have any questions!

Thank you again for your report, we look forward to resolving it!

## Template

<pre><code>## 1. Environment

### 1a. Operating system and version

```
paste here
```


### 1b. Caddy version (run `caddy version` or paste commit SHA)

This should be the latest version of Caddy:

```
paste here
```


## 2. Description

### 2a. What happens (briefly explain what is wrong)




### 2b. Why it's a bug (if it's not obvious)




### 2c. Log output

```
paste terminal output or logs here
```



### 2d. Workaround(s)




### 2e. Relevant links




## 3. Tutorial (minimal steps to reproduce the bug)




</code></pre>

## Instructions -- please heed otherwise we cannot help you (help us help you!)

1. **Environment**: Please fill out your OS and Caddy versions, even if you don't think they are relevant. (They are _always_ relevant.) If you built Caddy from source, provide the commit SHA and specify your exact Go version.

2. **Description:** Describe at a high level what the bug is. What happens? Why is it a bug? Not all bugs are obvious, so convince readers that it's actually a bug.
	- **2c) Log output:** Paste terminal output and/or complete logs in a code block. [DO NOT REDACT INFORMATION except for credentials.](https://caddy.community/t/how-to-get-help-with-caddy-more-effectively/5222) Please enable debug and access logs.
	- **2d) Workaround:** What are you doing to work around the problem in the meantime? This can help others who encounter the same problem, until we implement a fix.
	- **2e) Relevant links:** Please link to any related issues, pull requests, docs, and/or discussion. This can add crucial context to your report.

3. **Tutorial:** What are the _minimum required specific steps_ someone needs to take in order to experience the same bug? Your goal here is to make sure that anyone else can have the same experience with the bug as you do. You are writing a tutorial, so make sure to carry it out yourself before posting it. Please:
	- Start with an empty config. Add _only_ the lines/parameters that are _absolutely required_ to reproduce the bug.
	- Do not run Caddy inside containers.
	- Run Caddy manually in your terminal; do not use systemd or other init systems.
	- If making HTTP requests, avoid web browsers. Use a simpler HTTP client instead, like `curl`.
	- Do not redact any information from your config (except credentials). Domain names are public knowledge and [often necessary for quick resolution of an issue](https://caddy.community/t/how-to-get-help-with-caddy-more-effectively/5222)!
	- Note that ignoring this advice may result in delays, or even in your issue being closed. 😞 Only actionable issues are kept open, and if there is not enough information or clarity to reproduce the bug, then the report is not actionable.

Example of a tutorial:

<blockquote>Create a config file:

```
{ ... }
```

Open terminal and run Caddy:

```
$ caddy ...
```

Make an HTTP request:

```
$ curl ...
```

Notice that the result is ___ but it should be ___.</blockquote>

## Comment 2 — 2025-10-31T11:43:42Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3472699736

Thanks @mholt for the feedback.
I have updated the issue description based on the template.

## Comment 3 — 2025-10-31T14:56:33Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473457847

What are the server logs though?

## Comment 4 — 2025-10-31T15:29:30Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473601181

> What are the server logs though?

Thanks for nudging me to activate `debug` and get some useful logs 🙏 

The following is using another (smaller) domain (`imusic.jp`) where I could activate `debug`. 

Caddy config:

```caddy
{
        default_sni imusic.jp
        fallback_sni imusic.jp
        debug
}

imusic.jp {
        root * /srv/imusic/current/public
        encode
        php_fastcgi unix//var/run/php/php-fpm.sock
        file_server
        log {
                format console
                output file /var/log/caddy/access.log
        }        
}
```

Command used to send a SNI-less request:

```sh
echo -e "GET / HTTP/1.1\r\nHost: imusic.jp\r\n\r\n" | gnutls-cli --disable-sni -p 443 imusic.jp
```

Server logs:

```
Oct 31 16:27:45 nose caddy[3093712]: {"level":"debug","ts":1761924465.3319697,"logger":"events","msg":"event","name":"tls_get_certificate","id":"889a18e5-9c79-4edb-9f4c-54f056a9df77","origin":"tls","data":{"client_hello":{"CipherSuites":[4866,4867,4865,4868,49196,52393,49325,49162,49195,49324,49161,49200,52392,49172,49199,49171,157,49309,53,156,49308,47,159,52394,49311,57,158,49310,51],"ServerName":"","SupportedCurves":[23,24,25,29,30,256,257,258,259,260],"SupportedPoints":"AA==","SignatureSchemes":[2308,2309,2310,1025,2057,2052,1027,2055,1281,2058,2053,1283,2056,1537,2059,2054,1539,513,515],"SupportedProtos":null,"SupportedVersions":[772,771,770,769],"RemoteAddr":{"IP":"84.173.79.206","Port":56951,"Zone":""},"LocalAddr":{"IP":"87.62.82.107","Port":443,"Zone":""}}}}
Oct 31 16:27:45 nose caddy[3093712]: {"level":"debug","ts":1761924465.3320584,"logger":"tls.handshake","msg":"no certificate matching TLS ClientHello","remote_ip":84.173.79.206","remote_port":"56951","server_name":"","remote":"84.173.79.206:56951","identifier":"87.62.82.107","cipher_suites":[4866,4867,4865,4868,49196,52393,49325,49162,49195,49324,49161,49200,52392,49172,49199,49171,157,49309,53,156,49308,47,159,52394,49311,57,158,49310,51],"cert_cache_fill":0.0004,"load_or_obtain_if_necessary":true,"on_demand":false}
Oct 31 16:27:45 nose caddy[3093712]: {"level":"debug","ts":1761924465.3321185,"logger":"http.stdlib","msg":"http: TLS handshake error from 84.173.79.206:56951: no certificate available for '87.62.82.107'"}
```

The log message from `http.stdlib` may offer a clue:

`http: TLS handshake error from 84.173.79.206:56951: no certificate available for '87.62.82.107'`

It sounds like Caddy is trying to find a certificate to use based on the IP, rather than the hostname specified with `default_sni` / `fallback_sni`.

## Comment 5 — 2025-10-31T15:53:09Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473728575

The interesting thing here is that the resulting JSON config is missing the [`default_sni`](https://caddyserver.com/docs/json/apps/http/servers/tls_connection_policies/) (and `fallback_sni`) entirely.

This can be reproduced with a Caddyfile as small as

```Caddyfile
{
    default_sni localhost
}

localhost
```

```json
{
  "apps": {
    "http": {
      "servers": {
        "srv0": {
          "listen": [
            ":443"
          ],
          "routes": [
            {
              "match": [
                {
                  "host": [
                    "localhost"
                  ]
                }
              ],
              "terminal": true
            }
          ]
        }
      }
    }
  }
}
```

while it should produce something closer to

```json
{
  "apps": {
    "http": {
      "servers": {
        "srv0": {
          "listen": [
            ":443"
          ],
          "routes": [
            {
              "match": [
                {
                  "host": [
                    "localhost"
                  ]
                }
              ],
              "terminal": true
            }
          ],
          "tls_connection_policies": [
            {
              "default_sni": "localhost"
            }
          ]
        }
      }
    }
  }
}
```

## Comment 6 — 2025-10-31T16:13:27Z — https://github.com/caddyserver/caddy/issues/7325#issuecomment-3473806841

Quick update: I bisected the missing `tls_connection_policies`  down to df9950297793fbe3930cd3151b6f1a3cea893a38 (#5808).

Edit: You can work around this issue by replacing `example.com {` with `https://example.com {` in your Caddyfile until there is a proper fix.
