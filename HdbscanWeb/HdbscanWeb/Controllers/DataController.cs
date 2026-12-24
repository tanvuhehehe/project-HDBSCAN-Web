using HdbscanWeb.Services;
using Microsoft.AspNetCore.Mvc;

namespace HdbscanWeb.Controllers;

public class DataController : Controller
{
    private readonly DatasetService _data;

    public DataController(DatasetService data)
    {
        _data = data;
    }

    public IActionResult Index()
    {
        return View(_data.GetAll());
    }

    [HttpPost]
    public IActionResult Add(double x, double y)
    {
        if (!ModelState.IsValid || !double.IsFinite(x) || !double.IsFinite(y))
        {
            TempData["Error"] = "Tọa độ X, Y không hợp lệ. Hãy nhập số.";
            return RedirectToAction(nameof(Index));
        }

        int newId = _data.Add(x, y);
        TempData["Message"] = "Đã thêm điểm " + newId + ".";
        // Thêm "#row-<id>" để trình duyệt cuộn tới dòng vừa thêm
        return RedirectToAction(actionName: nameof(Index), controllerName: null, routeValues: null, fragment: "row-" + newId);
    }

    [HttpPost]
    public IActionResult Update(int id, double x, double y)
    {
        if (!ModelState.IsValid || !double.IsFinite(x) || !double.IsFinite(y))
        {
            TempData["Error"] = "Tọa độ X, Y không hợp lệ. Hãy nhập số.";
            return RedirectToAction(actionName: nameof(Index), controllerName: null, routeValues: null, fragment: "row-" + id);
        }

        if (_data.Update(id, x, y))
            TempData["Message"] = "Đã cập nhật điểm " + id + ".";
        else
            TempData["Error"] = "Không tìm thấy điểm " + id + ".";

        return RedirectToAction(actionName: nameof(Index), controllerName: null, routeValues: null, fragment: "row-" + id);
    }

    [HttpPost]
    public IActionResult Delete(int id)
    {
        if (_data.Delete(id))
            TempData["Message"] = "Đã xóa điểm " + id + ".";
        else
            TempData["Error"] = "Không tìm thấy điểm " + id + ".";
        return RedirectToAction(nameof(Index));
    }

    [HttpPost]
    public IActionResult Reset()
    {
        _data.Reset();
        TempData["Message"] = "Đã khôi phục dataset mẫu ban đầu.";
        return RedirectToAction(nameof(Index));
    }
}