using HdbscanWeb.Models;

namespace HdbscanWeb.Services;

// Lưu cấu hình đang dùng và kết quả lần chạy gần nhất (trong bộ nhớ).
public class ExperimentState
{
    public RunViewModel Config { get; set; } = new RunViewModel();
    public RunResponse? Last { get; set; }
}