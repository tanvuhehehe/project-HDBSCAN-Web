// Bảng màu dùng chung cho mọi biểu đồ (cụm cùng số = cùng màu), Noise màu xám.
var PALETTE = ['#e8590c', '#1c7ed6', '#2f9e44', '#9c36b5', '#f59f00', '#0ca678', '#d6336c', '#364fc7', '#74b816', '#868e96'];
var NOISE_COLOR = '#adb5bd';

function labelColor(label) {
    return label < 0 ? NOISE_COLOR : PALETTE[label % PALETTE.length];
}

function labelName(label) {
    return label < 0 ? 'Noise' : 'Cluster ' + label;
}

// Khoảng giá trị trục X, Y (có chừa lề) để các scatter plot dùng cùng hệ tọa độ
function getBounds(points) {
    var xs = points.map(function (p) { return p.x; });
    var ys = points.map(function (p) { return p.y; });
    var minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
    var minY = Math.min.apply(null, ys), maxY = Math.max.apply(null, ys);
    var padX = (maxX - minX) * 0.05 || 1;
    var padY = (maxY - minY) * 0.05 || 1;
    return { minX: minX - padX, maxX: maxX + padX, minY: minY - padY, maxY: maxY + padY };
}

// Scatter plot theo cụm: mỗi cụm một màu, Noise là dấu x màu xám
function drawScatter(canvasId, points, bounds) {
    var groups = {};
    points.forEach(function (p) {
        if (!groups[p.label]) groups[p.label] = [];
        groups[p.label].push({ x: p.x, y: p.y, id: p.id });
    });
    var labels = Object.keys(groups).map(Number).sort(function (a, b) { return a - b; });
    var datasets = labels.map(function (l) {
        return {
            label: labelName(l) + ' (' + groups[l].length + ')',
            data: groups[l],
            backgroundColor: labelColor(l),
            borderColor: labelColor(l),
            pointRadius: 4,
            pointStyle: l < 0 ? 'crossRot' : 'circle',
            borderWidth: l < 0 ? 2 : 1
        };
    });
    new Chart(document.getElementById(canvasId), {
        type: 'scatter',
        data: { datasets: datasets },
        options: {
            animation: false,
            aspectRatio: 1.25,
            scales: {
                x: { min: bounds.minX, max: bounds.maxX, title: { display: true, text: 'X' } },
                y: { min: bounds.minY, max: bounds.maxY, title: { display: true, text: 'Y' } }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function (ctx) {
                            var r = ctx.raw;
                            return 'PointID ' + r.id + ' (' + r.x + ', ' + r.y + ')';
                        }
                    }
                }
            }
        }
    });
}

// Bar chart số điểm của từng cụm và Noise
function drawBar(canvasId, stats) {
    new Chart(document.getElementById(canvasId), {
        type: 'bar',
        data: {
            labels: stats.map(function (s) { return s.name; }),
            datasets: [{
                label: 'Số điểm',
                data: stats.map(function (s) { return s.count; }),
                backgroundColor: stats.map(function (s) { return labelColor(s.label); })
            }]
        },
        options: {
            animation: false,
            aspectRatio: 1.1,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, title: { display: true, text: 'Số điểm' } } }
        }
    });
}

// Biểu đồ so sánh HDBSCAN và DBSCAN trong MỘT biểu đồ cột nhóm.
// Trục trái: đại lượng đếm (số cụm, số điểm Noise). Trục phải: phần trăm.
// h, d là đối tượng tóm tắt: { n_clusters, n_noise, clustered_ratio, noise_ratio }
function drawCompare(canvasId, h, d) {
    new Chart(document.getElementById(canvasId), {
        type: 'bar',
        data: {
            labels: ['HDBSCAN', 'DBSCAN'],
            datasets: [
                { label: 'Số cụm', data: [h.n_clusters, d.n_clusters], backgroundColor: '#e8590c', yAxisID: 'yCount' },
                { label: 'Số điểm Noise', data: [h.n_noise, d.n_noise], backgroundColor: '#868e96', yAxisID: 'yCount' },
                { label: '% điểm được phân cụm', data: [h.clustered_ratio * 100, d.clustered_ratio * 100], backgroundColor: '#1c7ed6', yAxisID: 'yPct' },
                { label: '% điểm Noise', data: [h.noise_ratio * 100, d.noise_ratio * 100], backgroundColor: '#f59f00', yAxisID: 'yPct' }
            ]
        },
        options: {
            animation: false,
            aspectRatio: 1.5,
            scales: {
                yCount: { type: 'linear', position: 'left', beginAtZero: true, title: { display: true, text: 'Số lượng' } },
                yPct: { type: 'linear', position: 'right', beginAtZero: true, max: 100, title: { display: true, text: 'Phần trăm (%)' }, grid: { drawOnChartArea: false } }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function (ctx) {
                            var v = ctx.parsed.y;
                            return ctx.dataset.label + ': ' + (ctx.dataset.yAxisID === 'yPct' ? v.toFixed(1) + '%' : v);
                        }
                    }
                }
            }
        }
    });
}

