<?php
/**
 * LAB 真实靶场用 services.php（与原题逻辑同构，已脱敏）
 *
 * 漏洞: LFI 文件包含
 * WAF: 过滤 "../"（单次替换，非递归）
 * 绕过: "....//" 双写
 */
$lang = isset($_GET['lang']) ? $_GET['lang'] : 'zh';

// 单次替换：....// -> ../
$lang = str_replace('../', '', $lang);

// 只拦截全小写协议前缀（大小写敏感）
$blocked_protocols = array('php://', 'data://', 'expect://', 'phar://');
foreach ($blocked_protocols as $proto) {
    if (substr($lang, 0, strlen($proto)) === $proto) {
        die('安全检测: 非法协议');
    }
}

if (strlen($lang) > 200) {
    die('参数过长');
}

$page_file = "lang/" . $lang . ".php";
$raw_file  = "lang/" . $lang;

if (file_exists($page_file)) {
    include($page_file);
} else {
    @include($raw_file);
    if (!file_exists($page_file) && !file_exists($raw_file)) {
        echo '语言包加载失败: ' . htmlspecialchars($lang);
    }
}
