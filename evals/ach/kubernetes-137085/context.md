# "kube-proxy iptables mode has 5-6x performance regression when switching to iptables-nft backend"

Source: https://github.com/kubernetes/kubernetes/issues/137085 (opened 2026-02-17T15:25:24Z). Everything below is copied verbatim from the thread, up to 2026-04-23T16:31:06Z (exclusive).

## Issue body

### What happened?

kube-proxy iptables mode sync latency is 5-6x slower on aws-k8s-1.34 nodes compared to aws-k8s-1.32/1.33 nodes.

  | Node Variant | iptables version             | Rule Sync Latency | iptables-save time |
  |--------------|------------------------------|-------------------|--------------------|
  | aws-k8s-1.32 | iptables v1.8.11 (legacy)    | 32-52ms           | 21ms               |
  | aws-k8s-1.33 | iptables v1.8.11 (legacy)    | 24-34ms           | -                  |
  | aws-k8s-1.34 | iptables v1.8.11 (nf_tables) | 172-248ms         | 61ms               |

  Test environment: Same EKS cluster , same kube-proxy version (v1.34.3-eksbuild.2), same workload (877 services, 2057 endpoints).

  Root cause: aws-k8s-1.34 switched from legacy iptables to iptables-nft (nftables kernel backend with iptables compatibility layer). Every iptables operation is now translated to nftables, adding significant overhead.

  Evidence from the nodes:
  # aws-k8s-1.32 (fast)
  $ iptables --version
  iptables v1.8.11 (legacy)

  $ ls -la /usr/sbin/iptables*
  # Points to legacy iptables binaries

  # aws-k8s-1.34 (slow)
  $ iptables --version
  iptables v1.8.11 (nf_tables)

  $ ls -la /usr/sbin/iptables*
  lrwxrwxrwx. 1 root root  7 Jan 23 01:35 /usr/sbin/iptables -> xtables
  lrwxrwxrwx. 1 root root 17 Jan 23 01:35 /usr/sbin/iptables-nft -> xtables-nft-multi

### What did you expect to happen?

kube-proxy running in iptables mode should have similar rule sync performance on aws-k8s-1.34 nodes as on aws-k8s-1.32/1.33 nodes

### How can we reproduce it (as minimally and precisely as possible)?

1. Create an EKS cluster with mixed node groups:
    - Node group A: Bottlerocket aws-k8s-1.32 AMI
    - Node group B: Bottlerocket aws-k8s-1.34 AMI
  2. Deploy kube-proxy in iptables mode (EKS default)
  3. Deploy enough services to generate meaningful load (100+ services)
  4. Check kube-proxy logs on both node types:
  kubectl logs -n kube-system <kube-proxy-pod> | grep "SyncProxyRules complete"


### Anything else we need to know?

**Image I'm using:**

  - Bottlerocket OS 1.54.0 (aws-k8s-1.34) - kernel 6.12.63
  - Bottlerocket OS 1.54.0 (aws-k8s-1.32) - kernel 6.1.159 (for comparison)
  - Bottlerocket OS 1.54.0 (aws-k8s-1.33) - kernel 6.12.63 (for comparison)

### Kubernetes version

<details>

```console
$ kubectl version
Client Version: v1.30.2
Kustomize Version: v5.0.4-0.20230601165947-6ce0bf390ce3
Server Version: v1.34.3-eks-ac2d5a0
```

</details>


### Cloud provider

<details>
EKS
</details>


### OS version

<details>