function drawHierarchy(canvasId, rows) {
    if (!rows || rows.length === 0) return;

    var pointIds = [...new Set(rows.flatMap(function (r) {
        return r.points;
    }))].sort(function (a, b) { return a - b; });

    var xPosition = {};
    pointIds.forEach(function (id, index) {
        xPosition[id] = index;
    });

    var nodeMap = {};
    rows.forEach(function (r) {
        nodeMap[r.node] = {
            x: r.points.reduce(function (sum, id) {
                return sum + xPosition[id];
            }, 0) / r.points.length,
            y: r.eps,
            points: r.points
        };
    });

    var datasets = [];

    rows.forEach(function (parent, index) {
        var candidates = rows.filter(function (child) {
            return child.node !== parent.node &&
                child.points.length < parent.points.length &&
                child.points.every(function (id) {
                    return parent.points.includes(id);
                });
        }).sort(function (a, b) {
            return b.points.length - a.points.length;
        });

        var children = [];
        var covered = new Set();

        candidates.forEach(function (child) {
            var overlaps = child.points.some(function (id) {
                return covered.has(id);
            });

            if (!overlaps) {
                children.push({
                    x: nodeMap[child.node].x,
                    y: child.eps,
                    points: child.points
                });

                child.points.forEach(function (id) {
                    covered.add(id);
                });
            }
        });

        parent.points.forEach(function (id) {
            if (!covered.has(id)) {
                children.push({
                    x: xPosition[id],
                    y: 0,
                    points: [id]
                });
            }
        });

        if (children.length < 2) return;

        var color = PALETTE[index % PALETTE.length];
        var xs = children.map(function (c) { return c.x; });

        // Đường ngang tại mức hợp nhất
        datasets.push({
            data: [
                { x: Math.min.apply(null, xs), y: parent.eps },
                { x: Math.max.apply(null, xs), y: parent.eps }
            ],
            showLine: true,
            pointRadius: 0,
            borderColor: color,
            borderWidth: 2
        });

        // Các nhánh nối từ nút con lên nút cha
        children.forEach(function (child) {
            datasets.push({
                data: [
                    { x: child.x, y: child.y },
                    { x: child.x, y: parent.eps }
                ],
                showLine: true,
                pointRadius: 0,
                borderColor: color,
                borderWidth: 2
            });
        });
    });

    new Chart(document.getElementById(canvasId), {
        type: 'scatter',
        data: { datasets: datasets },
        options: {
            animation: false,
            aspectRatio: 1.8,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            },
            scales: {
                x: {
                    type: 'linear',
                    min: -0.5,
                    max: Math.max(0.5, pointIds.length - 0.5),
                    title: { display: true, text: 'Vị trí điểm dữ liệu' },
                    ticks: {
                        stepSize: 1,
                        callback: function (value) {
                            return pointIds[value] ?? '';
                        }
                    }
                },
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Ngưỡng khoảng cách ε' }
                }
            }
        }
    });
}

