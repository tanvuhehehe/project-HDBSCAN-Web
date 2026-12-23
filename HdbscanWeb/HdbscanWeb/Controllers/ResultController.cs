using Microsoft.AspNetCore.Mvc;

namespace HdbscanWeb.Controllers
{
    public class ResultController : Controller
    {
        public IActionResult Index()
        {
            return View();
        }
    }
}
