<?php
/**
 * VulnSense 测试靶场
 * 包含漏洞：SQL注入、反射型XSS、系统命令执行 (RCE)
 */

// ==========================================
// 漏洞 1：SQL 注入 (SQL Injection)
// 漏洞 2：反射型跨站脚本 (Reflected XSS)
// ==========================================
function getUserProfile($db_connection) {
    if (isset($_GET['user_id'])) {
        // [危险] 直接接收 GET 参数
        $userId = $_GET['user_id'];
        
        // [SQLi 危险] 字符串直接拼接进 SQL 查询，没有使用预编译 (PDO) 或任何过滤
        $query = "SELECT username, email FROM users WHERE id = '" . $userId . "'";
        $result = mysqli_query($db_connection, $query);

        if ($result) {
            $row = mysqli_fetch_assoc($result);
            
            // [XSS 危险] 直接 echo 用户不受信任的输入，未使用 htmlspecialchars() 转义
            echo "<h2>欢迎回来, " . $_GET['user_id'] . "!</h2>";
            echo "您的邮箱是: " . $row['email'];
        } else {
            // [XSS 危险] 同样存在 XSS 风险
            echo "未找到用户: " . $userId;
        }
    }
}

// ==========================================
// 漏洞 3：系统命令执行 (Command Injection / RCE)
// ==========================================
function networkPingTest() {
    if (isset($_POST['target_ip'])) {
        // [危险] 接收 POST 参数
        $target = $_POST['target_ip'];
        
        echo "正在 Ping 目标地址: " . $target . "<br>";
        
        // [RCE 危险] 直接将变量拼接到系统命令执行函数中。
        // 攻击者可输入 "127.0.0.1; cat /etc/passwd" 或 "127.0.0.1 | whoami"
        $output = shell_exec("ping -c 4 " . $target);
        
        echo "<pre>$output</pre>";
    }
}

// 模拟主程序运行
$conn = mysqli_connect("localhost", "root", "password", "test_db");
getUserProfile($conn);
networkPingTest();

?>