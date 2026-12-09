from urllib.parse import parse_qsl


def application(environ, start_response):
    get_params = parse_qsl(environ.get("QUERY_STRING", ""))
    body_size = int(environ.get("CONTENT_LENGTH") or 0)
    post_params = parse_qsl(environ["wsgi.input"].read(body_size).decode())

    lines = ["GET:"] + [f"{key} = {value}" for key, value in get_params]
    lines += ["", "POST:"] + [f"{key} = {value}" for key, value in post_params]
    body = "\n".join(lines).encode()

    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8"), ("Content-Length", str(len(body)))])
    return [body]