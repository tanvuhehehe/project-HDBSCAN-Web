using System.ComponentModel.DataAnnotations;

namespace HdbscanWeb.Models;

public class HdbscanConfig
{
    [Range(2, 500, ErrorMessage = "min_cluster_size phải từ 2 đến 500.")]
    public int MinClusterSize { get; set; } = 10;

    [Range(2, 500, ErrorMessage = "min_samples của HDBSCAN phải từ 2 đến 500.")]
    public int MinSamples { get; set; } = 5;

    public string Metric { get; set; } = "euclidean";
    public string ClusterSelectionMethod { get; set; } = "eom";
}

public class DbscanConfig
{
    [Range(0.01, 1000, ErrorMessage = "eps phải từ 0.01 đến 1000.")]
    public double Eps { get; set; } = 0.6;

    [Range(1, 500, ErrorMessage = "min_samples của DBSCAN phải từ 1 đến 500.")]
    public int MinSamples { get; set; } = 5;

    public string Metric { get; set; } = "euclidean";
}

// Gói cả hai cấu hình để dùng chung một form
public class RunViewModel
{
    public HdbscanConfig Hdbscan { get; set; } = new HdbscanConfig();
    public DbscanConfig Dbscan { get; set; } = new DbscanConfig();
}