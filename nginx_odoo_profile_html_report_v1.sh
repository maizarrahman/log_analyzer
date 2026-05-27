#!/bin/bash

# Untuk format log yang diakhiri oleh: $request_time $upstream_response_time
# Contoh:
# $remote_addr - $remote_user [$time_local] "$request" \
# $status $body_bytes_sent "$http_referer" \
# "$http_user_agent" "$http_x_forwarded_for" \
# $request_time $upstream_response_time

LOG_FILE="$1"
OUT_FILE="$2"
TMP_FILE=$(mktemp)

awk '
function html_escape(s) {
    gsub(/&/, "\\&amp;", s)
    gsub(/</, "\\&lt;", s)
    gsub(/>/, "\\&gt;", s)
    gsub(/"/, "\\&quot;", s)
    return s
}

function p90_index(n,    idx) {
    idx = int(n * 0.9)
    if (idx < 1) idx = 1
    if (idx < n && (n * 0.9) > idx) idx++
    return idx
}

{
    if (match($0, /"([^"]*)" ([0-9]+) [0-9]+ ".*" ".*" ".*" ([0-9.]+) ([0-9.\-,]+)$/, m)) {
        status = m[2]
        if (status != 200) next
        req = m[1]
        req_time = m[3]
        upstream = m[4]

        n = split(req, parts, " ")
        if (n >= 2) {
            path = parts[2]
            sub(/\?.*$/, "", path)

            # normalization rules
            if (path ~ /^\/tile\//) {
                path = "/tile/"
            }
            else if (path ~ /^\/img\//) {
                path = "/img/"
            }
            else if (path ~ /^\/js\//) {
                path = "/js/"
            }
            else if (path ~ /\/static\//) {
                sub(/\/static\/.*$/, "/static/", path)
            }
            else if (path ~ /^\/web\/webclient\/load_menus\//) {
                path = "/web/webclient/load_menus/"
            }
            else if (path ~ /^\/web\/content\//) {
                path = "/web/content/"
            }
            else if (path ~ /^\/web\/image\//) {
                path = "/web/image/"
            }
            else if (path ~ /^\/shop\/product\//) {
                path = "/shop/product/"
            }
            else if (path ~ /^\/shop\/category\//) {
                path = "/shop/category/"
            }
            else if (path ~ /^\/tag\//) {
                path = "/tag/"
            }
            else if (path ~ /^\/blog\/berita-2\/tag\//) {
                path = "/blog/berita-2/tag/"
            }
            else if (path ~ /^\/blog\/berita-2\/post\//) {
                path = "/blog/berita-2/post/"
            }
            else if (path ~ /^\/blog\/tag\//) {
                path = "/blog/tag/"
            }
            else if (path ~ /^\/blog\/promo-3\/tag\//) {
                path = "/blog/promo-3/tag/"
            }
            else if (path ~ /^\/blog\/promo-3\/post\//) {
                path = "/blog/promo-3/post/"
            }
            else if (path ~ /^\/blog\/daya-motor/) {
                path = "/blog/"
            }
            else if (path ~ /^\/mail\/tracking\/open\//) {
                path = "/mail/tracking/open/"
            }
            else if (path ~ /^\/id\/survey\/fill\//) {
                path = "/id/survey/fill/"
            }
            else if (path ~ /^\/id\/survey\/start\//) {
                path = "/id/survey/start/"
            }
            else if (path ~ /^\/survey\/fill\//) {
                path = "/survey/fill/"
            }
            else if (path ~ /^\/survey\/start\//) {
                path = "/survey/start/"
            }
            else if (path ~ /^\/id\/survey\/prefill\//) {
                path = "/id/survey/prefill/"
            }
            else if (path ~ /^\/survey\/prefill\//) {
                path = "/survey/prefill/"
            }
            else if (path ~ /^\/id\/survey\/print\//) {
                path = "/id/survey/print/"
            }
            else if (path ~ /^\/survey\/print\//) {
                path = "/survey/print/"
            }
            else if (path ~ /^\/id\/survey\/resubmit\//) {
                path = "/id/survey/resubmit/"
            }
            else if (path ~ /^\/survey\/resubmit\//) {
                path = "/survey/resubmit/"
            }
            else if (path ~ /^\/id\/survey\/submit\//) {
                path = "/id/survey/submit/"
            }
            else if (path ~ /^\/survey\/submit\//) {
                path = "/survey/submit/"
            }

            else if (path ~ /^\/id\/slides\/slide\//) {
                path = "/id/slides/slide/"
            }
            else if (path ~ /^\/slides\/slide\//) {
                path = "/slides/slide/"
            }
            else if (path ~ /^\/id\/slides\//) {
                path = "/id/slides/"
            }
            else if (path ~ /^\/slides\//) {
                path = "/slides/"
            }
            else if (path ~ /^\/id\/jobs\/apply\//) {
                path = "/id/jobs/apply/"
            }
            else if (path ~ /^\/jobs\/apply\//) {
                path = "/jobs/apply/"
            }
            else if (path ~ /^\/id\/jobs\/detail\//) {
                path = "/id/jobs/detail/"
            }
            else if (path ~ /^\/jobs\/detail\//) {
                path = "/jobs/detail/"
            }
            else if (path ~ /^\/id\/forum\//) {
                path = "/id/forum/"
            }
            else if (path ~ /^\/forum\//) {
                path = "/forum/"
            }
            else if (path ~ /^\/file\/preview\//) {
                path = "/file/preview/"
            }
            else if (path ~ /^\/evidamo\/video\//) {
                path = "/evidamo/video/"
            }
            else if (path ~ /^\/id\/evidamo\/video\//) {
                path = "/id/evidamo/video/"
            }
            else if (path ~ /^\/id\/website\/translations\//) {
                path = "/id/website/translations/"
            }
            else if (path ~ /^\/website\/translations\//) {
                path = "/website/translations/"
            }
            else if (path ~ /^\/web\/webclient\/translations\//) {
                path = "/web/webclient/translations/"
            }

            else {
                sub(/\/[0-9]+$/, "/", path)
            }

            key = parts[1] " " path
        } else {
            key = req
        }

        if (upstream == "-") {
            upstream_val = 0
        } else {
            n = split(upstream, arr, /, */)
            upstream_val = arr[n] + 0
        }

        count[key]++
        idx = count[key]
        req_values[key, idx] = req_time
        up_values[key, idx] = upstream_val
        total_upstream[key] += upstream_val
    }
}

