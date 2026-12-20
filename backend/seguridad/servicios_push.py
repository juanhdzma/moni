from urllib.parse import urlsplit

from urllib3.util import parse_url

# Un endpoint arbitrario haría que el server le hiciera POST a cualquier URL (SSRF):
# solo se aceptan los servicios de push de los navegadores.
SERVICIOS = {
    "fcm.googleapis.com": "Google",
    "push.apple.com": "Apple",
    "push.services.mozilla.com": "Mozilla",
    "notify.windows.com": "Windows",
}
PUSH_HOSTS = tuple(SERVICIOS)


def _es_del_host(host: str, permitido: str) -> bool:
    return host == permitido or host.endswith("." + permitido)


def nombre_servicio(endpoint: str) -> str:
    host = urlsplit(endpoint).hostname or ""
    return next((nombre for h, nombre in SERVICIOS.items() if _es_del_host(host, h)), "desconocido")


def endpoint_permitido(endpoint: str) -> bool:
    if "\\" in endpoint:
        return False
    try:
        u = urlsplit(endpoint)
        host_urllib3 = parse_url(endpoint).host or ""
        if u.username or u.password or u.port not in (None, 443):
            return False
    except ValueError:
        return False
    host = u.hostname or ""
    if host != host_urllib3.lower():
        return False
    return u.scheme == "https" and any(_es_del_host(host, h) for h in PUSH_HOSTS)
