#!/usr/bin/env python3

import re
import math
import sys
from collections import defaultdict
from statistics import median
from urllib.parse import urlparse


INPUT_FILE = "/var/log/b2b/portal.log"
OUTPUT_FILE = "/var/log/b2b/odoo_report.html"
TITLE = "HTTP"

# Format log:
# ... INFO odoo13 werkzeug: ... "POST /path HTTP/1.1" 200 - query_count sql_time request_time

LOG_PATTERN = re.compile(
    r'''
    .*?\s
    INFO\s+
    .*?werkzeug:
    .*?
    "(?:GET|POST|PUT|DELETE|PATCH)\s+
    (?P<path>\S+)
    \s+HTTP\/[\d.]+"   
    \s+
    (?P<status>\d+)
    \s+-\s+
    (?P<query_count>\d+)
    \s+
    (?P<sql_time>[\d.]+)
    \s+
    (?P<request_time>[\d.]+)
    ''',
    re.VERBOSE
)


def normalize_path(path):
    """
    Normalisasi endpoint Odoo agar endpoint dinamis
    dikelompokkan menjadi satu path logis.

    Contoh:

    /web/webclient/load_menus/<hash>
        -> /web/webclient/load_menus

    /web/content/4862031-d3c4a13/web.assets_backend.js
    /web/content/model/id/field
        -> /web/content

    /web/image?...
    /web/image/367/file.jpg
        -> /web/image
    """

    # Hilangkan query string
    parsed = urlparse(path)
    clean_path = parsed.path

    # /web/webclient/load_menus/*
    if clean_path.startswith('/web/webclient/load_menus'):
        return '/web/webclient/load_menus'

    # semua variasi /web/content/*
    if clean_path.startswith('/web/content'):
        return '/web/content'

    # semua variasi /web/image
    if clean_path.startswith('/web/image'):
        return '/web/image'

    # /web/webclient/translations/*
    if clean_path.startswith('/web/webclient/translations'):
        return '/web/webclient/translations'

    if clean_path.startswith('/id/website/translations'):
        return '/id/website/translations'

    if clean_path.startswith('/website/translations'):
        return '/website/translations'

    # /web/webclient/qweb/*
    if clean_path.startswith('/web/webclient/qweb'):
        return '/web/webclient/qweb'

    # /website/translations/*
    if clean_path.startswith('/website/translations'):
        return '/website/translations'

    if clean_path.startswith('/shop/product'):
        return '/shop/product'

    if clean_path.startswith('/shop/category'):
        return '/shop/category'

    if clean_path.startswith('/tag'):
        return '/tag'

    if clean_path.startswith('/blog/berita-2/tag'):
        return '/blog/berita-2/tag'

    if clean_path.startswith('/blog/berita-2/post'):
        return '/blog/berita-2/post'

    if clean_path.startswith('/blog/tag'):
        return '/blog/tag'

    if clean_path.startswith('/blog/promo-3/tag'):
        return '/blog/promo-3/tag'

    if clean_path.startswith('/blog/promo-3/post'):
        return '/blog/promo-3/post'

    if clean_path.startswith('/blog/daya-motor'):
        return '/blog'

    if clean_path.startswith('/mail/tracking/open'):
        return '/mail/tracking/open'

    if clean_path.startswith('/id/survey/fill'):
        return '/id/survey/fill'

    if clean_path.startswith('/id/survey/start'):
        return '/id/survey/start'

    if clean_path.startswith('/survey/fill'):
        return '/survey/fill'

    if clean_path.startswith('/survey/start'):
        return '/survey/start'

    if clean_path.startswith('/id/survey/prefill'):
        return '/id/survey/prefill'

    if clean_path.startswith('/survey/prefill'):
        return '/survey/prefill'

    if clean_path.startswith('/id/survey/print'):
        return '/id/survey/print'

    if clean_path.startswith('/survey/print'):
        return '/survey/print'

    if clean_path.startswith('/id/survey/resubmit'):
        return '/id/survey/resubmit'

    if clean_path.startswith('/survey/resubmit'):
        return '/survey/resubmit'

    if clean_path.startswith('/id/survey/submit'):
        return '/id/survey/submit'

    if clean_path.startswith('/survey/submit'):
        return '/survey/submit'

    if clean_path.startswith('/id/slides'):
        return '/id/slides'

    if clean_path.startswith('/slides'):
        return '/slides'

    if clean_path.startswith('/id/jobs/apply'):
        return '/id/jobs/apply'

    if clean_path.startswith('/jobs/apply'):
        return '/jobs/apply'

    if clean_path.startswith('/id/jobs/detail'):
        return '/id/jobs/detail'

    if clean_path.startswith('/jobs/detail'):
        return '/jobs/detail'

    if clean_path.startswith('/id/forum'):
        return '/id/forum'

    if clean_path.startswith('/forum'):
        return '/forum'

    if clean_path.startswith('/file/preview'):
        return '/file/preview'

    if clean_path.startswith('/evidamo/video'):
        return '/evidamo/video'

    if clean_path.startswith('/id/evidamo/video'):
        return '/id/evidamo/video'

    return clean_path


