using HdbscanWeb.Services;
using Microsoft.AspNetCore.Mvc;

namespace HdbscanWeb.Controllers;

public class ResultController : Controller
{
    private readonly ExperimentState _state;

    public ResultController(ExperimentState state)
    {
        _state = state;
    }

    public IActionResult Index()
    {
        // Chưa chạy lần nào thì chuyển sang trang cấu hình
        if (_state.Last == null || !_state.Last.Ok || _state.Last.Hdbscan == null || _state.Last.Dbscan == null)
            return RedirectToAction("Index", "Run");

        return View(_state.Last);
    }
}