END {
    for (key in count) {
        n = count[key]

        delete req_tmp
        delete up_tmp

        for (i = 1; i <= n; i++) {
            req_tmp[i] = req_values[key, i]
            up_tmp[i] = up_values[key, i]
        }

        asort(req_tmp)
        asort(up_tmp)

        idx = p90_index(n)

        p90_req = req_tmp[idx]
        p90_up = up_tmp[idx]
        p90_net = p90_req - p90_up
        if (p90_net < 0) p90_net = 0

        printf "%.6f\t<tr><td>%s</td><td>%d</td><td>%.3f</td><td>%.3f</td><td>%.3f</td><td>%.3f</td></tr>\n",
            total_upstream[key],
            html_escape(key),
            n,
            total_upstream[key],
            p90_req,
            p90_up,
            p90_net
    }
}
' "$LOG_FILE" | sort -nr > "$TMP_FILE"

{
    echo '<!doctype html>'
    echo '<html><head><meta charset="utf-8">'
    echo '<title>Nginx Endpoint Profile</title>'
    echo '<script src="../sorttable.js"></script>'
    echo '<style>'
    echo 'body{font-family:Arial,sans-serif;margin:20px}'
    echo 'table{border-collapse:collapse;width:100%}'
    echo 'th,td{border:1px solid #ccc;padding:6px 8px;text-align:left}'
    echo 'th{background:#f3f3f3}'
    echo '</style></head><body>'

    echo '<h2>Nginx Endpoint Profile (p90)</h2>'

    echo '<table class="sortable">'
    echo '<thead><tr><th>Path</th><th>Request Count</th><th>Total API Time</th><th>Request Time</th><th>API Time</th><th>Network Time</th></tr></thead>'
    echo '<tbody>'

    cut -f2- "$TMP_FILE"

    echo '</tbody></table>'
    echo '</body></html>'
} > "$OUT_FILE"

rm -f "$TMP_FILE"

echo "HTML report dibuat: $OUT_FILE"
