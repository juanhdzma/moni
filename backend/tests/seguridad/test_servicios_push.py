import pytest

from backend.seguridad.servicios_push import endpoint_permitido, nombre_servicio


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://evil.com\\@fcm.googleapis.com/x",
        "https://user:pw@fcm.googleapis.com/x",
        "https://user@fcm.googleapis.com/x",
        "https://:pw@fcm.googleapis.com/x",
        "https://fcm.googleapis.com:8443/x",
        "https://fcm.googleapis.com:444/x",
        "https://fcm.googleapis.com:abc/x",
        "https://ñ.push.apple.com/x",
    ],
)
def test_endpoint_rechaza_parsers_discordantes(endpoint):
    assert not endpoint_permitido(endpoint)


def test_endpoint_acepta_el_puerto_443_explicito():
    assert endpoint_permitido("https://fcm.googleapis.com:443/x")


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://evilfcm.googleapis.com/x",
        "https://xpush.apple.com/x",
        "https://notnotify.windows.com/x",
        "https://fcm.googleapis.com.evil.com/x",
        "https://evilpush.services.mozilla.com/x",
    ],
)
def test_endpoint_rechaza_hosts_parecidos_por_sufijo(endpoint):
    assert not endpoint_permitido(endpoint)
    assert nombre_servicio(endpoint) == "desconocido"


@pytest.mark.parametrize(
    "endpoint,servicio",
    [
        ("https://updates.push.services.mozilla.com/x", "Mozilla"),
        ("https://fcm.googleapis.com/x", "Google"),
        ("https://web.push.apple.com/x", "Apple"),
        ("https://x.notify.windows.com/x", "Windows"),
    ],
)
def test_endpoint_acepta_el_host_exacto_y_sus_subdominios(endpoint, servicio):
    assert endpoint_permitido(endpoint)
    assert nombre_servicio(endpoint) == servicio
