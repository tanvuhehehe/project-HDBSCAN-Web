using System.Diagnostics;
using System.Text;
using System.Text.Json;
using HdbscanWeb.Models;

namespace HdbscanWeb.Services;

public class PythonRunner
{
    private readonly string _pythonExe;
    private readonly string _scriptPath;

    public PythonRunner(IConfiguration config, IWebHostEnvironment env)
    {
        _pythonExe = config["Python:Executable"] ?? "python";
        _scriptPath = Path.Combine(env.ContentRootPath, "PythonAlgo", "run_clustering.py");
    }

    public async Task<RunResponse> RunAsync(List<DataPoint> points, HdbscanConfig h, DbscanConfig d, SweepConfig sw)
    {
        // Danh sách các mức mpts cần quét: From, From+Step, ... đến To
        var mptsValues = new List<int>();
        int step = Math.Max(1, sw.Step); // phòng bước nhảy <= 0 làm vòng lặp không dừng
        for (int m = sw.From; m <= sw.To; m += step)
        {
            mptsValues.Add(m);
        }

        // 1) Đóng gói dữ liệu thành JSON
        var request = new
        {
            points = points.Select(p => new { id = p.PointId, x = p.X, y = p.Y }).ToList(),
            hdbscan = new
            {
                min_cluster_size = h.MinClusterSize,
                min_samples = h.MinSamples,
                metric = h.Metric,
                cluster_selection_method = h.ClusterSelectionMethod
            },
            dbscan = new { eps = d.Eps, min_samples = d.MinSamples, metric = d.Metric },
            sweep = new { mpts_values = mptsValues }
        };
        string inputJson = JsonSerializer.Serialize(request);

        // 2) Cấu hình tiến trình: python PythonAlgo/run_clustering.py
        var psi = new ProcessStartInfo
        {
            FileName = _pythonExe,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
            StandardInputEncoding = new UTF8Encoding(false),
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
            WorkingDirectory = Path.GetDirectoryName(_scriptPath)!
        };
        psi.ArgumentList.Add(_scriptPath);
        psi.Environment["PYTHONIOENCODING"] = "utf-8";

        try
        {
            using var process = Process.Start(psi);
            if (process == null) return Fail("Không khởi động được Python.");

            // 3) Gửi JSON vào stdin
            await process.StandardInput.WriteAsync(inputJson);
            process.StandardInput.Close();

            // 4) Đọc kết quả từ stdout (đọc song song với stderr để không bị kẹt)
            var stdoutTask = process.StandardOutput.ReadToEndAsync();
            var stderrTask = process.StandardError.ReadToEndAsync();

            using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(60));
            try
            {
                await process.WaitForExitAsync(cts.Token);
            }
            catch (OperationCanceledException)
            {
                try { process.Kill(true); } catch { }
                return Fail("Thuật toán chạy quá 60 giây nên đã bị dừng. Hãy giảm số điểm dữ liệu.");
            }

            string stdout = await stdoutTask;
            string stderr = await stderrTask;

            if (string.IsNullOrWhiteSpace(stdout))
                return Fail("Python không trả về kết quả. " + stderr);

            // 5) Biến JSON thành đối tượng C#
            var response = JsonSerializer.Deserialize<RunResponse>(stdout);
            return response ?? Fail("Không đọc được kết quả từ Python.");
        }
        catch (Exception ex)
        {
            return Fail("Không chạy được Python (kiểm tra Python:Executable trong appsettings.json và thư viện đã cài chưa). Chi tiết: " + ex.Message);
        }
    }

    private static RunResponse Fail(string message)
    {
        return new RunResponse { Ok = false, Error = message };
    }
}