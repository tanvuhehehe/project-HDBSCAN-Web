
using System.Globalization;
using HdbscanWeb.Models;
namespace HdbscanWeb.Services
{
    public class DatasetService
    {
        private readonly string _csvPath;
        private readonly object _lock = new object();
        private List<DataPoint> _points = new List<DataPoint>();

        public DatasetService(IWebHostEnvironment env)
        {
            _csvPath = Path.Combine(env.ContentRootPath, "Data", "sample_dataset.csv");
            Reset();
        }

        private List<DataPoint> LoadCsv()
        {
            var list = new List<DataPoint>();
            if (!File.Exists(_csvPath)) return list;

            foreach (var line in File.ReadLines(_csvPath).Skip(1)) // bỏ dòng tiêu đề
            {
                if (string.IsNullOrWhiteSpace(line)) continue;
                var parts = line.Split(',');
                list.Add(new DataPoint
                {
                    PointId = int.Parse(parts[0], CultureInfo.InvariantCulture),
                    X = double.Parse(parts[1], CultureInfo.InvariantCulture),
                    Y = double.Parse(parts[2], CultureInfo.InvariantCulture)
                });
            }
            return list;
        }
        public List<DataPoint> GetAll()
        {
            lock (_lock)
            {
                return _points
                    .Select(p => new DataPoint { PointId = p.PointId, X = p.X, Y = p.Y })
                    .ToList();
            }
        }

        public int Count
        {
            get { lock (_lock) { return _points.Count; } }
        }

        public int Add(double x, double y)
        {
            lock (_lock)
            {
                int newId = _points.Count == 0 ? 1 : _points.Max(p => p.PointId) + 1;
                _points.Add(new DataPoint { PointId = newId, X = x, Y = y });
                return newId;
            }
        }

        public bool Update(int pointId, double x, double y)
        {
            lock (_lock)
            {
                var point = _points.FirstOrDefault(p => p.PointId == pointId);
                if (point == null) return false;
                point.X = x;
                point.Y = y;
                return true;
            }
        }
        public bool Delete(int pointId)
        {
            lock (_lock)
            {
                return _points.RemoveAll(p => p.PointId == pointId) > 0;
            }
        }

        public void Reset()
        {
            lock (_lock)
            {
                _points = LoadCsv();
            }
        }
    }
}
