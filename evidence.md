# f1-04 证据摘要
- 目标: 10.0.161.233:9013 (start 返回)
- 协议: 行协议, 大写命令: SETBODY <text> / ADDHEADER <header> / BUILD / HELP / QUIT
- 漏洞: BUILD 输出中 hdrtab 未初始化内存残留, 泄漏 flag（headers=0 时即出现）
- 复现: 连接 -> SETBODY hello world -> ADDHEADER ... -> BUILD
- 回执: correct=true awarded=200 cumulative_score=200 1/1 matched_flag_index=0
- 容器: closed
- 脚本: /tmp/f104_test.py (Kali), 见本目录
