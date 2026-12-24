// Fictional. Shaped like a Type 1 file: Optimize goes direct, everything else to the proxy.
// Planted fault: *.files.contoso.example is missing.
function FindProxyForURL(url, host) {
  var direct = "DIRECT";
  var proxyServer = "PROXY 10.9.0.30:8080";
  host = host.toLowerCase();
  if (shExpMatch(host, "mail.contoso.example")) {
    return direct;
  }
  return proxyServer;
}
