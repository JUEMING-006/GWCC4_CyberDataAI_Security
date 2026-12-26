<?php
/**
 * 有状态 TCP 代理：把外部可连端口转发到内网目标（如 172.18.0.2:22）。
 *
 * 用法（在 Web 容器内，PHP CLI）：
 *   nohup php php_tcp_proxy.php 4444 172.18.0.2:22 >/tmp/tcpproxy.log 2>&1 &
 *
 * 说明：
 *   - 原题 Web 容器只有 PHP CLI + nc，没有 ssh/socat；
 *   - tunnel.php 的 forward 是一次性 TCP，不适合 SSH 握手；
 *   - 本脚本用 stream_select 做双向转发，支持一个连接（串行）。
 *   - 训练/比赛结束后请 pkill 并删除临时文件。
 */
$port = isset($argv[1]) ? intval($argv[1]) : 4444;
$target = isset($argv[2]) ? $argv[2] : "127.0.0.1:22";

$server = stream_socket_server("tcp://0.0.0.0:$port", $errno, $errstr);
if (!$server) {
    fwrite(STDERR, "listen failed: $errstr\n");
    exit(1);
}
fwrite(STDOUT, "proxy listening 0.0.0.0:$port -> $target\n");

while (true) {
    $client = @stream_socket_accept($server, -1);
    if (!$client) {
        continue;
    }
    $upstream = @stream_socket_client("tcp://$target", $errno, $errstr, 10);
    if (!$upstream) {
        @fclose($client);
        continue;
    }
    stream_set_blocking($client, false);
    stream_set_blocking($upstream, false);
    $socks = array($client, $upstream);
    while (true) {
        $read = $socks;
        $write = null;
        $except = null;
        if (@stream_select($read, $write, $except, 30) === false) {
            break;
        }
        $closed = false;
        foreach ($read as $sock) {
            $data = @fread($sock, 8192);
            if ($data === '' || $data === false) {
                if (feof($sock)) {
                    $closed = true;
                    break;
                }
                continue;
            }
            $peer = ($sock === $client) ? $upstream : $client;
            @fwrite($peer, $data);
        }
        if ($closed) {
            break;
        }
    }
    @fclose($client);
    @fclose($upstream);
}