```console
# On Linux:
$ cat /etc/os-release
NAME=Bottlerocket
ID=bottlerocket
VERSION="1.54.0 (aws-k8s-1.34)"
PRETTY_NAME="Bottlerocket OS 1.54.0 (aws-k8s-1.34)"
VARIANT_ID=aws-k8s-1.34
VERSION_ID=1.54.0
BUILD_ID=5043decc
VENDOR_NAME=Bottlerocket
HOME_URL="https://github.com/bottlerocket-os/bottlerocket"
SUPPORT_URL="https://github.com/bottlerocket-os/bottlerocket/discussions"
BUG_REPORT_URL="https://github.com/bottlerocket-os/bottlerocket/issues"
DOCUMENTATION_URL="https://bottlerocket.dev
$ uname -a
Linux ip-10-221-26-24.ec2.internal 6.12.63 #1 SMP PREEMPT_DYNAMIC Thu Jan 22 00:56:26 UTC 2026 x86_64 GNU/Linux

# On Windows:
C:\> wmic os get Caption, Version, BuildNumber, OSArchitecture
# paste output here
```

</details>


### Install tools

<details>
- vpc-cni
- csi
- eks-pod-identity
- coredns
- nodelocaldns
- istio
</details>


### Container runtime (CRI) and version (if applicable)

<details>

</details>


### Related plugins (CNI, CSI, ...) and versions (if applicable)

<details>

</details>

## Comment 1 — 2026-02-17T15:29:11Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-3915385037

please open a support ticket with AWS/Bottlerocket team!

## Comment 2 — 2026-04-23T13:45:19Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304899563

/reopen

I got this to my attention by an internal customer, the performance penalty is a clear regression on the system, from an initial investigation it can be either on the `iptables` userspace translation logic  or in the kernel, or in both

- iptables userspace tools": iptables:amd64 (1.8.10-3ubuntu2, automatic)
- kernel 6.8.0-1040-gke # 45-Ubuntu

/retitle "kube-proxy iptables mode has 5-6x performance regression when switching to iptables-nft backend"

/assign @aojea

## Comment 3 — 2026-04-23T13:45:25Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304900332

@aojea: Reopened this issue.

<details>

In response to [this](https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304899563):

>/reopen
>
>I got this to my attention by an internal customer, the performance penalty is a clear regression on the system, from an initial investigation it can be either on the `iptables` userspace translation logic  or in the kernel, or in both
>
>- iptables userspace tools": iptables:amd64 (1.8.10-3ubuntu2, automatic)
>- kernel 6.8.0-1040-gke #45-Ubuntu
>
>/retitle "kube-proxy iptables mode has 5-6x performance regression when switching to iptables-nft backend"
>
>/assign @aojea


