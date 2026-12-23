using System.Text.RegularExpressions;

namespace ResourceMapLauncher
{
    internal static class CaptureFeedback
    {
        // Current servers distinguish Windows error codes from CRT errno.
        // For older responses, match full codes only (5 must not match 50).
        public static string? Category(string? category, string error, string? kind = null)
        {
            if (!string.IsNullOrEmpty(category) && category != "other") return category;
            if (Regex.IsMatch(error, @"\bWinError\s+5\b") ||
                error.Contains("拒绝访问") || error.Contains("Access is denied")) return "permission";
            if (Regex.IsMatch(error, @"\bWinError\s+1450\b")) return "system_resources";
            if (Regex.IsMatch(error, @"\bWinError\s+1455\b")) return "commit_limit";
            if (error.Contains("PssCaptureSnapshot")) return "snapshot";
            return category ?? kind;
        }

        public static string? Message(string? category) => category switch
        {
            "permission" => "访问被拒绝，请核对游戏与地图的运行权限。",
            "commit_limit" => "Windows 提交额度不足（1455）。请检查任务管理器中的已提交内存和页面文件。",
            "system_resources" => "Windows 系统资源不足（1450）。请先释放系统资源，再手动重试。",
            "disk" => "磁盘空间不足，请检查程序目录和临时目录所在磁盘的剩余空间。",
            "files" => "文件读写失败，请检查目录权限、文件占用及磁盘状态。",
            "process_memory" => "抓取进程内存分配失败，请释放内存后重试。",
            "not_ready" => "暂未取得角色数据，请等待场景加载完成后重试。",
            "snapshot" => "创建快照失败，请核对系统错误码和诊断日志。",
            _ => null
        };
    }
}
