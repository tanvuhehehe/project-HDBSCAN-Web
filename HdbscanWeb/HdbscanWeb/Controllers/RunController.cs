using HdbscanWeb.Models;
using HdbscanWeb.Services;
using Microsoft.AspNetCore.Mvc;

namespace HdbscanWeb.Controllers;

public class RunController : Controller
{
    private static readonly string[] Metrics = { "euclidean", "manhattan", "chebyshev" };
    private static readonly string[] Methods = { "eom", "leaf" };

    private readonly DatasetService _data;
    private readonly ExperimentState _state;
    private readonly PythonRunner _runner;

    public RunController(DatasetService data, ExperimentState state, PythonRunner runner)
    {
        _data = data;
        _state = state;
        _runner = runner;
    }

    public IActionResult Index()
    {
        ViewBag.PointCount = _data.Count;
        return View(_state.Config);
    }

    [HttpPost]
    public async Task<IActionResult> Execute(RunViewModel model)
    {
        ViewBag.PointCount = _data.Count;

        if (!Metrics.Contains(model.Hdbscan.Metric) || !Metrics.Contains(model.Dbscan.Metric))
            ModelState.AddModelError(string.Empty, "Metric không hợp lệ.");
        if (!Methods.Contains(model.Hdbscan.ClusterSelectionMethod))
            ModelState.AddModelError(string.Empty, "cluster_selection_method không hợp lệ.");
        if (_data.Count < 3)
            ModelState.AddModelError(string.Empty, "Cần ít nhất 3 điểm dữ liệu.");

        if (!ModelState.IsValid)
            return View("Index", model);

        _state.Config = model;
        var response = await _runner.RunAsync(_data.GetAll(), model.Hdbscan, model.Dbscan, model.Sweep);

        if (!response.Ok)
        {
            ModelState.AddModelError(string.Empty, response.Error ?? "Lỗi không xác định.");
            return View("Index", model);
        }

        _state.Last = response;
        return RedirectToAction("Index", "Result");
    }
}