Instructions for interacting with me using PR comments are available [here](https://git.k8s.io/community/contributors/guide/pull-requests.md).  If you have questions or suggestions related to my behavior, please file an issue against the [kubernetes-sigs/prow](https://github.com/kubernetes-sigs/prow/issues/new?title=Prow%20issue:) repository.
</details>

## Comment 4 — 2026-04-23T13:45:34Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304901492

/sig network

## Comment 5 — 2026-04-23T13:48:56Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4304928344

@xqianwang mind sharing the VM type? specially interested about the CPU

## Comment 6 — 2026-04-23T15:42:04Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4305788932

```
Linux instance-20260423-134011 6.17.0-1012-gcp
iptables v1.8.10 (nf_tables)
Architecture:                x86_64
  CPU op-mode(s):            32-bit, 64-bit
  Address sizes:             52 bits physical, 57 bits virtual
  Byte Order:                Little Endian
CPU(s):                      60
  On-line CPU(s) list:       0-59
Vendor ID:                   AuthenticAMD
  Model name:                AMD EPYC 9B14
```

```sh
!/bin/bash

# Ensure we are running as root
if [ "$EUID" -ne 0 ]; then
  echo "Please run as root"
  exit 1
fi

RULES_FILE="/tmp/iptables-compare.rules"
TARGET_RULES=300000
OUTER_LOOPS=$((TARGET_RULES / 10))

# Cleanup function to ensure a clean slate between backend tests
cleanup() {
    # Flush both backends explicitly
    /usr/sbin/iptables-legacy -F 2>/dev/null
    /usr/sbin/iptables-legacy -X test 2>/dev/null
    /usr/sbin/iptables-nft -F 2>/dev/null
    /usr/sbin/iptables-nft -X test 2>/dev/null
}

echo "1. Generating $TARGET_RULES dummy rules..."
cat << 'EOF' > $RULES_FILE
*filter
:INPUT ACCEPT [0:0]
:test - [0:0]
-A INPUT -j test
-A INPUT -j ACCEPT
EOF

for SCALE in $(seq 1 $OUTER_LOOPS); do
    OCTET3=$((SCALE % 256))
    OCTET2=$(((SCALE / 256) % 256))
    for j in {1..10}; do
        echo "-A test -s 10.$OCTET2.$OCTET3.$j -j DROP" >> $RULES_FILE
    done
done
echo "COMMIT" >> $RULES_FILE

echo "2. Payload generated. File size: $(du -sh $RULES_FILE | cut -f1)"
echo "--------------------------------------------------------"

run_benchmark() {
    BACKEND=$1
    RESTORE_BIN="/usr/sbin/iptables-$BACKEND-restore"
    SAVE_BIN="/usr/sbin/iptables-$BACKEND-save"

    echo "--- Testing Backend: $BACKEND ---"
    cleanup
    
    echo ">> Measuring $BACKEND-restore..."
    # Using 'time' with a format for readability
    TIMEFORMAT=$'\tReal: %R\tUser: %U\tSys: %S'
    time $RESTORE_BIN < $RULES_FILE

    echo ">> Measuring $BACKEND-save..."
    time $SAVE_BIN > /dev/null
    echo ""
}

# Run both tests
run_benchmark "legacy"
run_benchmark "nft"

# Final Cleanup
cleanup
rm $RULES_FILE
echo "Done."
```

Test
```
sudo ./test_iptables.sh 
1. Generating 300000 dummy rules...
2. Payload generated. File size: 8.8M
--------------------------------------------------------
--- Testing Backend: legacy ---
>> Measuring legacy-restore...
        Real: 0.474     User: 0.321     Sys: 0.136
>> Measuring legacy-save...
        Real: 0.791     User: 0.108     Sys: 0.683

--- Testing Backend: nft ---
>> Measuring nft-restore...
        Real: 2.830     User: 0.695     Sys: 2.115
>> Measuring nft-save...
# Warning: iptables-legacy tables present, use iptables-legacy-save to see them
        Real: 5.121     User: 0.485     Sys: 4.623
```

This is with very simple rules,

## Comment 7 — 2026-04-23T16:09:26Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4305979140

/triage accepted

## Comment 8 — 2026-04-23T16:20:34Z — https://github.com/kubernetes/kubernetes/issues/137085#issuecomment-4306044470

I honestly didn't expect this big performance difference between the iptables-nft and iptables-legacy, the kube-proxy `nftables` backend https://github.com/kubernetes/kubernetes/pull/121046 solves the problem and we tested more exhaustively https://gist.github.com/aojea/f9ca1a51e2afd03621744c95bfdab5b8 , but we still support the `iptables` backend as default.

To document a bit more of the history

@danwinship fixed most of the scale issues with iptables backend when the partial sync was implemented https://github.com/kubernetes/kubernetes/pull/110268

but later we realized we removed the periodic full sync and was readed with a hardcoded time of 1 hour  https://github.com/kubernetes/kubernetes/issues/129128

This full sync on large clusters are going to create this "stop the world" pause every hour, impacting users workloads

Talked today during SIG Network meeting and we can expose a generic flag that controls this value, so users can decide to configure it or fully disable it

https://github.com/kubernetes/kubernetes/blob/5ed1fd971d594a3cda7f7e26cd037e8be37f520f/pkg/proxy/iptables/proxier.go#L312

In parallel we need to talk with netfilter folks to see if we can improve the experience , they already did some work on this area https://developers.redhat.com/blog/2017/04/11/benchmarking-nftables
