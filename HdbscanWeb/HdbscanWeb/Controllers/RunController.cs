using Microsoft.AspNetCore.Mvc;

namespace HdbscanWeb.Controllers
{
    public class RunController : Controller
    {
        public IActionResult Index()
        {
            return View();
        }
    }
}