function initEpsilonExplorer(sliderId, points, core, mst) {
    var slider = document.getElementById(sliderId);
    var valueText = document.getElementById('epsilonValue');

    if (!slider || !points.length || !core.length) return;

    var maxEps = Math.max(
        ...core,
        ...mst.map(function (e) { return e.weight; })
    );

    maxEps = maxEps || 1;

    slider.min = 0;
    slider.max = maxEps;
    slider.step = maxEps / 500;
    slider.value = maxEps * 0.5;

    var chart = new Chart(
        document.getElementById('epsilonScatter'),
        {
            type: 'scatter',
            data: { datasets: [] },
            options: {
                animation: false,
                aspectRatio: 1.4,
                plugins: {
                    tooltip: {
                        callbacks: {
                            label: function (ctx) {
                                var p = ctx.raw;
                                return 'Point ' + p.id +
                                    ' - ' + (p.label < 0
                                        ? 'Noise'
                                        : 'Cluster ' + p.label);
                            }
                        }
                    }
                },
                scales: {
                    x: { title: { display: true, text: 'X' } },
                    y: { title: { display: true, text: 'Y' } }
                }
            }
        }
    );

    function update() {
        var eps = Number(slider.value);
        var n = points.length;
        var parent = Array.from({ length: n }, (_, i) => i);

        function find(x) {
            while (parent[x] !== x) {
                parent[x] = parent[parent[x]];
                x = parent[x];
            }
            return x;
        }

        function union(a, b) {
            a = find(a);
            b = find(b);
            if (a !== b) parent[a] = b;
        }

        // Chỉ giữ các điểm là core object tại epsilon hiện tại.
        var active = core.map(function (distance) {
            return distance <= eps + 1e-12;
        });

        // Kết nối các cạnh MST có trọng số không vượt epsilon.
        mst.forEach(function (edge) {
            if (edge.weight <= eps + 1e-12 &&
                active[edge.u] && active[edge.v]) {
                union(edge.u, edge.v);
            }
        });

        // Xác định các thành phần liên thông.
        var groups = {};

        for (var i = 0; i < n; i++) {
            if (!active[i]) continue;

            var root = find(i);
            if (!groups[root]) groups[root] = [];
            groups[root].push(i);
        }

        // Đánh số cụm theo điểm có chỉ số nhỏ nhất.
        var components = Object.values(groups).sort(function (a, b) {
            return Math.min(...a) - Math.min(...b);
        });

        var labels = Array(n).fill(-1);

        components.forEach(function (component, label) {
            component.forEach(function (index) {
                labels[index] = label;
            });
        });

        var datasets = [];

        var labelGroups = {};

        labels.forEach(function (label, index) {
            if (!labelGroups[label]) labelGroups[label] = [];
            labelGroups[label].push({
                x: points[index].x,
                y: points[index].y,
                id: points[index].id,
                label: label
            });
        });

        Object.keys(labelGroups).forEach(function (key) {
            var label = Number(key);

            datasets.push({
                label: label < 0
                    ? 'Noise (' + labelGroups[key].length + ')'
                    : 'Cluster ' + (label + 1) +
                    ' (' + labelGroups[key].length + ')',
                data: labelGroups[key],
                backgroundColor: labelColor(label),
                borderColor: labelColor(label),
                pointRadius: 5,
                pointStyle: label < 0 ? 'crossRot' : 'circle'
            });
        });

        chart.data.datasets = datasets;
        chart.update('none');

        var clusterCount = components.length;
        var clusteredCount = labels.filter(x => x >= 0).length;

        valueText.textContent = eps.toFixed(4);
        document.getElementById('epsilonClusters').textContent = clusterCount;
        document.getElementById('epsilonPoints').textContent = clusteredCount;
        document.getElementById('epsilonNoise').textContent = n - clusteredCount;
    }

    slider.addEventListener('input', update);
    update();
}
// Biểu đồ đường: một chỉ số của HDBSCAN và DBSCAN theo từng mức mpts
// sweep: [{ mpts, hdbscan: {...}, dbscan: {...} }], field: 'n_clusters' hoặc 'n_noise'
function drawSweep(canvasId, sweep, field, yTitle) {
    new Chart(document.getElementById(canvasId), {
        type: 'line',
        data: {
            labels: sweep.map(function (r) { return r.mpts; }),
            datasets: [
                {
                    label: 'HDBSCAN',
                    data: sweep.map(function (r) { return r.hdbscan[field]; }),
                    borderColor: '#e8590c', backgroundColor: '#e8590c', tension: 0.2, pointRadius: 4
                },
                {
                    label: 'DBSCAN',
                    data: sweep.map(function (r) { return r.dbscan[field]; }),
                    borderColor: '#1c7ed6', backgroundColor: '#1c7ed6', tension: 0.2, pointRadius: 4
                }
            ]
        },
        options: {
            animation: false,
            aspectRatio: 1.4,
            scales: {
                x: { title: { display: true, text: 'mpts (min_samples)' } },
                y: { beginAtZero: true, title: { display: true, text: yTitle } }
            }
        }
    });
}
// Scatter plot đơn sắc cho trang quản lý dữ liệu (chưa phân cụm)
function drawDataPoints(canvasId, points) {
    var data = points.map(function (p) { return { x: p.x, y: p.y, id: p.id }; });
    var bounds = getBounds(points.length ? points : [{ x: 0, y: 0 }, { x: 1, y: 1 }]);
    new Chart(document.getElementById(canvasId), {
        type: 'scatter',
        data: { datasets: [{ label: 'Điểm dữ liệu', data: data, backgroundColor: '#e8590c', pointRadius: 4 }] },
        options: {
            animation: false,
            aspectRatio: 1.25,
            scales: {
                x: { min: bounds.minX, max: bounds.maxX, title: { display: true, text: 'X' } },
                y: { min: bounds.minY, max: bounds.maxY, title: { display: true, text: 'Y' } }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function (ctx) {
                            var r = ctx.raw;
                            return 'PointID ' + r.id + ' (' + r.x + ', ' + r.y + ')';
                        }
                    }
                }
            }
        }
    });
}