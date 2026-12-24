using System.Globalization;
using System.Text.Json.Serialization;

namespace HdbscanWeb.Models;

// Các lớp này ánh xạ 1-1 với JSON mà run_clustering.py trả về.

public class RunResponse
{
    [JsonPropertyName("ok")] public bool Ok { get; set; }
    [JsonPropertyName("error")] public string? Error { get; set; }
    [JsonPropertyName("hdbscan")] public AlgoResult? Hdbscan { get; set; }
    [JsonPropertyName("dbscan")] public AlgoResult? Dbscan { get; set; }
    [JsonPropertyName("sweep")] public List<SweepRow> Sweep { get; set; } = new List<SweepRow>();
}

// Một dòng của phần quét mpts: kết quả của cả hai thuật toán ở một mức mpts
public class SweepRow
{
    [JsonPropertyName("mpts")] public int Mpts { get; set; }
    [JsonPropertyName("hdbscan")] public SweepSide Hdbscan { get; set; } = new SweepSide();
    [JsonPropertyName("dbscan")] public SweepSide Dbscan { get; set; } = new SweepSide();
}

public class SweepSide
{
    [JsonPropertyName("n_clusters")] public int NClusters { get; set; }
    [JsonPropertyName("n_noise")] public int NNoise { get; set; }
    [JsonPropertyName("noise_ratio")] public double NoiseRatio { get; set; }
    [JsonPropertyName("clustered_ratio")] public double ClusteredRatio { get; set; }
    [JsonPropertyName("time_ms")] public double TimeMs { get; set; }
}

public class AlgoResult
{
    [JsonPropertyName("name")] public string Name { get; set; } = "";
    [JsonPropertyName("params")] public Dictionary<string, string> Params { get; set; } = new Dictionary<string, string>();
    [JsonPropertyName("total_points")] public int TotalPoints { get; set; }
    [JsonPropertyName("n_clusters")] public int NClusters { get; set; }
    [JsonPropertyName("n_noise")] public int NNoise { get; set; }
    [JsonPropertyName("clustered_ratio")] public double ClusteredRatio { get; set; }
    [JsonPropertyName("noise_ratio")] public double NoiseRatio { get; set; }
    [JsonPropertyName("time_ms")] public double TimeMs { get; set; }
    [JsonPropertyName("points")] public List<PointResult> Points { get; set; } = new List<PointResult>();
    [JsonPropertyName("cluster_stats")] public List<ClusterStat> ClusterStats { get; set; } = new List<ClusterStat>();
}

public class PointResult
{
    [JsonPropertyName("id")] public int Id { get; set; }
    [JsonPropertyName("x")] public double X { get; set; }
    [JsonPropertyName("y")] public double Y { get; set; }
    [JsonPropertyName("label")] public int Label { get; set; }   // -1 = Noise
}

public class ClusterStat
{
    [JsonPropertyName("name")] public string Name { get; set; } = "";
    [JsonPropertyName("label")] public int Label { get; set; }
    [JsonPropertyName("count")] public int Count { get; set; }
    [JsonPropertyName("ratio")] public double Ratio { get; set; }
    [JsonPropertyName("mean_x")] public double? MeanX { get; set; }
    [JsonPropertyName("mean_y")] public double? MeanY { get; set; }
    [JsonPropertyName("min_x")] public double? MinX { get; set; }
    [JsonPropertyName("max_x")] public double? MaxX { get; set; }
    [JsonPropertyName("min_y")] public double? MinY { get; set; }
    [JsonPropertyName("max_y")] public double? MaxY { get; set; }
    [JsonPropertyName("std_x")] public double? StdX { get; set; }
    [JsonPropertyName("std_y")] public double? StdY { get; set; }
}

// Hàm định dạng số cho view
public static class Fmt
{
    public static string Num(double? v, int digits = 2)
    {
        return v.HasValue ? v.Value.ToString("F" + digits, CultureInfo.InvariantCulture) : "-";
    }
    // Giá trị đầy đủ độ chính xác, dùng cho ô nhập (không làm tròn khi sửa dữ liệu)
    public static string Raw(double v)
    {
        return v.ToString("R", CultureInfo.InvariantCulture);
    }

    public static string Pct(double ratio)
    {
        return (ratio * 100).ToString("F1", CultureInfo.InvariantCulture) + "%";
    }
}