def percentile(values, p):
    """
    Percentile sederhana (linear interpolation)
    """
    if not values:
        return 0

    values = sorted(values)

    k = (len(values)-1) * p/100
    f = math.floor(k)
    c = math.ceil(k)

    if f == c:
        return values[int(k)]

    d0 = values[f] * (c-k)
    d1 = values[c] * (k-f)

    return d0 + d1



# Check if an argument was provided
if len(sys.argv) > 1:
    TITLE = sys.argv[1]
    INPUT_FILE = sys.argv[2]
    OUTPUT_FILE = sys.argv[3]

stats = defaultdict(
    lambda: {
        "query_count": [],
        "sql_time": [],
        "request_time": [],
        "total_request_time": 0,
    }
)

with open(INPUT_FILE, encoding="utf-8") as f:
    for line in f:

        m = LOG_PATTERN.match(line)

        if not m:
            continue

        status = int(m.group("status"))

        if status != 200:
            continue

        path = normalize_path(m.group("path"))

        request_time = float(
            m.group("request_time")
        )

        stats[path]["query_count"].append(
            int(m.group("query_count"))
        )

        stats[path]["sql_time"].append(
            float(m.group("sql_time"))
        )

        stats[path]["request_time"].append(
            request_time
        )

        stats[path]["total_request_time"] += (
            request_time
        )

rows = []

for path, data in stats.items():

    count = len(data["query_count"])

    rows.append({
        "path": path,
        "count": count,
        "total_request_time": data["total_request_time"],
        "p90_query": percentile(
            data["query_count"],
            90
        ),
        "p90_sql": percentile(
            data["sql_time"],
            90
        ),
        "p90_request": percentile(
            data["request_time"],
            90
        )
    })

rows.sort(
    key=lambda x: x["total_request_time"],
    reverse=True
)

html = """
<html>
<head>
<title>Odoo TITLE Log Analysis</title>

<style>

body{
    font-family:Arial;
    margin:30px;
}

table{
    border-collapse:collapse;
    width:100%;
}

th,td{
    border:1px solid #ccc;
    padding:8px;
}

th{
    background:#f2f2f2;
    cursor:pointer;
}

tr:nth-child(even){
    background:#fafafa;
}

</style>

<script>

function sortTable(n){

var table=document.getElementById("tbl");
var switching=true;
var dir="desc";

while(switching){

switching=false;

var rows=table.rows;

for(var i=1;i<(rows.length-1);i++){

var shouldSwitch=false;

var x=rows[i].getElementsByTagName("TD")[n];
var y=rows[i+1].getElementsByTagName("TD")[n];

var xv=parseFloat(x.innerHTML)||x.innerHTML;
var yv=parseFloat(y.innerHTML)||y.innerHTML;

if(dir=="asc"){
    if(xv>yv){
        shouldSwitch=true;
        break;
    }
}else{
    if(xv<yv){
        shouldSwitch=true;
        break;
    }
}

}

if(shouldSwitch){

rows[i].parentNode.insertBefore(
rows[i+1],
rows[i]
);

switching=true;

}else{

if(dir=="desc"){
dir="asc";
switching=true;
}

}

}

}

</script>

</head>

<body>

<h2>Odoo TITLE Log Analysis (P90)</h2>

<table id="tbl">

<tr>
<th onclick="sortTable(0)">Path</th>
<th onclick="sortTable(1)">Request Count</th>
<th onclick="sortTable(2)">Total Request Time</th>
<th onclick="sortTable(3)">Query Count</th>
<th onclick="sortTable(4)">Query Time</th>
<th onclick="sortTable(5)">Request Time</th>
</tr>
"""

html = html.replace('TITLE', TITLE)

for row in rows:

    html += f"""
    <tr>
        <td>{row['path']}</td>
        <td>{row['count']}</td>
        <td>{row['total_request_time']:.3f}</td>
        <td>{row['p90_query']:.0f}</td>
        <td>{row['p90_sql']:.3f}</td>
        <td>{row['p90_request']:.3f}</td>
    </tr>
    """

html += """
</table>
</body>
</html>
"""

with open(OUTPUT_FILE,"w",encoding="utf-8") as f:
    f.write(html)

print(f"Report dibuat: {OUTPUT_FILE}")
