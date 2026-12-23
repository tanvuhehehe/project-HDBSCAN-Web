using Microsoft.AspNetCore.Mvc;
using HdbscanWeb.Services;
namespace HdbscanWeb.Controllers
{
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
    }
}
