using System;
using System.IO;
using System.Linq;

namespace ResourceMapLauncher
{
    /// <summary>
    /// Small, best-effort maintenance run at launcher startup. It removes stale
    /// update/extract directories and trims old diagnostic exports so repeated
    /// updates and troubleshooting do not leave unbounded files behind.
    /// </summary>
    internal static class Maintenance
    {
        private const int KeepDiagnosticLogs = 5;
        private const long MaxDiagnosticLogBytes = 4L * 1024 * 1024;
        private static readonly TimeSpan StaleUpdateAge = TimeSpan.FromDays(2);
        private static readonly TimeSpan StaleDownloadAge = TimeSpan.FromDays(7);

        public static void Run()
        {
            try { PruneUpdateExtracts(); } catch { }
            try { PruneUpdateDownloads(); } catch { }
            try { PruneDiagnosticLogs(); } catch { }
        }

        private static void PruneUpdateExtracts()
        {
            var temp = Path.GetTempPath();
            if (string.IsNullOrWhiteSpace(temp))
                return;
            var root = Path.Combine(temp, "PetitPlanetUpdate");
            if (!Directory.Exists(root))
                return;
            var cutoff = DateTime.UtcNow - StaleUpdateAge;
            foreach (var dir in Directory.EnumerateDirectories(root))
            {
                try
                {
                    var info = new DirectoryInfo(dir);
                    if (info.LastWriteTimeUtc < cutoff)
                        Directory.Delete(dir, true);
                }
                catch { }
            }
        }

        private static void PruneUpdateDownloads()
        {
            var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (string.IsNullOrWhiteSpace(local))
                return;
            var data = Path.Combine(local, "PetitPlanetResourceMap");
            var updates = Path.Combine(data, "updates");
            if (!Directory.Exists(updates))
                return;
            var cutoff = DateTime.UtcNow - StaleDownloadAge;
            foreach (var dir in Directory.EnumerateDirectories(updates))
            {
                try
                {
                    var info = new DirectoryInfo(dir);
                    if (info.LastWriteTimeUtc < cutoff)
                        Directory.Delete(dir, true);
                }
                catch { }
            }
            foreach (var file in Directory.EnumerateFiles(updates, "*", SearchOption.AllDirectories))
            {
                try
                {
                    var info = new FileInfo(file);
                    if (info.LastWriteTimeUtc < cutoff)
                        File.Delete(file);
                }
                catch { }
            }
            foreach (var dir in Directory.EnumerateDirectories(updates))
            {
                try
                {
                    if (!Directory.EnumerateFileSystemEntries(dir).Any())
                        Directory.Delete(dir, false);
                }
                catch { }
            }
        }

        private static void PruneDiagnosticLogs()
        {
            var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (string.IsNullOrWhiteSpace(local))
                return;
            var logs = Path.Combine(local, "PetitPlanetResourceMap", "logs");
            if (!Directory.Exists(logs))
                return;
            var files = new DirectoryInfo(logs)
                .GetFiles("*.txt")
                .OrderByDescending(f => f.LastWriteTimeUtc)
                .ToList();
            long keptBytes = 0;
            var kept = 0;
            foreach (var file in files)
            {
                var keep = kept < KeepDiagnosticLogs &&
                           (kept == 0 || keptBytes + file.Length <= MaxDiagnosticLogBytes);
                if (keep)
                {
                    kept++;
                    keptBytes += file.Length;
                    continue;
                }
                try { file.Delete(); } catch { }
            }
        }
    }
}
