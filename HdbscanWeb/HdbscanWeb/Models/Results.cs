using System.Globalization;
using System.Text.Json.Serialization;

namespace HdbscanWeb.Models;

public class RunResponse
{
    [JsonPropertyName("ok")] public bool Ok { get; set; }
    [JsonPropertyName("error")] public string? Error { get; set; }
    [JsonPropertyName("hdbscan")] public AlgoResult? Hdbscan { get; set; }
    [JsonPropertyName("dbscan")] public AlgoResult? Dbscan { get; set; }
    // Dữ liệu cây phân cấp HDBSCAN*
    [JsonPropertyName("hierarchy")] public List<HierarchyRow> Hierarchy { get; set; } = new();

}
public class MstEdge
{
    [JsonPropertyName("u")]
    public int U { get; set; }

    [JsonPropertyName("v")]
    public int V { get; set; }

    [JsonPropertyName("weight")]
    public double Weight { get; set; }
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
    [JsonPropertyName("mst")]
    public List<MstEdge> Mst { get; set; } = new();
}
public class HierarchyRow
{
    [JsonPropertyName("node")]
    public int Node { get; set; }

    [JsonPropertyName("eps")]
    public double Eps { get; set; }

    [JsonPropertyName("lam")]
    public double Lam { get; set; }

    [JsonPropertyName("child_sizes")]
    public List<int> ChildSizes { get; set; } = new();

    [JsonPropertyName("size")]
    public int Size { get; set; }

    [JsonPropertyName("points")]
    public List<int> Points { get; set; } = new();
}
// Hàm định dạng số cho view
public static class Fmt
{
    public static string Num(double? v, int digits = 2)
    {
        return v.HasValue ? v.Value.ToString("F" + digits, CultureInfo.InvariantCulture) : "-";
    }

    public static string Pct(double ratio)
    {
        return (ratio * 100).ToString("F1", CultureInfo.InvariantCulture) + "%";
    }
    public class HierarchyRow
    {
        [JsonPropertyName("node")] public int Node { get; set; }
        [JsonPropertyName("eps")] public double Eps { get; set; }
        [JsonPropertyName("lam")] public double Lam { get; set; }
        [JsonPropertyName("child_sizes")] public List<int> ChildSizes { get; set; } = new();
        [JsonPropertyName("size")] public int Size { get; set; }
        [JsonPropertyName("points")] public List<int> Points { get; set; } = new();
        [JsonPropertyName("core_distance")]
        public List<double> CoreDistance { get; set; } = new();
    }
    public class MstEdge
    {
        [JsonPropertyName("u")] public int U { get; set; }
        [JsonPropertyName("v")] public int V { get; set; }
        [JsonPropertyName("weight")] public double Weight { get; set; }
    }
}