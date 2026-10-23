class HostURLConfMiddleware:
    """Pick the URLconf based on the request's domain."""

    HOSTS = {
        "xrefcodes.com": "config.urls_xref",
        "www.xrefcodes.com": "config.urls_xref",
        "xrefcodes.localhost": "config.urls_xref",
    }
    DEFAULT = "config.urls_hub"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":")[0].lower()
        request.urlconf = self.HOSTS.get(host, self.DEFAULT)
        return self.get_response(request)
