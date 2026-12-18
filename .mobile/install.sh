#!/usr/bin/env bash
set -euo pipefail
cd "$OC_TMP"
fetch() {
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 390 "$1" -o "$2"
}
fetch https://registry.npmjs.org/@opencode/cli-linux-x64/-/cli-linux-x64-2.6.3.tgz cli.tgz
test "$(openssl dgst -sha512 -binary cli.tgz | openssl base64 -A)" = 'pho2iWSpTXJkGqN8Ink1x5U3s2nQ7e1sMNoLEvB7N/KgmFYuoBPkRsu/oj6w5QvzwlRjuBmAymRef/fxQzJWhA=='
tar xzf cli.tgz package/bin/opencode
fetch https://github.com/ggml-org/llama.cpp/releases/download/b13435/llama-b13435-bin-ubuntu-x64.tar.gz ll.tgz
echo '019514439e3397a7c83686c3529132bfe75787e6fd9893214a1416b84763f045  ll.tgz' | sha256sum -c -
tar xzf ll.tgz
fetch https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/a06e946bb6b655725eafa393f4a9745d460374c9/Qwen3-4B-Instruct-2507-Q4_K_M.gguf q.gguf
echo '3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597  q.gguf' | sha256sum -c -
